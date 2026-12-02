# ProjectXplore — Django Student-to-Faculty Project Assignment Portal

This is a fresh Django project built in the style of the uploaded College-ERP reference repository. It keeps the reference's common login, role-specific dashboards and Django Admin-managed accounts, while replacing attendance, marks and timetable modules with the ProjectXplore student project-submission and faculty-selection workflow.

## Roles

### Administrator
Use Django Admin at `/admin/` to create and manage accounts:
- Create a user and set role to Student or Faculty.
- Set full name, institutional email, department and student USN.
- Manage project records, technologies, team members and uploaded files.
- View project status and selected faculty.

### Student
- Sign in using administrator-created credentials.
- Submit project title, description, objectives, domain, department, semester and academic year.
- Add technologies as comma-separated values.
- Add team members as `Full Name, USN`, one per line.
- Upload supporting files (PDF, DOC, DOCX, PNG, JPG/JPEG, WEBP), max 25 MB each.
- View own submissions and assignment status.

### Faculty
- Sign in using administrator-created credentials.
- Browse and search all submissions.
- Filter by domain, department, technology and availability.
- Open project details and download files.
- Select an available project using **Take this project**.
- View previously selected projects.

## Run locally (Windows PowerShell)

1. Extract this ZIP.
2. Open the extracted `ProjectXplore_Django` folder in VS Code.
3. Create and activate a virtual environment:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use this for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

4. Install packages:

```powershell
pip install -r requirements.txt
```

5. Create database tables:

```powershell
python manage.py makemigrations projects
python manage.py migrate
```

6. Create the administrator:

```powershell
python manage.py createsuperuser
```

7. Start the server:

```powershell
python manage.py runserver
```

Open the application:
- Portal: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## Create student and faculty accounts

Log in to `/admin/`, open **Users**, and add an account.

Set:
- Username
- Password
- Full name
- Email
- Role (`Student` or `Faculty`)
- Department
- USN (students only)

Use strong individual passwords. Do not use the shared demo password from the old College-ERP README.

## Database

The default development database is SQLite so the project starts without configuring a database server. Django models create relational tables for:
- User (student/faculty role)
- Project
- TeamMember
- Technology
- ProjectFile

PostgreSQL can be configured for a hosted/production deployment by changing `DATABASES` and installing a PostgreSQL driver.

## Assignment rule

The faculty selection view runs inside a database transaction and locks the project row using `select_for_update()`. It only changes a project from `AVAILABLE` to `ASSIGNED` when it has no selected faculty member. A second selection attempt is rejected with a message.

## File access and security

- Uploaded files are not exposed as public static files; download is served through an authenticated view.
- The submitter, faculty and administrator can download files in this starter.
- Students cannot select projects; only faculty-role accounts can use the selection endpoint.
- Django CSRF protection is enabled for forms.
- The 25 MB file limit and extension allowlist are checked in the form. Production deployments must also enforce upload limits at the reverse proxy/web server and add MIME/content scanning.
- The included `SECRET_KEY` is for local development only. Replace it and set `DEBUG=False`, configure `ALLOWED_HOSTS`, HTTPS, secure cookies and persistent private media storage before deployment.

## Tests

Run:

```powershell
python manage.py test
```

The tests cover faculty selection, duplicate selection rejection and student permission denial.
