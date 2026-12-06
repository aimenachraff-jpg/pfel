# 1. Requirements analysis

**Subject:** design and development of an e-learning platform that eases course management, teacher–student interaction and learning follow-up (Module PFEL, M2 IAA, Oct 2026).

## Scope and assumptions
- Single institution, one web application, run locally (SQLite) for the demonstration.
- Three roles, one role per account. Teacher/administrator accounts are created by an administrator; public sign-up only creates **students** (prevents privilege escalation).
- Grades use a per-assignment maximum (default 20, the Algerian scale).
- Students may submit late; the submission is **flagged late** instead of being blocked (teacher decides). A graded submission is locked.
- Progress = (materials marked done + assignments submitted) / (materials + assignments).
- Communication = course announcements, written feedback with grades, and in-app notifications. A private chat/forum is **out of scope** (see limitations) — added value is low compared with its cost.
- Added beyond the subject (and why): notifications and progress indicators (the subject says "suivi des apprentissages"); public student sign-up (convenience for demos).

## Actors
| Actor | Description |
|---|---|
| Administrator | Manages users, roles, activation, and oversees all courses. |
| Teacher | Owns courses; publishes materials, creates assignments, grades, announces. |
| Student | Enrolls, follows courses, submits work, sees grades/progress. |
| Visitor | Not logged in; sees landing page, can log in or sign up as student. |

## Functional requirements
| ID | Requirement | Actor |
|---|---|---|
| F1 | Register (student), log in, log out | Visitor/All |
| F2 | Create/edit/disable users and assign roles | Admin |
| F3 | List all courses | Admin |
| F4 | Create, edit, publish/unpublish a course | Teacher (Admin) |
| F5 | Add/delete learning material (file or link) | Teacher |
| F6 | Create/delete assignment with deadline and max grade | Teacher |
| F7 | Post course announcements | Teacher |
| F8 | View enrolled students and their progress | Teacher |
| F9 | Browse/search catalogue of published courses | Student |
| F10 | Enroll / leave a course (if enrollment is open) | Student |
| F11 | Access course materials, mark them as done | Student |
| F12 | Submit / re-submit an assignment file before it is graded | Student |
| F13 | Review submissions, grade (0..max) and give feedback | Teacher |
| F14 | See grades, feedback, deadlines and progress | Student |
| F15 | Receive notifications (new material/assignment/announcement/grade/submission/enrollment) | All |
| F16 | Role-specific dashboards | All |

## Non-functional requirements
| ID | Requirement | How it is met |
|---|---|---|
| N1 Security | Hashed passwords, server-side authorization, CSRF, XSS escaping | Django auth (PBKDF2), decorators + object checks, CSRF middleware, template auto-escaping |
| N2 Privacy | Uploaded files not publicly reachable | Files served only by permission-checked views; random file names |
| N3 Validation | Reject bad input and files | Django forms/validators; extension + 10 MB limit |
| N4 Usability | Clear, responsive UI | Single CSS design system, mobile breakpoint |
| N5 Maintainability | Simple stack, tests | Django monolith, 54 automated tests |
| N6 Portability | Runs locally with few commands | SQLite, one dependency |
| N7 Integrity | Consistent data | FK, unique and cascade/protect constraints |
