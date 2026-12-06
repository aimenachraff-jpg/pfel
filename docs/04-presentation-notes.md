# 4. Presentation notes (likely questions)
- **Why Django + SQLite?** Built-in auth/ORM/CSRF/migrations; one dependency; relational DB satisfies objective 4; trivially portable. For production I would switch to PostgreSQL by changing `DATABASES` only.
- **How are roles enforced?** `role_required` decorator (server side) + object-level helpers `owned_course` / `accessible_course`; templates only hide buttons. Tests prove 403s.
- **Why can't someone sign up as teacher?** Public form never reads `role`; test `test_registration_creates_student_only`.
- **How are uploads secured?** Extension whitelist, 10 MB limit, random disk names, files outside any public URL and served by permission-checked views.
- **How is progress computed?** `Course.progress_for`: (completed materials + submitted assignments) / total items.
- **Why flag late instead of blocking?** Pedagogical choice: the teacher decides the penalty.
- **Why unique constraints?** Integrity at DB level (no double enrollment/submission) even if the app code has a bug.
- **Limitations:** no private chat/forum, no quizzes, no email notifications, no password reset by email, SQLite only, no malware scan.
- **Possible extensions:** quizzes, discussion forum, email notifications, calendar export, REST API.
