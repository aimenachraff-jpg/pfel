from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from . import models

admin.site.register(models.User, UserAdmin)
for m in (models.Course, models.Enrollment, models.Material, models.Assignment,
          models.Submission, models.Announcement, models.Notification):
    admin.site.register(m)
