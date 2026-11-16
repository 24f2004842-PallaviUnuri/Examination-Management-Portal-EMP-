# Examination Management Portal (EMP)

EMP is a web application for managing courses, examinations, examiner availability, student bookings, evaluations, and reports. The frontend is Vue 3 with Vite; the backend is Flask with SQLAlchemy. Celery and Redis handle background exports, reports, and reminders.

## Repository structure

```text
.
├── backend/
│   ├── app.py                 # Flask application setup and database initialization
│   ├── models.py              # SQLAlchemy schema
│   ├── config.py              # Application configuration (provide locally)
│   ├── routes/                # Auth, admin, examiner, student, and job APIs
│   ├── tasks/                 # Celery jobs: exports, reports, reminders
│   ├── templates/             # Email and report templates
│   ├── utils/                 # Date/time, cache, and helper functions
│   ├── exports/               # Generated CSV exports
│   ├── seed_data.py           # Sample data setup
│   ├── celery_app.py          # Celery application setup
│   ├── celery_config.py       # Celery configuration
│   └── run.sh                 # Starts Redis, Flask, Celery, and Vite (bash)
├── frontend/
│   ├── src/
│   │   ├── views/             # Landing, student, examiner, and admin screens
│   │   ├── router/            # Vue Router configuration
│   │   ├── services/          # API client
│   │   ├── App.vue
│   │   └── main.js
│   ├── public/                # Static assets
│   └── vite.config.js
├── requirement.txt            # Root Python dependency list
├── package.json               # Root Node package metadata
└── README.md
```

Generated files and local environments such as `node_modules/`, `venv-emp/`, and Redis `dump.rdb` are not application source. The backend also contains its own `requirements.txt`.

## Database schema

The schema is declared in `backend/models.py`. SQLAlchemy creates the tables from these models when the backend starts. The database engine and connection URL are selected through `backend/config.py` (not present in the tracked source shown here); the migration helper currently uses SQLite-specific SQL.

| Table | Main columns | Relationships and constraints |
|---|---|---|
| `users` | `id`, `username`, `email`, `password`, `role`, `account_status`, `created_at`, `updated_at` | Unique username and email. One optional examiner profile; owns bookings, evaluations, and notifications. |
| `course` | `id`, `code`, `name`, `description`, `status` | Unique code and name. Has many examinations. |
| `examiner_profile` | `id`, `user_id`, `name`, `contact_details`, `department` | `user_id` is a unique FK to `users.id`. Has slots, evaluations, and exam assignments. |
| `examination` | `id`, `course_id`, `name`, `exam_type`, `duration`, `max_marks`, four slot creation/booking boundary timestamps, `status`, `created_at` | FK to `course.id`; unique name. Has rubrics, slots, and examiner assignments. |
| `examination_examiner` | `id`, `examination_id`, `examiner_id`, `assigned_at`, `status` | FKs to `examination.id` and `examiner_profile.id`; unique examination/examiner pair. |
| `examination_rubric` | `id`, `examination_id`, `criterion_name`, `max_marks`, `weightage`, `description` | FK to `examination.id`. Used by evaluation criterion scores. |
| `examination_slot` | `id`, `examination_id`, `examiner_id`, `date`, `start_time`, `end_time`, `max_capacity`, `booked_count`, `meeting_link`, `status`, `created_at` | FKs to examination and examiner. Unique exam/examiner/date/time range. Has bookings. |
| `booking` | `id`, `student_id`, `slot_id`, `booking_date`, `status` | FKs to `users.id` and `examination_slot.id`. A partial unique index permits only one `booked` row for a student/slot while retaining cancelled history. Has at most one evaluation. |
| `evaluation` | `id`, `booking_id`, `student_id`, `examiner_id`, `total_marks`, `remarks`, `evaluation_date`, `status`, `published` | Unique FK to booking; FKs to student and examiner. Has criterion scores. |
| `evaluation_criterion_score` | `id`, `evaluation_id`, `rubric_id`, `marks` | FKs to evaluation and rubric; unique evaluation/rubric pair. |
| `async_job` | `task_id`, `user_id`, `filename`, `created_at` | Task ID is the primary key; FK to user. Celery's live task state is also exposed by the jobs API. |
| `notification` | `id`, `user_id`, `message`, `is_read`, `created_at` | FK to user. |

### Schema relationships

```text
Course 1 ── * Examination 1 ── * ExaminationSlot 1 ── * Booking * ── 1 User
                         ├── * ExaminationRubric ── * EvaluationCriterionScore
                         └── * ExaminationExaminer * ── 1 ExaminerProfile ── 1 User
Booking 1 ── 0..1 Evaluation ── * EvaluationCriterionScore
User 1 ── * Notification
User 1 ── * AsyncJob
```

`role` and all status fields are strings (`VARCHAR`), not SQL enum types. The model defaults are documented below; routes and seed data also assign other values. Statuses are not centrally constrained by the schema, so applications should use the values for the corresponding entity.

## Status values

| Entity / field | Values used in the project | Meaning / notes |
|---|---|---|
| User account (`users.account_status`) | `active`, `suspended`, `deactivated` | Account access state. New users default to `active`. Examiner approval is not a separate database field in the current model. |
| Course (`course.status`) | `active`, `inactive` | Active courses are available for student examination discovery; default is `active`. |
| Examination (`examination.status`) | `draft`, `slot_creation`, `closed`, `booking_open`, `completed` | Time-window milestone, recalculated by `refresh_examination_status()`. The seed data also creates historical examinations as `closed`. |
| Examiner assignment (`examination_examiner.status`) | `active`, `inactive` | Whether an examiner is assigned to an examination; default is `active`. |
| Slot (`examination_slot.status`) | `available`, `full`, `closed`, `cancelled`, `completed` | Capacity/availability and lifecycle of an examiner's slot; model default is `available`. |
| Booking (`booking.status`) | `booked`, `cancelled`, `completed` | Student's reservation lifecycle; model default is `booked`. Only `booked` rows participate in the unique active student/slot constraint. |
| Evaluation (`evaluation.status`) | `pending`, `completed` | Evaluation workflow state; default is `pending`. Completion is set when an examiner submits evaluation. Visibility to students is additionally controlled by `published` (boolean). |
| Notification (`notification.is_read`) | `true`, `false` | Read flag rather than a string status; default is `false`. |
| Celery job / jobs API | Celery states such as `PENDING`, `SUCCESS`, `FAILURE`, `RETRY`; API text may include `success` or `failed` | Background task lifecycle, separate from the SQL `async_job` table and its model fields. |


Main pages
- Project Landing Page
![Project Landing Page](image.png)
- User Login
![User Login](image-1.png)
- Student Registration
![Student Registration](image-2.png)


Student Portal
- Student Dashboard
![alt text](image-13.png)
- Available Examinations
![alt text](image-14.png)
- Examination Slot Booking
![alt text](image-15.png)
- My Bookings
![alt text](image-16.png)
- Examination History and Results
![alt text](image-17.png)
- Student Profile
![alt text](image-18.png)


Examiner Portal
- Examiner Dashboard
![alt text](image-19.png)
- Manage Examination Slots
![alt text](image-20.png)
- View Booked Students
- Evaluate Student Performance
![alt text](image-21.png)


Admin Portal
- Admin Dashboard
![alt text](image-3.png)
- Manage Courses
![alt text](image-4.png)
- Manage Examinations
![alt text](image-5.png)
- Manage Examination Rubrics
![alt text](image-6.png)
- Manage Examiners
![alt text](image-7.png)
- Manage Students
![alt text](image-8.png)
- Manage Examination Slots
![alt text](image-9.png)
- Manage Bookings
![alt text](image-10.png)
- Examination History
![alt text](image-11.png)
- Reports and Data Export
![alt text](image-12.png)
## Local development

Install backend dependencies from the repository root:

```sh
python -m venv venv-emp
# Activate the environment for your shell, then:
pip install -r backend/requirements.txt
```

Install frontend dependencies and start Vite:

```sh
cd frontend
npm install
npm run dev
```

Start the backend from `backend/` after configuring `config.py` and required environment values. The application requires `JWT_SECRET_KEY`, `ADMIN_EMAIL`, and `ADMIN_PASSWORD` to initialize the initial admin user. Redis must be available for Celery-backed jobs. `backend/run.sh` starts Redis, Flask, Celery worker/beat, and the frontend in a bash environment.

The backend creates model tables and performs its legacy examination-time migration when run as `python app.py`. Sample data can be added using `backend/seed_data.py`.


