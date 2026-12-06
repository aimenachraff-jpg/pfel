# PFEL — e-Learning platform (Django)
University project (M2 IAA, 2026): courses, materials, assignments, grades, announcements, progress tracking, three roles (administrator, teacher, student).

## Install & run
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate                              # creates db.sqlite3
python manage.py seed_demo                            # demo accounts; password is random and printed once
# or choose it:  python manage.py seed_demo --password "YourDemoPassword1!"
python manage.py runserver
```
Open http://127.0.0.1:8000/ . Demo users: `admin`, `teacher1`, `teacher2`, `student1`…`student4` (password printed by `seed_demo`).
Own admin: `python manage.py createsuperuser` (automatically gets the administrator role).

## Configuration
Optional `.env` (see `.env.example`): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`. Without a secret key a random one is generated at startup (development only). No credentials are stored in the code.

## Tests
```bash
python manage.py test        # 54 tests, about 1 minute
```

## Demo script (5 min)
1. teacher1: dashboard → open *AI101* → add material → create assignment → post announcement.
2. student4: sign in → catalogue → enroll in AI101 → mark material done → submit assignment (see progress bar).
3. teacher1: assignment → submissions → grade with feedback.
4. student4: *My grades* + notification bell.
5. admin: Users → create a teacher, change a role.

## Documentation
- **Project report:** [`PROJECT-REPORT.md`](PROJECT-REPORT.md) — full deliverable report (scope, architecture, data model, security, tests, limitations).
- **Report PDF:** [`PFEL-Project-Report.pdf`](PFEL-Project-Report.pdf) — A4 version submitted with the project; includes the use-case, class, sequence, activity and ERD diagrams.
- `docs/01-requirements.md`, `docs/02-design.md` (UML, ERD, schema, architecture), `docs/03-test-report.md`, `docs/04-presentation-notes.md`.
- Diagram sources and rendered images: `docs/figures/`.

Rebuild the PDF (requires Pandoc + XeLaTeX):

```powershell
.\docs\build-report.ps1
```

## Limitations
No private messaging/forum, quizzes, e-mail notifications or password reset; SQLite; uploads checked by extension and size only. See docs/03-test-report.md for what was and was not tested.
