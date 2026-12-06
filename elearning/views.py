import os
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Avg, Count, Q
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import forms as f
from .models import (Announcement, Assignment, Course, Enrollment, Material, MaterialCompletion,
                     Notification, Submission, User, notify)
from .permissions import accessible_course, owned_course, role_required

ADMIN, TEACHER, STUDENT = User.Role.ADMIN, User.Role.TEACHER, User.Role.STUDENT


# ---------- public / auth ----------
def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "elearning/home.html", {"course_count": Course.objects.filter(is_published=True).count()})


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = f.RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        login(request, form.save())
        messages.success(request, "Welcome! Your student account has been created.")
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})


@login_required
def dashboard(request):
    u = request.user
    if u.is_admin_role:
        ctx = {"n_users": User.objects.count(), "n_teachers": User.objects.filter(role=TEACHER).count(),
               "n_students": User.objects.filter(role=STUDENT).count(), "n_courses": Course.objects.count(),
               "recent_users": User.objects.order_by("-date_joined")[:5]}
        return render(request, "elearning/dashboard_admin.html", ctx)
    if u.is_teacher:
        courses = Course.objects.filter(teacher=u).annotate(n_students=Count("enrollments", distinct=True))
        pending = Submission.objects.filter(assignment__course__teacher=u, grade__isnull=True) \
            .select_related("assignment", "student").order_by("submitted_at")[:8]
        return render(request, "elearning/dashboard_teacher.html", {"courses": courses, "pending": pending})
    courses = Course.objects.filter(enrollments__student=u, is_published=True)
    rows = [(c, c.progress_for(u)) for c in courses]
    upcoming = Assignment.objects.filter(course__in=courses, due_date__gte=timezone.now()) \
        .exclude(submissions__student=u).select_related("course").order_by("due_date")[:6]
    recent = Announcement.objects.filter(course__in=courses).select_related("course")[:4]
    return render(request, "elearning/dashboard_student.html", {"rows": rows, "upcoming": upcoming, "recent": recent})


@login_required
def notifications(request):
    if request.method == "POST":
        request.user.notifications.update(is_read=True)
        return redirect("notifications")
    items = list(request.user.notifications[:50])
    return render(request, "elearning/notifications.html", {"items": items})


# ---------- administrator ----------
@role_required(ADMIN)
def admin_users(request):
    q = request.GET.get("q", "").strip()
    users = User.objects.all().order_by("username")
    if q:
        users = users.filter(Q(username__icontains=q) | Q(last_name__icontains=q) | Q(email__icontains=q))
    return render(request, "elearning/admin_users.html", {"users": users, "q": q})


@role_required(ADMIN)
def admin_user_create(request):
    form = f.AdminUserCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "User created.")
        return redirect("admin_users")
    return render(request, "elearning/form.html", {"form": form, "title": "New user", "back": "admin_users"})


@role_required(ADMIN)
def admin_user_edit(request, pk):
    target = get_object_or_404(User, pk=pk)
    form = f.AdminUserEditForm(request.POST or None, instance=target)
    if request.method == "POST" and form.is_valid():
        if target == request.user and (not form.cleaned_data["is_active"] or form.cleaned_data["role"] != ADMIN):
            form.add_error(None, "You cannot deactivate or demote your own account.")
        else:
            form.save()
            messages.success(request, "User updated.")
            return redirect("admin_users")
    return render(request, "elearning/form.html", {"form": form, "title": f"Edit {target.username}", "back": "admin_users"})


@role_required(ADMIN)
def admin_courses(request):
    courses = Course.objects.select_related("teacher").annotate(n=Count("enrollments"))
    return render(request, "elearning/admin_courses.html", {"courses": courses})


# ---------- teacher: courses ----------
@role_required(TEACHER, ADMIN)
def course_create(request):
    Form = f.AdminCourseForm if request.user.is_admin_role else f.CourseForm
    form = Form(request.POST or None)
    if request.method == "POST" and form.is_valid():
        course = form.save(commit=False)
        if not request.user.is_admin_role:
            course.teacher = request.user
        course.save()
        messages.success(request, "Course created.")
        return redirect("course_detail", pk=course.pk)
    return render(request, "elearning/form.html", {"form": form, "title": "New course", "back": "dashboard"})


@role_required(TEACHER, ADMIN)
def course_edit(request, pk):
    course = owned_course(request, pk)
    Form = f.AdminCourseForm if request.user.is_admin_role else f.CourseForm
    form = Form(request.POST or None, instance=course)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Course updated.")
        return redirect("course_detail", pk=pk)
    return render(request, "elearning/form.html", {"form": form, "title": f"Edit {course.code}", "back": "dashboard"})


@role_required(TEACHER, ADMIN)
@require_POST
def course_toggle_publish(request, pk):
    course = owned_course(request, pk)
    course.is_published = not course.is_published
    course.save(update_fields=["is_published"])
    messages.success(request, "Course published." if course.is_published else "Course unpublished.")
    return redirect("course_detail", pk=pk)


@role_required(TEACHER, ADMIN)
def course_students(request, pk):
    course = owned_course(request, pk)
    rows = [(e.student, course.progress_for(e.student), e.enrolled_at)
            for e in course.enrollments.select_related("student").order_by("student__last_name")]
    return render(request, "elearning/course_students.html", {"course": course, "rows": rows})


# ---------- teacher: materials / assignments / announcements ----------
@role_required(TEACHER, ADMIN)
def material_create(request, pk):
    course = owned_course(request, pk)
    form = f.MaterialForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        m = form.save(commit=False)
        m.course = course
        m.save()
        notify([e.student for e in course.enrollments.select_related("student")],
               f"New material in {course.code}: {m.title}", f"/courses/{course.pk}/")
        messages.success(request, "Material added.")
        return redirect("course_detail", pk=pk)
    return render(request, "elearning/form.html", {"form": form, "title": "Add material", "multipart": True, "back": "dashboard"})


@role_required(TEACHER, ADMIN)
@require_POST
def material_delete(request, pk):
    m = get_object_or_404(Material, pk=pk)
    owned_course(request, m.course_id)
    cid = m.course_id
    if m.file:
        m.file.delete(save=False)
    m.delete()
    messages.success(request, "Material deleted.")
    return redirect("course_detail", pk=cid)


@role_required(TEACHER, ADMIN)
def assignment_create(request, pk):
    course = owned_course(request, pk)
    form = f.AssignmentForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        a = form.save(commit=False)
        a.course = course
        a.save()
        notify([e.student for e in course.enrollments.select_related("student")],
               f"New assignment in {course.code}: {a.title}", f"/courses/{course.pk}/")
        messages.success(request, "Assignment created.")
        return redirect("course_detail", pk=pk)
    return render(request, "elearning/form.html", {"form": form, "title": "New assignment", "back": "dashboard"})


@role_required(TEACHER, ADMIN)
@require_POST
def assignment_delete(request, pk):
    a = get_object_or_404(Assignment, pk=pk)
    owned_course(request, a.course_id)
    cid = a.course_id
    for s in a.submissions.all():
        s.file.delete(save=False)
    a.delete()
    messages.success(request, "Assignment deleted.")
    return redirect("course_detail", pk=cid)


@role_required(TEACHER, ADMIN)
def assignment_submissions(request, pk):
    a = get_object_or_404(Assignment.objects.select_related("course"), pk=pk)
    course = owned_course(request, a.course_id)
    subs = {s.student_id: s for s in a.submissions.select_related("student")}
    rows = [(e.student, subs.get(e.student_id)) for e in course.enrollments.select_related("student").order_by("student__last_name")]
    avg = a.submissions.filter(grade__isnull=False).aggregate(m=Avg("grade"))["m"]
    return render(request, "elearning/assignment_submissions.html", {"a": a, "course": course, "rows": rows, "avg": avg})


@role_required(TEACHER, ADMIN)
def grade_submission(request, pk):
    s = get_object_or_404(Submission.objects.select_related("assignment__course", "student"), pk=pk)
    owned_course(request, s.assignment.course_id)
    form = f.GradeForm(request.POST or None, instance=s)
    if request.method == "POST" and form.is_valid():
        sub = form.save(commit=False)
        sub.graded_at = timezone.now()
        sub.save()
        notify([s.student], f"Your submission for '{s.assignment.title}' has been graded.", "/grades/")
        messages.success(request, "Grade saved.")
        return redirect("assignment_submissions", pk=s.assignment_id)
    return render(request, "elearning/grade_form.html", {"form": form, "s": s})


@role_required(TEACHER, ADMIN)
def announcement_create(request, pk):
    course = owned_course(request, pk)
    form = f.AnnouncementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        a = form.save(commit=False)
        a.course, a.author = course, request.user
        a.save()
        notify([e.student for e in course.enrollments.select_related("student")],
               f"Announcement in {course.code}: {a.title}", f"/courses/{course.pk}/")
        messages.success(request, "Announcement posted.")
        return redirect("course_detail", pk=pk)
    return render(request, "elearning/form.html", {"form": form, "title": "New announcement", "back": "dashboard"})


# ---------- student ----------
@role_required(STUDENT)
def catalog(request):
    q = request.GET.get("q", "").strip()
    courses = Course.objects.filter(is_published=True).select_related("teacher")
    if q:
        courses = courses.filter(Q(title__icontains=q) | Q(code__icontains=q))
    enrolled = set(Enrollment.objects.filter(student=request.user).values_list("course_id", flat=True))
    return render(request, "elearning/catalog.html", {"courses": courses, "enrolled": enrolled, "q": q})


@role_required(STUDENT)
@require_POST
def enroll(request, pk):
    course = get_object_or_404(Course, pk=pk, is_published=True)
    if not course.open_enrollment:
        messages.error(request, "Enrollment is closed for this course.")
        return redirect("catalog")
    _, created = Enrollment.objects.get_or_create(student=request.user, course=course)
    if created:
        notify([course.teacher], f"{request.user.display_name} enrolled in {course.code}.", f"/teach/courses/{course.pk}/students/")
    messages.success(request, f"Enrolled in {course.code}.")
    return redirect("course_detail", pk=pk)


@role_required(STUDENT)
@require_POST
def unenroll(request, pk):
    Enrollment.objects.filter(student=request.user, course_id=pk).delete()
    messages.info(request, "You left the course.")
    return redirect("dashboard")


@role_required(STUDENT)
def my_grades(request):
    subs = Submission.objects.filter(student=request.user, grade__isnull=False) \
        .select_related("assignment__course").order_by("-graded_at")
    pending = Submission.objects.filter(student=request.user, grade__isnull=True).select_related("assignment__course")
    return render(request, "elearning/my_grades.html", {"subs": subs, "pending": pending})


@role_required(STUDENT)
@require_POST
def material_complete(request, pk):
    m = get_object_or_404(Material, pk=pk)
    accessible_course(request, m.course_id)
    obj, created = MaterialCompletion.objects.get_or_create(student=request.user, material=m)
    if not created:
        obj.delete()   # toggle
    return redirect("course_detail", pk=m.course_id)


@role_required(STUDENT)
def submit_assignment(request, pk):
    a = get_object_or_404(Assignment.objects.select_related("course"), pk=pk)
    accessible_course(request, a.course_id)
    existing = Submission.objects.filter(assignment=a, student=request.user).first()
    if existing and existing.is_graded:
        messages.error(request, "This submission has already been graded and can no longer be changed.")
        return redirect("course_detail", pk=a.course_id)
    form = f.SubmissionForm(request.POST or None, request.FILES or None, instance=existing)
    if request.method == "POST" and form.is_valid():
        old = existing.file.name if existing and existing.file else None
        sub = form.save(commit=False)
        sub.assignment, sub.student = a, request.user
        sub.is_late = a.is_past_due
        if "file" in request.FILES:
            sub.original_name = os.path.basename(request.FILES["file"].name)[:255]
        sub.save()
        if old and old != sub.file.name:
            existing.file.storage.delete(old)
        notify([a.course.teacher], f"{request.user.display_name} submitted '{a.title}'.", f"/teach/assignments/{a.pk}/")
        messages.success(request, "Submission saved." + (" (marked as late)" if sub.is_late else ""))
        return redirect("course_detail", pk=a.course_id)
    return render(request, "elearning/form.html", {"form": form, "title": f"Submit: {a.title}", "multipart": True,
                                                  "back": "dashboard", "note": f"Deadline: {a.due_date:%d/%m/%Y %H:%M}"})


# ---------- shared ----------
@login_required
def course_detail(request, pk):
    course = accessible_course(request, pk)
    u = request.user
    ctx = {"course": course, "announcements": course.announcements.select_related("author")[:10],
           "can_manage": u.is_admin_role or course.teacher_id == u.id}
    if u.is_student:
        done = set(MaterialCompletion.objects.filter(student=u, material__course=course).values_list("material_id", flat=True))
        subs = {s.assignment_id: s for s in Submission.objects.filter(student=u, assignment__course=course)}
        ctx.update(materials=[(m, m.id in done) for m in course.materials.all()],
                   assignments=[(a, subs.get(a.id)) for a in course.assignments.all()],
                   progress=course.progress_for(u))
    else:
        ctx.update(materials=[(m, False) for m in course.materials.all()],
                   assignments=[(a, None) for a in course.assignments.annotate(n_sub=Count("submissions"))],
                   n_students=course.enrollments.count())
    return render(request, "elearning/course_detail.html", ctx)


def _send(fieldfile, name=None):
    if not fieldfile or not os.path.exists(fieldfile.path):
        raise Http404
    return FileResponse(fieldfile.open("rb"), as_attachment=True, filename=name or os.path.basename(fieldfile.name))


@login_required
def download_material(request, pk):
    m = get_object_or_404(Material, pk=pk)
    accessible_course(request, m.course_id)
    return _send(m.file)


@login_required
def download_submission(request, pk):
    s = get_object_or_404(Submission.objects.select_related("assignment__course"), pk=pk)
    u = request.user
    if not (u.is_admin_role or s.student_id == u.id or s.assignment.course.teacher_id == u.id):
        raise PermissionDenied
    return _send(s.file, s.original_name or None)
