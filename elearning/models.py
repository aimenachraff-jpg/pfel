import os
import uuid
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from .validators import validate_upload


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "admin", "Administrator"
        TEACHER = "teacher", "Teacher"
        STUDENT = "student", "Student"

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.STUDENT)

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

    @property
    def is_admin_role(self): return self.role == self.Role.ADMIN
    @property
    def is_teacher(self): return self.role == self.Role.TEACHER
    @property
    def is_student(self): return self.role == self.Role.STUDENT
    @property
    def display_name(self): return self.get_full_name() or self.username


def upload_path(instance, filename):
    """Random file name on disk; the original name is kept in the model."""
    return f"{instance.__class__.__name__.lower()}/{uuid.uuid4().hex}{os.path.splitext(filename)[1].lower()}"


class Course(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=150)
    description = models.TextField()
    teacher = models.ForeignKey(User, on_delete=models.PROTECT, related_name="courses_taught",
                                limit_choices_to={"role": "teacher"})
    is_published = models.BooleanField(default=False, help_text="Visible in the catalogue for students.")
    open_enrollment = models.BooleanField(default=True, help_text="Students may enroll themselves.")
    created_at = models.DateTimeField(auto_now_add=True)
    students = models.ManyToManyField(User, through="Enrollment", related_name="courses_followed")

    class Meta:
        ordering = ["code"]

    def __str__(self): return f"{self.code} - {self.title}"

    def progress_for(self, student):
        """Percentage of materials completed + assignments submitted."""
        materials = self.materials.count()
        assignments = self.assignments.count()
        total = materials + assignments
        if total == 0:
            return 0
        done = (MaterialCompletion.objects.filter(student=student, material__course=self).count()
                + Submission.objects.filter(student=student, assignment__course=self).count())
        return round(100 * done / total)


class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "course"], name="uniq_enrollment")]


class Material(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="materials")
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to=upload_path, validators=[validate_upload], blank=True)
    external_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self): return self.title


class MaterialCompletion(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    material = models.ForeignKey(Material, on_delete=models.CASCADE, related_name="completions")
    completed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["student", "material"], name="uniq_completion")]


class Assignment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="assignments")
    title = models.CharField(max_length=150)
    description = models.TextField()
    due_date = models.DateTimeField()
    max_grade = models.PositiveSmallIntegerField(default=20, validators=[MinValueValidator(1)])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["due_date"]

    def __str__(self): return self.title

    @property
    def is_past_due(self): return timezone.now() > self.due_date


class Submission(models.Model):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="submissions")
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name="submissions")
    file = models.FileField(upload_to=upload_path, validators=[validate_upload])
    original_name = models.CharField(max_length=255, blank=True)
    comment = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now=True)
    is_late = models.BooleanField(default=False)
    grade = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                validators=[MinValueValidator(0)])
    feedback = models.TextField(blank=True)
    graded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["assignment", "student"], name="uniq_submission")]

    @property
    def is_graded(self): return self.grade is not None


class Announcement(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="announcements")
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=150)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications")
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


def notify(users, message, link=""):
    Notification.objects.bulk_create([Notification(user=u, message=message[:255], link=link) for u in users])
