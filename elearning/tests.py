"""Automated tests: authentication, RBAC, courses, assignments, grades, validation, DB constraints."""
import tempfile
from datetime import timedelta
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from .models import (Assignment, Course, Enrollment, Material, MaterialCompletion, Notification, Submission, User)

PW = "T3st-Pass-9876!"
MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA)
class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        mk = lambda n, r: User.objects.create_user(n, f"{n}@x.com", PW, role=r, first_name=n, last_name="T")
        cls.admin, cls.t1, cls.t2 = mk("adm", "admin"), mk("t1", "teacher"), mk("t2", "teacher")
        cls.s1, cls.s2 = mk("s1", "student"), mk("s2", "student")
        cls.course = Course.objects.create(code="C1", title="Course 1", description="d", teacher=cls.t1, is_published=True)
        cls.draft = Course.objects.create(code="C2", title="Draft", description="d", teacher=cls.t1)
        cls.assign = Assignment.objects.create(course=cls.course, title="A1", description="d",
                                               due_date=timezone.now() + timedelta(days=3), max_grade=20)
        Enrollment.objects.create(student=cls.s1, course=cls.course)

    def login(self, user): self.client.login(username=user.username, password=PW)
    def pdf(self, name="a.pdf", size=100): return SimpleUploadedFile(name, b"%PDF" + b"x" * size, "application/pdf")


class AuthTests(Base):
    def test_login_logout(self):
        r = self.client.post(reverse("login"), {"username": "s1", "password": PW})
        self.assertRedirects(r, reverse("dashboard"))
        self.assertEqual(self.client.post(reverse("logout")).status_code, 302)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 302)

    def test_wrong_password_rejected(self):
        r = self.client.post(reverse("login"), {"username": "s1", "password": "bad"})
        self.assertEqual(r.status_code, 200); self.assertNotIn("_auth_user_id", self.client.session)

    def test_password_is_hashed(self):
        self.assertTrue(self.s1.password.startswith(("pbkdf2_", "argon2", "bcrypt")))
        self.assertNotIn(PW, self.s1.password)

    def test_registration_creates_student_only(self):
        r = self.client.post(reverse("register"), {"username": "new", "first_name": "N", "last_name": "N", "email": "n@x.com",
                             "password1": PW, "password2": PW, "role": "admin"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(User.objects.get(username="new").role, "student")

    def test_registration_password_mismatch(self):
        r = self.client.post(reverse("register"), {"username": "n2", "first_name": "N", "last_name": "N", "email": "n@x.com",
                             "password1": PW, "password2": "other"})
        self.assertEqual(r.status_code, 200); self.assertFalse(User.objects.filter(username="n2").exists())

    def test_anonymous_redirected_everywhere(self):
        for name, args in [("dashboard", []), ("catalog", []), ("course_detail", [self.course.pk]), ("admin_users", [])]:
            self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 302, name)


class RoleAccessTests(Base):
    def test_student_cannot_access_admin_or_teacher(self):
        self.login(self.s1)
        for name, args in [("admin_users", []), ("admin_courses", []), ("course_create", []),
                           ("course_edit", [self.course.pk]), ("assignment_create", [self.course.pk]),
                           ("assignment_submissions", [self.assign.pk]), ("course_students", [self.course.pk])]:
            self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 403, name)

    def test_teacher_cannot_access_admin_pages(self):
        self.login(self.t1)
        self.assertEqual(self.client.get(reverse("admin_users")).status_code, 403)

    def test_teacher_cannot_manage_other_teachers_course(self):
        self.login(self.t2)
        self.assertEqual(self.client.get(reverse("course_edit", args=[self.course.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("course_toggle", args=[self.course.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse("course_detail", args=[self.course.pk])).status_code, 403)

    def test_teacher_cannot_use_student_pages(self):
        self.login(self.t1)
        self.assertEqual(self.client.get(reverse("catalog")).status_code, 403)

    def test_unenrolled_student_cannot_view_course(self):
        self.login(self.s2)
        self.assertEqual(self.client.get(reverse("course_detail", args=[self.course.pk])).status_code, 403)

    def test_student_cannot_view_draft_course(self):
        Enrollment.objects.create(student=self.s1, course=self.draft)
        self.login(self.s1)
        self.assertEqual(self.client.get(reverse("course_detail", args=[self.draft.pk])).status_code, 403)

    def test_admin_can_manage_users(self):
        self.login(self.admin)
        self.assertEqual(self.client.get(reverse("admin_users")).status_code, 200)
        r = self.client.post(reverse("admin_user_create"), {"username": "tt", "first_name": "A", "last_name": "B",
                             "email": "a@b.com", "role": "teacher", "password1": PW, "password2": PW})
        self.assertEqual(r.status_code, 302); self.assertEqual(User.objects.get(username="tt").role, "teacher")

    def test_admin_cannot_demote_self(self):
        self.login(self.admin)
        self.client.post(reverse("admin_user_edit", args=[self.admin.pk]),
                         {"first_name": "a", "last_name": "b", "email": "a@b.com", "role": "student", "is_active": "on"})
        self.admin.refresh_from_db(); self.assertEqual(self.admin.role, "admin")

    def test_state_changing_views_reject_get(self):
        self.login(self.t1)
        self.assertEqual(self.client.get(reverse("course_toggle", args=[self.course.pk])).status_code, 405)

    def test_csrf_enforced(self):
        from django.test import Client
        c = Client(enforce_csrf_checks=True); c.login(username="s2", password=PW)
        self.assertEqual(c.post(reverse("enroll", args=[self.course.pk])).status_code, 403)

    def test_dashboards_render_per_role(self):
        for u, text in [(self.admin, "Administration"), (self.t1, "My courses"), (self.s1, "My learning")]:
            self.client.logout(); self.login(u)
            self.assertContains(self.client.get(reverse("dashboard")), text)


class CourseTests(Base):
    def test_teacher_creates_course_as_owner(self):
        self.login(self.t1)
        r = self.client.post(reverse("course_create"), {"code": "NEW1", "title": "New", "description": "x", "open_enrollment": "on"})
        self.assertEqual(r.status_code, 302)
        c = Course.objects.get(code="NEW1"); self.assertEqual(c.teacher, self.t1); self.assertFalse(c.is_published)

    def test_duplicate_code_rejected(self):
        self.login(self.t1)
        r = self.client.post(reverse("course_create"), {"code": "C1", "title": "Dup", "description": "x"})
        self.assertEqual(r.status_code, 200); self.assertEqual(Course.objects.filter(code="C1").count(), 1)

    def test_publish_toggle(self):
        self.login(self.t1)
        self.client.post(reverse("course_toggle", args=[self.draft.pk]))
        self.draft.refresh_from_db(); self.assertTrue(self.draft.is_published)

    def test_catalog_hides_drafts(self):
        self.login(self.s2)
        r = self.client.get(reverse("catalog"))
        self.assertContains(r, "Course 1"); self.assertNotContains(r, "Draft")

    def test_enroll_and_notify_teacher(self):
        self.login(self.s2)
        self.client.post(reverse("enroll", args=[self.course.pk]))
        self.assertTrue(Enrollment.objects.filter(student=self.s2, course=self.course).exists())
        self.assertTrue(Notification.objects.filter(user=self.t1).exists())

    def test_enroll_twice_is_idempotent(self):
        self.login(self.s2)
        for _ in range(2): self.client.post(reverse("enroll", args=[self.course.pk]))
        self.assertEqual(Enrollment.objects.filter(student=self.s2, course=self.course).count(), 1)

    def test_cannot_enroll_in_draft_or_closed(self):
        self.login(self.s2)
        self.assertEqual(self.client.post(reverse("enroll", args=[self.draft.pk])).status_code, 404)
        self.course.open_enrollment = False; self.course.save()
        self.client.post(reverse("enroll", args=[self.course.pk]))
        self.assertFalse(Enrollment.objects.filter(student=self.s2, course=self.course).exists())

    def test_student_list_visible_to_teacher(self):
        self.login(self.t1)
        self.assertContains(self.client.get(reverse("course_students", args=[self.course.pk])), "s1")


class MaterialAndProgressTests(Base):
    def test_upload_material_and_download_permissions(self):
        self.login(self.t1)
        r = self.client.post(reverse("material_create", args=[self.course.pk]), {"title": "L1", "file": self.pdf()})
        self.assertEqual(r.status_code, 302); m = Material.objects.get(title="L1")
        self.client.logout(); self.login(self.s1)
        self.assertEqual(self.client.get(reverse("download_material", args=[m.pk])).status_code, 200)
        self.client.logout(); self.login(self.s2)
        self.assertEqual(self.client.get(reverse("download_material", args=[m.pk])).status_code, 403)

    def test_material_requires_file_or_link(self):
        self.login(self.t1)
        r = self.client.post(reverse("material_create", args=[self.course.pk]), {"title": "Empty"})
        self.assertEqual(r.status_code, 200); self.assertFalse(Material.objects.filter(title="Empty").exists())

    def test_disallowed_extension_rejected(self):
        self.login(self.t1)
        bad = SimpleUploadedFile("evil.exe", b"MZ", "application/octet-stream")
        r = self.client.post(reverse("material_create", args=[self.course.pk]), {"title": "Bad", "file": bad})
        self.assertEqual(r.status_code, 200); self.assertFalse(Material.objects.filter(title="Bad").exists())

    def test_oversized_file_rejected(self):
        self.login(self.t1)
        big = SimpleUploadedFile("big.pdf", b"x" * (11 * 1024 * 1024), "application/pdf")
        r = self.client.post(reverse("material_create", args=[self.course.pk]), {"title": "Big", "file": big})
        self.assertFalse(Material.objects.filter(title="Big").exists())

    def test_progress_tracking(self):
        m = Material.objects.create(course=self.course, title="M", external_url="https://example.com")
        self.assertEqual(self.course.progress_for(self.s1), 0)
        self.login(self.s1)
        self.client.post(reverse("material_complete", args=[m.pk]))
        self.assertEqual(self.course.progress_for(self.s1), 50)   # 1 of (1 material + 1 assignment)
        self.client.post(reverse("submit_assignment", args=[self.assign.pk]), {"file": self.pdf()})
        self.assertEqual(self.course.progress_for(self.s1), 100)
        self.client.post(reverse("material_complete", args=[m.pk]))  # toggle off
        self.assertEqual(self.course.progress_for(self.s1), 50)

    def test_teacher_can_delete_own_material_only(self):
        m = Material.objects.create(course=self.course, title="M", external_url="https://example.com")
        self.login(self.t2)
        self.assertEqual(self.client.post(reverse("material_delete", args=[m.pk])).status_code, 403)
        self.client.logout(); self.login(self.t1)
        self.client.post(reverse("material_delete", args=[m.pk])); self.assertFalse(Material.objects.filter(pk=m.pk).exists())


class AssignmentAndGradeTests(Base):
    def submit(self, user=None, **kw):
        self.login(user or self.s1)
        return self.client.post(reverse("submit_assignment", args=[self.assign.pk]), {"file": self.pdf(), "comment": "ok", **kw})

    def test_teacher_creates_assignment_and_students_notified(self):
        self.login(self.t1)
        due = (timezone.now() + timedelta(days=5)).strftime("%Y-%m-%dT%H:%M")
        r = self.client.post(reverse("assignment_create", args=[self.course.pk]),
                             {"title": "A2", "description": "d", "due_date": due, "max_grade": 10})
        self.assertEqual(r.status_code, 302); self.assertTrue(Assignment.objects.filter(title="A2").exists())
        self.assertTrue(Notification.objects.filter(user=self.s1, message__contains="A2").exists())

    def test_past_deadline_rejected_on_creation(self):
        self.login(self.t1)
        due = (timezone.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
        self.client.post(reverse("assignment_create", args=[self.course.pk]),
                         {"title": "Old", "description": "d", "due_date": due, "max_grade": 10})
        self.assertFalse(Assignment.objects.filter(title="Old").exists())

    def test_student_submits_and_teacher_notified(self):
        self.assertEqual(self.submit().status_code, 302)
        s = Submission.objects.get(student=self.s1); self.assertFalse(s.is_late)
        self.assertTrue(Notification.objects.filter(user=self.t1, message__contains="submitted").exists())

    def test_resubmission_updates_not_duplicates(self):
        self.submit(); self.submit()
        self.assertEqual(Submission.objects.filter(student=self.s1).count(), 1)

    def test_late_submission_flagged(self):
        self.assign.due_date = timezone.now() - timedelta(hours=1); self.assign.save()
        self.submit(); self.assertTrue(Submission.objects.get(student=self.s1).is_late)

    def test_unenrolled_student_cannot_submit(self):
        self.assertEqual(self.submit(self.s2).status_code, 403)

    def test_submission_requires_file(self):
        self.login(self.s1)
        self.client.post(reverse("submit_assignment", args=[self.assign.pk]), {"comment": "no file"})
        self.assertFalse(Submission.objects.exists())

    def test_grade_flow_and_visibility(self):
        self.submit(); s = Submission.objects.get(student=self.s1)
        self.client.logout(); self.login(self.t1)
        r = self.client.post(reverse("grade_submission", args=[s.pk]), {"grade": "15.5", "feedback": "Good job"})
        self.assertEqual(r.status_code, 302); s.refresh_from_db()
        self.assertEqual(float(s.grade), 15.5); self.assertIsNotNone(s.graded_at)
        self.client.logout(); self.login(self.s1)
        self.assertContains(self.client.get(reverse("my_grades")), "Good job")
        self.assertTrue(Notification.objects.filter(user=self.s1, message__contains="graded").exists())

    def test_ungraded_work_has_no_visible_grade(self):
        self.submit()
        self.assertContains(self.client.get(reverse("my_grades")), "No grade yet")

    def test_grade_above_max_rejected(self):
        self.submit(); s = Submission.objects.get(student=self.s1)
        self.client.logout(); self.login(self.t1)
        for bad in ("21", "-1", "abc", ""):
            self.client.post(reverse("grade_submission", args=[s.pk]), {"grade": bad, "feedback": "x"})
            s.refresh_from_db(); self.assertIsNone(s.grade, bad)

    def test_only_owner_teacher_can_grade(self):
        self.submit(); s = Submission.objects.get(student=self.s1)
        for u in (self.t2, self.s1, self.s2):
            self.client.logout(); self.login(u)
            self.assertEqual(self.client.post(reverse("grade_submission", args=[s.pk]), {"grade": "10"}).status_code, 403)

    def test_cannot_resubmit_after_grading(self):
        self.submit(); s = Submission.objects.get(student=self.s1); s.grade = 10; s.save()
        self.submit(); s.refresh_from_db(); self.assertEqual(float(s.grade), 10)

    def test_submission_file_privacy(self):
        self.submit(); s = Submission.objects.get(student=self.s1)
        self.assertEqual(self.client.get(reverse("download_submission", args=[s.pk])).status_code, 200)
        self.client.logout(); self.login(self.s2)
        self.assertEqual(self.client.get(reverse("download_submission", args=[s.pk])).status_code, 403)
        self.client.logout(); self.login(self.t2)
        self.assertEqual(self.client.get(reverse("download_submission", args=[s.pk])).status_code, 403)
        self.client.logout(); self.login(self.t1)
        self.assertEqual(self.client.get(reverse("download_submission", args=[s.pk])).status_code, 200)


class AnnouncementTests(Base):
    def test_announcement_notifies_enrolled_students(self):
        self.login(self.t1)
        self.client.post(reverse("announcement_create", args=[self.course.pk]), {"title": "Exam", "body": "Next week"})
        self.assertTrue(Notification.objects.filter(user=self.s1, message__contains="Exam").exists())
        self.assertFalse(Notification.objects.filter(user=self.s2).exists())
        self.client.logout(); self.login(self.s1)
        self.assertContains(self.client.get(reverse("course_detail", args=[self.course.pk])), "Next week")

    def test_student_cannot_post_announcement(self):
        self.login(self.s1)
        self.assertEqual(self.client.post(reverse("announcement_create", args=[self.course.pk]), {"title": "x", "body": "y"}).status_code, 403)

    def test_mark_notifications_read(self):
        Notification.objects.create(user=self.s1, message="hi")
        self.login(self.s1); self.client.post(reverse("notifications"))
        self.assertFalse(Notification.objects.filter(user=self.s1, is_read=False).exists())


class DatabaseConstraintTests(Base):
    def _dup(self, fn):
        with self.assertRaises(IntegrityError), transaction.atomic():
            fn()

    def test_unique_enrollment(self): self._dup(lambda: Enrollment.objects.create(student=self.s1, course=self.course))
    def test_unique_submission(self):
        Submission.objects.create(assignment=self.assign, student=self.s1, file="x.pdf")
        self._dup(lambda: Submission.objects.create(assignment=self.assign, student=self.s1, file="y.pdf"))
    def test_unique_course_code(self): self._dup(lambda: Course.objects.create(code="C1", title="x", description="x", teacher=self.t1))
    def test_unique_completion(self):
        m = Material.objects.create(course=self.course, title="M", external_url="https://e.com")
        MaterialCompletion.objects.create(student=self.s1, material=m)
        self._dup(lambda: MaterialCompletion.objects.create(student=self.s1, material=m))

    def test_cascade_delete_course(self):
        self.course.delete()
        self.assertFalse(Assignment.objects.filter(pk=self.assign.pk).exists())
        self.assertFalse(Enrollment.objects.filter(student=self.s1).exists())

    def test_teacher_with_courses_is_protected(self):
        from django.db.models import ProtectedError
        with self.assertRaises(ProtectedError): self.t1.delete()

    def test_superuser_gets_admin_role(self):
        self.assertEqual(User.objects.create_superuser("root", "r@x.com", PW).role, "admin")
