---
title: "PFEL — e-Learning Platform"
author: "M2 IAA — Module PFEL"
date: "6 December 2026"
lang: en
---

```{=latex}
\newpage
```

# Executive summary

**PFEL** is a web-based e-learning platform built with Python and Django for a single educational institution. It supports the complete teaching cycle: an administrator manages accounts and roles, teachers create and publish courses, students enrol and follow learning materials, assignments are submitted and graded, and every important event produces an in-app notification.

The application is deliberately a **Django monolith**: server-rendered templates, one relational database, and one small CSS design system. This keeps the project easy to install, demonstrate and defend orally, while still covering authentication, authorization, file uploads, relational integrity and automated testing.

The functional scope covers **16 requirements** grouped around three roles (administrator, teacher, student) plus a visitor. All 16 are implemented. Authorization is enforced **server-side**, not only by hiding buttons. Uploaded files are stored under random names and served only through permission-checked views. Progress is calculated per course from completed materials and submitted assignments.

**Verification status:** the automated suite contains **54 tests**; the last run on 6 December 2026 finished with **54 tests, 0 failures, 0 errors** in 36.1 seconds (Python 3.10.11, Django 5.2.20, SQLite). A prior manual HTTP smoke test also confirmed the main pages and the expected `403` on an administrator page accessed by a student.

| Item | Value |
|---|---|
| Project | PFEL — e-Learning Platform |
| Module | PFEL, M2 IAA, 2026 |
| Stack | Python 3, Django 5.2, SQLite, HTML templates, one CSS file |
| Roles | Administrator, teacher, student, visitor |
| Automated tests | 54 passing |
| Repository | <https://github.com/aimenachraff-jpg/pfel> |
| Report formats | Markdown (`PROJECT-REPORT.md`) and PDF (`PFEL-Project-Report.pdf`) |

# Context, objectives and scope

## Context

The project was produced for the **PFEL module of the M2 IAA programme (2026)**. The subject asks for an e-learning platform that eases course management, teacher–student interaction and learning follow-up. The target is a single institution and a locally hosted demonstration, not a multi-tenant commercial product.

## Objectives

1. Provide a clear course-management workflow for teachers.
2. Give students a simple place to find courses, materials, deadlines, grades and feedback.
3. Give administrators control over accounts and roles without exposing privileged operations to public sign-up.
4. Enforce security rules on the server: authentication, role checks, object ownership, CSRF protection and private file access.
5. Keep the stack small enough to install with a few commands and to explain in an oral defence.
6. Prove the behaviour with an automated test suite rather than only manual clicking.

## In scope

- Registration, login and logout; public registration creates **students only**.
- User administration: create accounts, change roles, activate/deactivate accounts.
- Course creation, editing, publication and enrollment control.
- Student catalogue with search and self-enrollment.
- Learning materials as files or external links; per-student completion tracking.
- Assignments with deadline and maximum grade; file submissions and resubmissions.
- Grading with feedback, late flag and submission locking after grading.
- Course announcements and in-app notifications.
- Role-specific dashboards and per-course progress indicators.
- Permission-checked downloads of materials and submissions.
- Seed command for demonstration data and a 54-test automated suite.

## Out of scope

The following items were consciously excluded to keep the project focused and defensible:

- Private messaging and discussion forums.
- Quizzes and automatic assessment.
- E-mail notifications and password reset by e-mail.
- Payment, multi-institution tenancy, mobile applications and a public REST API.
- Production deployment (HTTPS, reverse proxy, PostgreSQL, object storage, backups).
- Malware/content scanning of uploaded files; only extension and size are validated.

These exclusions are limitations, not hidden omissions. Section 14 explains their impact and the most valuable next steps.

## Assumptions

- One institution, one web application, one role per account.
- Grades use a per-assignment maximum, default **20** (the Algerian scale).
- Students may submit after the deadline; the submission is **flagged late**, and the teacher decides the penalty. A graded submission can no longer be changed.
- Course progress is `(materials completed + assignments submitted) / (materials + assignments)`, rounded to a percentage.
- The demonstration runs locally with SQLite and Django's development server.

# Actors and permissions

| Actor | Description |
|:----------|:--------------------------------------------------------|
| Visitor | Not authenticated. Can see the landing page, log in, or sign up as a student. |
| Student | Enrols in published courses, reads materials, marks them done, submits assignments, sees grades and notifications. |
| Teacher | Owns courses; publishes materials, assignments and announcements; reviews submissions and grades them. |
| Administrator | Manages users and roles, sees all courses, and may manage any course. Cannot demote or deactivate their own account. |

The complete use-case diagram is reproduced in Appendix D.1; four detailed use-case specifications (submit, grade, enrol, manage users) are in `docs/02-design.md`. The matrix below is the compact view of the same permissions.

```{=latex}
\needspace{17\baselineskip}
```

| Capability | Visitor | Student | Teacher | Administrator |
|---|---:|---:|---:|---:|
| Register / log in | Yes | — | — | — |
| Browse catalogue | — | Yes | — | — |
| Enrol / leave | — | Yes | — | — |
| Read course | — | Yes (enrolled, published) | Yes (own) | Yes (all) |
| Mark material done | — | Yes | — | — |
| Submit assignment | — | Yes | — | — |
| Create/edit course | — | — | Yes (own) | Yes (all) |
| Add course content | — | — | Yes (own) | Yes (all) |
| Grade submissions | — | — | Yes (own) | Yes (all) |
| View students | — | — | Yes (own) | Yes (all) |
| Manage users | — | — | — | Yes |
| Receive notifications | — | Yes | Yes | Yes |

**How permissions are enforced.** `elearning/permissions.py` contains a `role_required` decorator built on `login_required`, plus object-level helpers:

- `owned_course(request, pk)` returns a course only if the current user is an administrator or the teacher who owns it; otherwise it raises `PermissionDenied` (`403`).
- `accessible_course(request, pk)` allows an administrator, the owning teacher, or a student who is enrolled in a **published** course. Anyone else gets `403`.
- Templates only hide controls for presentation. The tests explicitly check that direct URL access is refused, so hiding a button is never the security boundary.

# Functional requirements coverage

All 16 functional requirements from `docs/01-requirements.md` are implemented.

| ID | Requirement | Implementation | Status |
|:---|:---------------------|:-----------------------------|:-----|
| F1 | Register (student), log in, log out | `RegisterForm`, Django auth views, role forced to student | Done |
| F2 | Create/edit/disable users and assign roles | `admin_users`, `admin_user_create`, `admin_user_edit` | Done |
| F3 | List all courses | `admin_courses` | Done |
| F4 | Create, edit, publish/unpublish a course | `course_create`, `course_edit`, `course_toggle_publish` | Done |
| F5 | Add/delete learning material (file or link) | `material_create`, `material_delete`, `MaterialForm.clean` | Done |
| F6 | Create/delete assignment with deadline and max grade | `assignment_create`, `assignment_delete`, `AssignmentForm` | Done |
| F7 | Post course announcements | `announcement_create` | Done |
| F8 | View enrolled students and their progress | `course_students` + `Course.progress_for` | Done |
| F9 | Browse/search the catalogue of published courses | `catalog` with title/code search | Done |
| F10 | Enrol / leave a course when enrollment is open | `enroll`, `unenroll`, `open_enrollment` flag | Done |
| F11 | Access materials, mark them as done | `course_detail`, `material_complete` (toggle) | Done |
| F12 | Submit/re-submit a file before grading | `submit_assignment`, unique submission per pair | Done |
| F13 | Review submissions, grade 0..max, give feedback | submissions list + `GradeForm` | Done |
| F14 | See grades, feedback, deadlines and progress | `my_grades`, student dashboard, course page | Done |
| F15 | Receive notifications for course events | `notify()` + `Notification` model + `notifications` view | Done |
| F16 | Role-specific dashboards | `dashboard` dispatches to admin/teacher/student templates | Done |

# Non-functional requirements

| ID | Requirement | How it is met | Evidence |
|:---|:-----------------|:---------------------------------|:------------------------|
| N1 | Security | PBKDF2 password hashing, server-side role and object checks, CSRF middleware, template auto-escaping, `X-Frame-Options: DENY`, HttpOnly cookies | `RoleAccessTests`, `AssignmentAndGradeTests`, settings |
| N2 | Privacy | Uploads stored outside public URLs with random UUID names; downloads go through permission-checked views | `MaterialAndProgressTests`, `AssignmentAndGradeTests` |
| N3 | Validation | Django forms and validators; extension whitelist; 10 MB limit; grade range; future deadline; file-or-link rule | `forms.py`, `validators.py`, negative tests |
| N4 | Usability | One responsive CSS design system, role dashboards, clear navigation, feedback messages, notification badge | `static/css/style.css`, templates |
| N5 | Maintainability | Small Django app, clear module split, 54 automated tests, documentation set | `elearning/`, `docs/` |
| N6 | Portability | SQLite and one declared dependency (`Django>=5.2,<7`); three commands to run | `requirements.txt`, README |
| N7 | Integrity | Foreign keys, unique constraints, `PROTECT` on course teacher, validation rules, atomic ORM writes | `DatabaseConstraintTests` |

# Architecture and technology

## Stack and rationale

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3 | Readable, widely used in teaching, strong ecosystem |
| Framework | Django 5.2 | Built-in auth, ORM, forms, CSRF, migrations and admin |
| Database | SQLite | Zero-setup relational database, ideal for a local demo |
| UI | Django templates + one CSS file | No JavaScript framework to build or defend; fewer moving parts |
| Files | Django `FileField` + permission-checked `FileResponse` | Private uploads without exposing `MEDIA_ROOT` |
| Tests | Django `TestCase` | Real database, real forms, real permission checks; no mocking needed |

The project uses the **Django MTV** pattern (Model–Template–View). There is no separate frontend build, no API layer and no JavaScript dependency. For this scope, that is a feature: every behaviour is traceable to a Python view or model method.

## Request architecture

```text
Browser
   | HTTP
   v
config/urls.py  ->  elearning/urls.py
                         |
                         v
                    views.py  --------------------------+
                    |      |                            |
                    v      v                            v
             forms.py   permissions.py            templates/*.html
                    |      |                            |
                    v      v                            |
               validators.py                         |
                         \                            /
                          v                          v
                     models.py (Django ORM)     static/css/style.css
                          |
                          v
                     db.sqlite3 + media/ (files only through FileResponse)
```

Key points:

- `permissions.py` is consulted **before** data is read or changed.
- `forms.py` owns input validation, including file type and size, grade bounds, future deadlines and the material file-or-link rule.
- `models.py` owns data rules and convenience methods such as `Course.progress_for()` and `Submission.is_graded`.
- `context.py` adds the unread-notification count to every authenticated page.
- Files are never linked directly from `MEDIA_ROOT`; `download_material` and `download_submission` check access first.

## Project structure

```text
pfel/
├── manage.py                  Django entry point
├── requirements.txt           Django>=5.2,<7
├── README.md                  Install, demo and limitations
├── PROJECT-REPORT.md          This report (Markdown source)
├── PFEL-Project-Report.pdf    This report (PDF deliverable)
├── .env.example               Optional environment variables
├── config/                    settings.py, urls.py, wsgi.py
├── elearning/
│   ├── models.py              User, Course, Enrollment, Material, ...
│   ├── views.py               All request handlers
│   ├── forms.py               Registration, course, material, grade forms
│   ├── permissions.py         Role decorator + object-level checks
│   ├── validators.py          Upload extension and size rules
│   ├── urls.py                30 application routes
│   ├── admin.py               Django admin registration
│   ├── context.py             Unread notification count
│   ├── tests.py               54 automated tests
│   ├── migrations/            Initial schema
│   └── management/commands/   seed_demo.py
├── templates/                 base, registration, elearning pages
├── static/css/style.css       Single responsive design system
└── docs/                      Requirements, design, test report, notes
```

# Data model

## Entities

| Model | Purpose | Key fields and constraints |
|---|---|---|
| `User` | Custom user with one role | `username` unique, password hash, `role` in admin/teacher/student, `is_active`; superuser is forced to administrator |
| `Course` | A taught course | `code` unique, title, description, `teacher` FK (`PROTECT`), `is_published`, `open_enrollment` |
| `Enrollment` | Student membership in a course | FKs to student and course; `UNIQUE(student, course)` |
| `Material` | Course resource | FK course, title, description, optional file, optional external URL; form requires at least one of file/link |
| `MaterialCompletion` | Student marked a material done | FKs to student and material; `UNIQUE(student, material)` |
| `Assignment` | Graded task | FK course, title, description, `due_date`, `max_grade >= 1` |
| `Submission` | Student work for an assignment | FKs to assignment and student; file, original name, comment, submitted date, late flag, nullable grade, feedback, graded date; `UNIQUE(assignment, student)` |
| `Announcement` | Course news | FK course, author, title, body, created date |
| `Notification` | In-app message | FK user, message, optional link, read flag, created date |

## Relationships

```text
User 1 ---- * Course            (teacher; PROTECT)
User * ---- * Course            (through Enrollment; CASCADE on course)
Course 1 -- * Material 1 ---- * MaterialCompletion * ---- 1 User
Course 1 -- * Assignment 1 -- * Submission * ---- 1 User
Course 1 -- * Announcement * ---- 1 User   (author)
User 1 ---- * Notification
```

The corresponding UML class diagram is in Appendix D.2 and the entity–relationship diagram in Appendix D.4; the full relational schema is in `docs/02-design.md`.

## Integrity rules

- A student cannot enrol twice in the same course (database unique constraint).
- A student has at most one submission per assignment; resubmission updates that row.
- A material can be marked complete only once per student.
- Course codes are unique.
- Deleting a course cascades to its enrollments, materials, assignments, submissions and announcements.
- A teacher who owns courses cannot be deleted while those courses exist (`PROTECT`).
- A grade must be between `0` and the assignment's `max_grade`; `max_grade` must be at least 1.
- A graded submission is locked against further student changes.
- Public registration can never create a teacher or administrator.

# Key workflows

| Workflow | Main steps | Rules enforced |
|---|---|---|
| Registration | Visitor submits username, name, e-mail and password | Role fixed to student; password confirmation and Django validators; automatic login |
| Course setup | Teacher creates a course, edits details, publishes it | Owner-only edits; unique code; draft courses hidden from students |
| Enrollment | Student searches the catalogue and enrols | Course must be published and `open_enrollment` must be true; duplicate prevented |
| Materials | Teacher uploads a file or adds a link; student marks it done | File or link required; extension and size checked; completion is idempotent/toggle |
| Submission | Student uploads a file before or after the deadline | Must be enrolled and course published; file required; late flag set if past due; graded work locked |
| Grading | Teacher opens the assignment, downloads work, enters grade and feedback | Only owning teacher/admin; grade within 0..max; student notified; timestamp recorded |
| Announcement | Teacher posts news for a course | Only owning teacher/admin; enrolled students notified |
| Notification | System creates messages for relevant users | Bulk insert; unread count shown in navigation; mark-all-read on the notifications page |

## Submission and grading sequence

![Submission and grading sequence.](docs/figures/sequence.png){width=100%}

The same flow is shown with its decision points in the activity diagram in Appendix D.3.

## Progress calculation

`Course.progress_for(student)` counts:

- materials the student has completed, plus
- assignments for which the student has a submission,

divided by the total number of materials and assignments in the course. The result is rounded to an integer percentage. A course with no materials and no assignments returns `0` rather than dividing by zero. The teacher's student list and the student's dashboard use the same method, so both sides see the same number.

## Notifications

Notifications are created with `notify(users, message, link)`, which uses `bulk_create`. Events that notify:

- new material, assignment or announcement → enrolled students;
- new submission → owning teacher;
- new grade → the student;
- new enrollment → the owning teacher.

The navigation bar shows an unread badge via `elearning/context.py`; the notifications page lists the latest 50 and marks all as read on POST.

# Design decisions and trade-offs

| Decision | Rationale | Trade-off |
|---|---|---|
| Django monolith, no SPA | Fewer moving parts; built-in auth, forms, CSRF and ORM; easy oral defence | Less interactive than a JavaScript frontend |
| SQLite | Zero configuration, relational, portable for a demo | Not suitable for high concurrency or production writes |
| Custom `User` with a `role` field | One account, one role; simple checks; no separate profile table | Less flexible than a full RBAC/permission model |
| Public sign-up only for students | Prevents privilege escalation through the public form | Teachers must be created by an administrator |
| Server-side authorization helpers | Security cannot depend on hidden buttons | Every new view must remember to use the helpers |
| Late submissions are flagged, not blocked | Pedagogical choice: the teacher decides the penalty | Requires the teacher to notice the late flag |
| Graded submissions are locked | Protects the integrity of a recorded grade | Students cannot correct a file after grading without teacher action |
| Random file names + permission-checked downloads | Uploaded work is not publicly guessable or directly reachable | Django must stream files; no CDN/offload |
| In-app notifications instead of e-mail | No SMTP dependency, works offline for the demo | Users must log in to see updates |
| One CSS file | Consistent design and no build step | Less component tooling than a framework |

# Security and privacy

| Control | Implementation | Verification |
|---|---|---|
| Password storage | Django's PBKDF2 hasher; no plaintext passwords | Authentication tests; hashed-password test |
| Authentication | `login_required` on private views; Django auth views | Anonymous redirect tests |
| Role authorization | `role_required(...)` decorator | Student → admin/teacher pages return `403`; teacher → admin returns `403` |
| Object authorization | `owned_course` and `accessible_course` | Teacher isolation, draft/unenrolled course `403`, grading by non-owner refused |
| CSRF | `CsrfViewMiddleware`; POST forms include tokens | CSRF-enforced test |
| State-changing methods | `@require_POST` on toggle/delete/enroll/unenroll/complete | GET on state-changing views returns `405` |
| XSS | Django template auto-escaping; no `safe` on user content | Form and template review |
| Clickjacking | `X_FRAME_OPTIONS = "DENY"` | Settings |
| Session cookies | `SESSION_COOKIE_HTTPONLY = True`; secure cookies when `DEBUG=0` | Settings |
| Upload validation | Extension whitelist, 10 MB limit, random UUID disk name | `.exe` rejected, oversized file rejected, original name preserved only as metadata |
| File privacy | `MEDIA_ROOT` not exposed by URL; downloads check course/submission access | Material/submission privacy tests |
| SQL injection | Django ORM parameterization; no raw SQL | Code review |
| Admin self-protection | Cannot deactivate or demote own account | Admin edit rule |
| Secrets | `DJANGO_SECRET_KEY` from environment; random key generated in development if absent; `.env` ignored | `.env.example`, `.gitignore` |
| IDOR | Every object fetch is followed by an ownership/access check | Role access tests |

**Not covered by the current implementation:** rate limiting, two-factor authentication, e-mail verification, password reset, malware/content scanning, security headers beyond those listed, HTTPS termination, and a production deployment checklist (`check --deploy`). These are appropriate next steps for a real deployment, but they are outside the teaching-demo scope.

# User interface and routes

The interface is server-rendered and responsive. A single CSS file defines the layout, cards, tables, forms, buttons, alert messages and a mobile breakpoint. The main screens are:

- Landing page with course count and login/register actions.
- Login and student registration pages.
- Three role-specific dashboards.
- Course catalogue with search and enrollment actions.
- Course detail page with materials, assignments, announcements and progress.
- Forms for course, material, assignment, announcement, submission and grading.
- Student "My grades" page and notifications page.
- Administrator user list, user form and all-courses overview.

The application exposes **30 routes** under `elearning/urls.py`, grouped by role. They cover public authentication, role-specific dashboards, administrator user management, teacher course/content/grade operations under `/teach/`, student catalogue/submission/grade operations, and permission-checked file downloads. Appendix A lists every route.

# Testing and verification

## Strategy

The suite uses Django `TestCase`, which creates an isolated test database and exercises the real URL routing, views, forms, permissions and ORM constraints. There is no mocking of the security layer. Tests are grouped by concern:

| Test class | Tests | Focus |
|---|---:|---|
| `AuthTests` | 6 | Registration, login/logout, password hashing, student-only role, anonymous redirect |
| `RoleAccessTests` | 11 | Role isolation, ownership, draft/unenrolled access, CSRF, GET on POST-only views, dashboards |
| `CourseTests` | 8 | Course creation, duplicate code, publish toggle, catalogue visibility, enrollment rules |
| `MaterialAndProgressTests` | 6 | Upload/download permissions, file-or-link rule, extension/size rejection, progress transitions |
| `AssignmentAndGradeTests` | 13 | Creation, deadline, submission/resubmission, late flag, grading bounds, locking, privacy |
| `AnnouncementTests` | 3 | Author restrictions, enrolled-only notification, mark-as-read |
| `DatabaseConstraintTests` | 7 | Unique enrollment/submission/completion/code, cascade, `PROTECT`, superuser role |
| **Total** | **54** | |

## Executed result

Command run from the project root on **6 December 2026**:

```bash
python manage.py test
```

```text
Found 54 test(s).
System check identified no issues (0 silenced).
Ran 54 tests in 36.099s

OK
```

Environment: Windows, Python 3.10.11, Django 5.2.20, SQLite. The suite is slower than a pure unit test suite because passwords are really hashed and the database is really created and destroyed.

## Manual smoke test

A previous HTTP smoke test, recorded in `docs/03-test-report.md`, confirmed:

- `migrate` and `seed_demo` complete successfully;
- home page returns `200`;
- student login returns `302` and the redirect target works;
- dashboard, catalogue, course page and grades return `200`;
- `/manage/users/` as a student returns `403`.

## Not executed

The following checks were not performed and are stated honestly in the test report:

- Visual inspection in real browsers and on a physical phone (the CSS is responsive by construction, not visually audited).
- Accessibility audit (WCAG), cross-browser matrix and load/performance tests.
- Production hardening (`DEBUG=0`, HTTPS, `check --deploy`, secure proxy headers).
- Malware/content scanning of uploaded files.

# Installation and demo guide

## Prerequisites

- Python 3.10 or newer.
- `pip`.
- No database server: SQLite is created automatically.

## Windows

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --password "YourDemoPassword1!"
python manage.py runserver
```

## Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --password "YourDemoPassword1!"
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The seed command creates demo accounts and sample courses. If no `--password` is given, a random password is generated and printed once. If the accounts already exist, the command leaves their passwords unchanged.

## Demo accounts

| Username | Role | Notes |
|---|---|---|
| `admin` | Administrator | Also a Django superuser |
| `teacher1` | Teacher | Owns AI101 and the draft NLP301 |
| `teacher2` | Teacher | Owns DB201 |
| `student1` … `student4` | Students | `student1`–`student3` are enrolled in AI101; `student1` is also in DB201 |

Use the password passed to `seed_demo` (or the one printed by the command). All demo accounts share that password until changed.

## Five-minute demonstration script

1. **Teacher:** sign in as `teacher1`; open **AI101**; add a material; create an assignment; post an announcement.
2. **Student:** sign in as `student4`; open the catalogue; enrol in AI101; mark a material done; submit the assignment and observe the progress bar.
3. **Teacher:** open the assignment; review the submission; enter a grade and feedback.
4. **Student:** open **My grades** and the notification bell to see the grade and feedback.
5. **Administrator:** sign in as `admin`; create a teacher account or change a role; show that a student cannot open `/manage/users/`.

## Reset the demo

```bash
# Stop the server first. This deletes the local demo database and uploads.
rm db.sqlite3
rm -rf media
python manage.py migrate
python manage.py seed_demo --password "YourDemoPassword1!"
```

On PowerShell, use `Remove-Item db.sqlite3` and `Remove-Item -Recurse media` instead of `rm`.

# Limitations and future work

| Limitation | Impact | Recommended next step |
|---|---|---|
| SQLite only | Fine for a demo; not for concurrent production writes | Switch to PostgreSQL; settings change plus migrations |
| No e-mail | Users must log in to see notifications; no password reset | Add SMTP/transactional e-mail and password-reset views |
| No quizzes/forum | Communication is one-way announcements plus feedback | Add quizzes and a course discussion board if pedagogically required |
| Upload checks are extension + size only | A malicious file with an allowed extension could pass | Add content sniffing and malware scanning; restrict by role |
| No visual/accessibility audit | Responsive layout may have issues on some devices or assistive tech | Browser/device testing and a WCAG 2.2 AA audit |
| No production hardening | `DEBUG` defaults to on; no HTTPS/proxy configuration | Add production settings, `check --deploy`, HTTPS and secure headers |
| No rate limiting/2FA | Brute-force and credential-stuffing resistance is limited | Add throttling and optional 2FA for staff accounts |
| No API | Integrations and mobile clients are not supported | Add a permissioned REST API if needed |
| No background jobs | Notifications are synchronous and in-app only | Add a task queue for e-mail and heavy work |
| No audit log | Administrative changes are not historically tracked | Add an append-only audit trail for role and grade changes |

A sensible roadmap is: (1) production settings and PostgreSQL, (2) e-mail notifications and password reset, (3) accessibility and browser testing, (4) content scanning and rate limiting, then (5) quizzes/forum/API as optional teaching extensions.

# Deliverable contents and repository

| Deliverable | Location | Purpose |
|---|---|---|
| Project report (Markdown) | `PROJECT-REPORT.md` | Editable source of this document |
| Project report (PDF) | `PFEL-Project-Report.pdf` | Submission-ready report for the teacher |
| Application source | `config/`, `elearning/`, `templates/`, `static/` | The Django project |
| Automated tests | `elearning/tests.py` | 54 tests covering auth, roles, courses, files, grading and constraints |
| Demo seed | `seed_demo.py` | Django management command; reproducible demo accounts and sample courses |
| Requirements analysis | `docs/01-requirements.md` | Actors, F1–F16, N1–N7, assumptions |
| Design document | `docs/02-design.md` | UML, ERD, schema, architecture, sequence and activity diagrams |
| Diagram sources | `docs/figures/` | Mermaid/SVG sources and rendered PNGs used in this report |
| Test report | `docs/03-test-report.md` | Executed tests and explicitly untested areas |
| Presentation notes | `docs/04-presentation-notes.md` | Likely oral questions and answers |
| Install/demo guide | `README.md` | Quick start, demo script and limitations |
| Configuration example | `.env.example` | Secret key, debug flag, allowed hosts; no real credentials |

**Repository:** <https://github.com/aimenachraff-jpg/pfel>

```bash
git clone https://github.com/aimenachraff-jpg/pfel.git
cd pfel
python -m venv venv
# Windows: .\venv\Scripts\activate
# Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo --password "YourDemoPassword1!"
python manage.py runserver
```

**Excluded from version control:** `venv/`, `db.sqlite3`, `media/`, `.env`, `__pycache__/` and `*.pyc`. The database and uploaded files are local state; the seed command recreates the demo. No real secret is committed; `.env.example` contains placeholders only.

# Conclusion

PFEL meets the subject's core goal: it gives a single institution a coherent, role-based workflow for courses, materials, assignments, grading and learning follow-up. The implementation is small enough to understand end-to-end, but it does not cut corners on the essentials: server-side authorization, private file delivery, validation, relational integrity and automated tests.

The project is **ready to demonstrate locally** and **ready to submit** as source code plus report. Its main limitations are deliberate: SQLite, in-app notifications, no e-mail/quiz/forum, and no production hardening. These are documented rather than hidden, and each has a clear next step.

# References

- Django documentation: <https://docs.djangoproject.com/>
- Django authentication and permissions: <https://docs.djangoproject.com/en/5.2/topics/auth/>
- OWASP Top 10: <https://owasp.org/www-project-top-ten/>
- WCAG 2.2: <https://www.w3.org/TR/WCAG22/>
- Project requirements, design and test report: `docs/01-requirements.md`, `docs/02-design.md`, `docs/03-test-report.md`

```{=latex}
\appendix
```

# Route map

All routes below are defined in `elearning/urls.py`; `config/urls.py` also mounts the Django admin at `/django-admin/`. This is the complete route map (30 application routes).

**Public and authentication**

- `GET /` — public landing page.
- `GET/POST /login/` — Django login.
- `POST /logout/` — Django logout.
- `GET/POST /register/` — public student registration.

**Shared authenticated**

- `GET /dashboard/` — role-specific dashboard.
- `GET/POST /notifications/` — list notifications; POST marks all as read.
- `GET /courses/<id>/` — course detail for an administrator, the owning teacher, or an enrolled student in a published course.

**Administrator**

- `GET /manage/users/` — user list and search.
- `GET/POST /manage/users/new/` — create a user.
- `GET/POST /manage/users/<id>/edit/` — edit role and status.
- `GET /manage/courses/` — all courses.

**Teacher (and administrator)**

- `GET/POST /teach/courses/new/` — create a course.
- `GET/POST /teach/courses/<id>/edit/` — edit an owned course.
- `POST /teach/courses/<id>/toggle/` — publish/unpublish.
- `GET /teach/courses/<id>/students/` — enrolled students and progress.
- `GET/POST /teach/courses/<id>/materials/new/` — add a material.
- `POST /teach/materials/<id>/delete/` — delete a material.
- `GET/POST /teach/courses/<id>/assignments/new/` — create an assignment.
- `GET /teach/assignments/<id>/` — submissions list and average.
- `POST /teach/assignments/<id>/delete/` — delete an assignment.
- `GET/POST /teach/submissions/<id>/grade/` — grade a submission.
- `GET/POST /teach/courses/<id>/announce/` — post an announcement.

**Student**

- `GET /catalog/` — published course catalogue with search.
- `POST /courses/<id>/enroll/` — enrol in an open, published course.
- `POST /courses/<id>/unenroll/` — leave a course.
- `GET /grades/` — grades, feedback and pending work.
- `POST /materials/<id>/complete/` — toggle material completion.
- `GET/POST /assignments/<id>/submit/` — submit or resubmit work.

**Files**

- `GET /files/material/<id>/` — permission-checked material download.
- `GET /files/submission/<id>/` — permission-checked submission download.

# Requirements-to-tests traceability

| Requirement | Main test coverage |
|---|---|
| F1 Registration/login/logout | `AuthTests` — registration, role forcing, login/logout, wrong password, anonymous redirect |
| F2 User/role administration | `RoleAccessTests`, `DatabaseConstraintTests` — admin-only access, superuser role, self-protection |
| F3 All courses list | `RoleAccessTests` — admin page access |
| F4 Course create/edit/publish | `CourseTests` — owner creation, duplicate code, publish toggle, draft visibility |
| F5 Materials | `MaterialAndProgressTests` — file/link rule, extension/size rejection, download permission |
| F6 Assignments | `AssignmentAndGradeTests` — creation, deadline validation, delete |
| F7 Announcements | `AnnouncementTests` — posting and role restriction |
| F8 Students and progress | `CourseTests`, `MaterialAndProgressTests` — student list and progress transitions |
| F9 Catalogue/search | `CourseTests` — published-only catalogue, search |
| F10 Enrol/leave | `CourseTests` — duplicate enrollment, closed/draft refusal |
| F11 Materials completion | `MaterialAndProgressTests` — progress 0→50→100→50 |
| F12 Submission/resubmission | `AssignmentAndGradeTests` — file required, no duplicate, late flag, unenrolled refusal |
| F13 Grading | `AssignmentAndGradeTests` — bounds, owner-only, feedback, locking |
| F14 Grades/progress visibility | `AssignmentAndGradeTests`, `MaterialAndProgressTests` — student view and notifications |
| F15 Notifications | `AnnouncementTests`, `AssignmentAndGradeTests` — enrolled-only, grade notification, mark read |
| F16 Dashboards | `RoleAccessTests` — per-role dashboard rendering |

# Oral defence notes

- **Why Django + SQLite?** Built-in auth, ORM, CSRF and migrations; one dependency; relational integrity; trivially portable. Production would switch `DATABASES` to PostgreSQL.
- **How are roles enforced?** `role_required` plus object-level `owned_course` / `accessible_course`; templates only hide controls. Tests prove the `403`s.
- **Why can't someone sign up as a teacher?** The public form never reads `role`; `RegisterForm.save()` forces `STUDENT`; a test asserts it.
- **How are uploads secured?** Extension whitelist, 10 MB limit, random UUID names, files outside public URLs, permission-checked `FileResponse`.
- **How is progress computed?** `Course.progress_for`: completed materials plus submitted assignments divided by total items, rounded.
- **Why flag late instead of blocking?** Pedagogical choice: the teacher decides the penalty; the platform records the fact.
- **Why unique constraints?** Integrity at database level, even if application code has a bug: no double enrollment, submission or completion.
- **What is not implemented?** Chat/forum, quizzes, e-mail, password reset, malware scanning, production hardening. Section 14 lists next steps: PostgreSQL, e-mail notifications, accessibility and browser testing, content scanning, then quizzes/forum/API.

# UML design diagrams

## Use-case diagram

![Use-case view: actors and their goals.](docs/figures/use-case.png){width=100%}

The diagram shows the four actors and their main goals. Student goals cover the learning cycle; teacher goals cover course delivery and grading; the administrator oversees accounts and courses. All authenticated roles also receive in-app notifications for course events (F15, Section 8.3). The detailed use-case specifications are in `docs/02-design.md`.

```{=latex}
\clearpage
```

## Class diagram

![Domain class diagram (key attributes and methods).](docs/figures/class.png){width=95%}

The class diagram mirrors the Django models, including multiplicities and ownership relationships. Section 7.1 lists the corresponding table columns and constraints.

```{=latex}
\clearpage
```

## Activity diagram

![Submission and grading workflow with decision points.](docs/figures/activity.png){width=50%}

The activity diagram expands the sequence diagram with the validation branches: a missing or invalid file, a late submission, and an out-of-range grade. Each failure path returns the user to the form with an explanatory message.

```{=latex}
\clearpage
```

## Entity–relationship diagram

![Relational entity–relationship diagram.](docs/figures/erd.png){width=100%}

The ERD shows the nine tables and their cardinalities. Foreign keys implement the relationships listed in Section 7.2; unique constraints implement the integrity rules in Section 7.3.

# Assignment coverage

The table maps the six objectives of the assignment brief to the delivered artefacts.

| # | Assignment objective | Where it is addressed |
|:--|:---------------------|:----------------------------------------|
| 1 | Analyse functional and non-functional needs | Sections 2, 4 and 5; `docs/01-requirements.md` |
| 2 | Identify actors and use cases | Section 3; Appendix D.1; use-case specifications in `docs/02-design.md` |
| 3 | Elaborate the necessary UML diagrams | Appendix D.1–D.4 (use case, class, activity, ERD); sequence diagram in Section 8.1 |
| 4 | Design a relational data model | Section 7 (entities, relationships, integrity); schema in `docs/02-design.md` |
| 5 | Develop a role-adapted web application | Sections 6, 9, 10 and 11; application source in the repository |
| 6 | Test and validate the features | Section 12; 54 automated tests; `docs/03-test-report.md` |
