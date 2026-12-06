import os
from django.core.exceptions import ValidationError

ALLOWED_EXT = {".pdf", ".doc", ".docx", ".ppt", ".pptx", ".txt", ".zip", ".png", ".jpg", ".jpeg", ".py", ".ipynb"}
MAX_MB = 10

def validate_upload(f):
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in ALLOWED_EXT:
        raise ValidationError(f"File type '{ext}' is not allowed. Allowed: {', '.join(sorted(ALLOWED_EXT))}.")
    if f.size > MAX_MB * 1024 * 1024:
        raise ValidationError(f"File too large (max {MAX_MB} MB).")
