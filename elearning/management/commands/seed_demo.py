"""Create demonstration accounts and data. Passwords are random (or given with --password) and printed once."""
import secrets
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from elearning.models import (Announcement, Assignment, Course, Enrollment, Material, Submission, User)


class Command(BaseCommand):
    help = "Create demo users, courses, assignments (safe to re-run)."

    def add_arguments(self, parser):
        parser.add_argument("--password", help="Password for all demo accounts (default: random)")

    def handle(self, *args, **o):
        pwd = o["password"] or secrets.token_urlsafe(9)
        def mk(username, role, first, last):
            u, new = User.objects.get_or_create(username=username, defaults=dict(
                role=role, first_name=first, last_name=last, email=f"{username}@example.com",
                is_staff=(role == "admin"), is_superuser=(role == "admin")))
            if new:
                u.set_password(pwd); u.save()
            return u, new
        admin, n1 = mk("admin", "admin", "Site", "Admin")
        t1, n2 = mk("teacher1", "teacher", "Amel", "Benali")
        t2, _ = mk("teacher2", "teacher", "Karim", "Haddad")
        studs = [mk(f"student{i}", "student", n, l)[0] for i, (n, l) in enumerate(
            [("Sara", "Mansouri"), ("Yacine", "Belkacem"), ("Lina", "Cherif"), ("Omar", "Zidane")], 1)]
        c1, _ = Course.objects.get_or_create(code="AI101", defaults=dict(
            title="Introduction to Machine Learning", teacher=t1, is_published=True,
            description="Supervised and unsupervised learning, evaluation, and a first project in Python."))
        c2, _ = Course.objects.get_or_create(code="DB201", defaults=dict(
            title="Relational Databases", teacher=t2, is_published=True,
            description="Relational model, SQL, normalization and transactions."))
        Course.objects.get_or_create(code="NLP301", defaults=dict(
            title="Natural Language Processing (draft)", teacher=t1, is_published=False,
            description="Draft course, not visible to students yet."))
        for s in studs[:3]:
            Enrollment.objects.get_or_create(student=s, course=c1)
        Enrollment.objects.get_or_create(student=studs[0], course=c2)
        Material.objects.get_or_create(course=c1, title="Course syllabus", defaults=dict(external_url="https://example.com/syllabus"))
        Material.objects.get_or_create(course=c1, title="Lecture 1 - What is ML?", defaults=dict(external_url="https://example.com/lecture1"))
        a1, _ = Assignment.objects.get_or_create(course=c1, title="TP1 - Linear regression", defaults=dict(
            description="Implement linear regression and report the RMSE.", due_date=timezone.now() + timedelta(days=7)))
        Assignment.objects.get_or_create(course=c2, title="TP1 - SQL queries", defaults=dict(
            description="Answer the 10 SQL questions.", due_date=timezone.now() + timedelta(days=10)))
        Announcement.objects.get_or_create(course=c1, title="Welcome!", defaults=dict(
            author=t1, body="Welcome to AI101. The first lab is due next week."))
        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        if n1 or n2:
            self.stdout.write(f"Accounts: admin, teacher1, teacher2, student1..student4  | password: {pwd}")
        else:
            self.stdout.write("Accounts already existed; passwords unchanged.")
