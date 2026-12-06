# 3. Test report

## Executed (real run, 6 Dec 2026, Python 3.10.11, Django 5.2.20)
**Command:** `python manage.py test` → **54 tests, 0 failures, 0 errors** (OK, ~35 s; slow because passwords are really hashed).

| Area | Tests (examples) | Result |
|---|---|---|
| Authentication | login/logout, wrong password, hashed password, registration forces student role, password mismatch, anonymous redirect | Pass |
| Role-based access | student→admin/teacher pages 403, teacher→admin 403, teacher↔teacher isolation, unenrolled/draft course 403, GET on state-changing views 405, CSRF enforced, per-role dashboards | Pass |
| Courses & enrollment | create as owner, duplicate code rejected, publish toggle, catalogue hides drafts, enroll once, closed/draft enrollment refused, teacher sees students | Pass |
| Materials & progress | upload + download permissions, file-or-link rule, `.exe` rejected, >10 MB rejected, progress 0→50→100→50, delete only by owner | Pass |
| Assignments & grades | create + notification, past deadline rejected, submit, resubmit (no duplicate), late flag, unenrolled refused, file required, grade 15.5 visible with feedback, out-of-range/negative/non-numeric/empty grade rejected, only owner teacher grades, locked after grading, submission file privacy | Pass |
| Announcements/notifications | only enrolled notified, student cannot post, mark-as-read | Pass |
| Database | unique enrollment/submission/course code/completion, cascade on course delete, PROTECT on teacher, superuser→admin role | Pass |

**Executed smoke test (manual, via HTTP against `runserver`):** migrate + `seed_demo` OK; home 200; login (student1) 302; dashboard, catalogue, course page, grades 200; `/manage/users/` as student → 403.

## Not executed / still to do
- Visual check of the UI in real browsers and on a phone (layout was written responsive but not inspected visually).
- Accessibility audit, load/performance tests, cross-browser tests.
- Production-mode hardening (`DEBUG=0`, HTTPS, `check --deploy`) — not tested.
- File content scanning (only extension and size are validated; content is not scanned for malware).
