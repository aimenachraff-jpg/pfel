from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from .models import (User, Course, Material, Assignment, Submission, Announcement)


class RegisterForm(UserCreationForm):
    """Public registration: always creates a STUDENT (role is never taken from the request)."""
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for f in ("first_name", "last_name", "email"):
            self.fields[f].required = True

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.STUDENT
        if commit:
            user.save()
        return user


class AdminUserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "role")


class AdminUserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "role", "is_active")


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ("code", "title", "description", "is_published", "open_enrollment")
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class AdminCourseForm(CourseForm):
    class Meta(CourseForm.Meta):
        fields = ("teacher",) + CourseForm.Meta.fields


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ("title", "description", "file", "external_url")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

    def clean(self):
        data = super().clean()
        if not data.get("file") and not data.get("external_url"):
            raise forms.ValidationError("Provide a file or an external link.")
        return data


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = ("title", "description", "due_date", "max_grade")
        widgets = {"description": forms.Textarea(attrs={"rows": 4}),
                   "due_date": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M")}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["due_date"].input_formats = ["%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M"]

    def clean_due_date(self):
        d = self.cleaned_data["due_date"]
        if not self.instance.pk and d < timezone.now():
            raise forms.ValidationError("The deadline must be in the future.")
        return d


class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ("file", "comment")
        widgets = {"comment": forms.Textarea(attrs={"rows": 3})}


class GradeForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ("grade", "feedback")
        widgets = {"feedback": forms.Textarea(attrs={"rows": 4})}

    def clean_grade(self):
        g = self.cleaned_data.get("grade")
        if g is None:
            raise forms.ValidationError("A grade is required.")
        if g < 0 or g > self.instance.assignment.max_grade:
            raise forms.ValidationError(f"Grade must be between 0 and {self.instance.assignment.max_grade}.")
        return g


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ("title", "body")
        widgets = {"body": forms.Textarea(attrs={"rows": 4})}
