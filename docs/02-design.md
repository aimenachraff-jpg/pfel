# 2. Design

## Technology stack (and why)
Python 3 + **Django** (auth, ORM, forms, CSRF, migrations built in), **SQLite** (zero setup, relational), server-rendered HTML templates + one CSS file. No JS framework: fewer moving parts, easier to defend orally.

## Architecture
```mermaid
flowchart LR
  B[Browser] -->|HTTP| U[urls.py]
  U --> V[views.py + permissions.py]
  V --> F[forms.py / validators.py]
  V --> M[models.py ORM]
  M --> DB[(SQLite)]
  V --> T[templates/*.html]
  V --> FS[(media/ files)]
```
Pattern: Django MTV. Permissions are enforced in `permissions.py` (role decorator + object-level checks) before any data access.

## Use-case diagram
```mermaid
flowchart LR
  A((Administrator)) --- U1[Manage users & roles]
  A --- U2[Oversee courses]
  T((Teacher)) --- U3[Manage courses]
  T --- U4[Publish materials]
  T --- U5[Create assignments]
  T --- U6[Grade & give feedback]
  T --- U7[Post announcements]
  T --- U8[View students & progress]
  S((Student)) --- U9[Browse & enroll]
  S --- U10[Access materials]
  S --- U11[Submit assignment]
  S --- U12[View grades & progress]
  V((Visitor)) --- U13[Sign up / Log in]
  A --- U14[Notifications]
  T --- U14
  S --- U14
```

### Main use-case specifications
**UC-Submit — Submit an assignment** · Actor: Student · Pre: logged in, enrolled in a published course, assignment not graded.
Main flow: 1) open course 2) click *Submit* 3) choose file (+ comment) 4) system validates type/size 5) system stores file, flags late if past deadline 6) teacher notified.
Alternatives: invalid file → error shown, nothing saved; already graded → refused.

**UC-Grade — Grade a submission** · Actor: Teacher (course owner) · Pre: a submission exists.
Main flow: 1) open assignment submissions 2) download work 3) enter grade 0..max and feedback 4) system saves and timestamps 5) student notified.
Alternative: grade out of range or empty → error.

**UC-Enroll — Enroll in a course** · Actor: Student · Pre: course published and enrollment open. Flow: browse catalogue → *Enroll* → enrollment created (unique) → teacher notified.

**UC-Users — Manage users** · Actor: Admin · Create user with role, edit role/status. Alt: admin cannot demote or disable own account.

## Class diagram
```mermaid
classDiagram
  class User{+username +role +is_active +display_name}
  class Course{+code +title +description +is_published +open_enrollment +progress_for(student)}
  class Enrollment{+enrolled_at}
  class Material{+title +file +external_url}
  class MaterialCompletion{+completed_at}
  class Assignment{+title +due_date +max_grade +is_past_due}
  class Submission{+file +comment +is_late +grade +feedback +graded_at}
  class Announcement{+title +body}
  class Notification{+message +link +is_read}
  User "1" --> "*" Course : teaches
  User "1" --> "*" Enrollment
  Course "1" --> "*" Enrollment
  Course "1" --> "*" Material
  Course "1" --> "*" Assignment
  Course "1" --> "*" Announcement
  User "1" --> "*" MaterialCompletion
  Material "1" --> "*" MaterialCompletion
  Assignment "1" --> "*" Submission
  User "1" --> "*" Submission
  User "1" --> "*" Notification
  User "1" --> "*" Announcement : authors
```

## Sequence diagram — submit then grade
```mermaid
sequenceDiagram
  actor S as Student
  actor T as Teacher
  participant V as Views
  participant P as Permissions
  participant DB as Database
  S->>V: POST /assignments/{id}/submit (file)
  V->>P: role=student? enrolled & published?
  P-->>V: OK
  V->>V: validate file (type, size)
  V->>DB: save Submission (is_late = now > due)
  V->>DB: create Notification for teacher
  V-->>S: redirect + success message
  T->>V: POST /teach/submissions/{id}/grade
  V->>P: teacher owns course?
  P-->>V: OK
  V->>V: validate 0 <= grade <= max
  V->>DB: save grade, feedback, graded_at
  V->>DB: create Notification for student
  V-->>T: redirect to submissions list
```

## Activity diagram — assignment lifecycle
```mermaid
flowchart TD
  A([Teacher creates assignment]) --> B[Students notified]
  B --> C{Student submits?}
  C -- no --> C2[Shown as 'not submitted'] --> C
  C -- yes --> D{File valid?}
  D -- no --> E[Show error] --> C
  D -- yes --> F{Past deadline?}
  F -- yes --> G[Save, flag LATE]
  F -- no --> H[Save]
  G --> I[Teacher notified]
  H --> I
  I --> J[Teacher reviews and grades]
  J --> K{Grade valid?}
  K -- no --> L[Show error] --> J
  K -- yes --> M[Grade + feedback saved; submission locked]
  M --> N([Student notified, sees grade])
```

## Relational schema
Tables created by Django migrations (`elearning/migrations/0001_initial.py`). PK = `id` (auto) everywhere.

| Table | Columns (key ones) | Constraints |
|---|---|---|
| user | username (unique), password (hash), first_name, last_name, email, role, is_active | role ∈ admin/teacher/student |
| course | code (unique), title, description, teacher_id→user (PROTECT), is_published, open_enrollment, created_at | |
| enrollment | student_id→user, course_id→course (CASCADE), enrolled_at | UNIQUE(student, course) |
| material | course_id→course (CASCADE), title, description, file, external_url | file or link (form rule) |
| materialcompletion | student_id→user, material_id→material (CASCADE) | UNIQUE(student, material) |
| assignment | course_id→course (CASCADE), title, description, due_date, max_grade | max_grade ≥ 1 |
| submission | assignment_id→assignment (CASCADE), student_id→user (CASCADE), file, original_name, comment, submitted_at, is_late, grade (nullable), feedback, graded_at | UNIQUE(assignment, student); grade ≥ 0 and ≤ max (form) |
| announcement | course_id→course (CASCADE), author_id→user, title, body, created_at | |
| notification | user_id→user (CASCADE), message, link, is_read, created_at | |

(Django also creates its own auth/session/admin tables.)

## Entity-relationship diagram
```mermaid
erDiagram
  USER ||--o{ COURSE : teaches
  USER ||--o{ ENROLLMENT : has
  COURSE ||--o{ ENROLLMENT : has
  COURSE ||--o{ MATERIAL : contains
  COURSE ||--o{ ASSIGNMENT : contains
  COURSE ||--o{ ANNOUNCEMENT : has
  USER ||--o{ ANNOUNCEMENT : writes
  MATERIAL ||--o{ MATERIALCOMPLETION : tracked_by
  USER ||--o{ MATERIALCOMPLETION : does
  ASSIGNMENT ||--o{ SUBMISSION : receives
  USER ||--o{ SUBMISSION : makes
  USER ||--o{ NOTIFICATION : receives
  USER { int id PK
    string username UK
    string role }
  COURSE { int id PK
    string code UK
    int teacher_id FK }
  ENROLLMENT { int id PK
    int student_id FK
    int course_id FK }
  MATERIAL { int id PK
    int course_id FK }
  MATERIALCOMPLETION { int id PK
    int student_id FK
    int material_id FK }
  ASSIGNMENT { int id PK
    int course_id FK
    datetime due_date }
  SUBMISSION { int id PK
    int assignment_id FK
    int student_id FK
    decimal grade }
  ANNOUNCEMENT { int id PK
    int course_id FK
    int author_id FK }
  NOTIFICATION { int id PK
    int user_id FK }
```

## Project structure
```
pfel/
├── manage.py  requirements.txt  .env.example  README.md
├── config/            settings.py urls.py wsgi.py
├── elearning/         models.py views.py forms.py permissions.py validators.py
│   │                  urls.py admin.py context.py tests.py
│   ├── migrations/    0001_initial.py
│   └── management/commands/seed_demo.py
├── templates/         base.html, registration/, elearning/
├── static/css/style.css
└── docs/              01-requirements.md 02-design.md 03-test-report.md 04-presentation-notes.md
```
