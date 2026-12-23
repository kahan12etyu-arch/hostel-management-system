# Hostel Management System

A beginner-friendly Python web application built with Flask, SQLite, HTML, CSS and Bootstrap.

## Run on your computer
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Open the VS Code terminal.
4. Create and activate a virtual environment:
   - Windows: `py -m venv venv`
   - Windows PowerShell: `venv\Scripts\Activate.ps1`
5. Install packages: `pip install -r requirements.txt`
6. Run: `python app.py`
7. Open `http://127.0.0.1:5000` in your browser.

Demo login:
- Username: `admin`
- Password: `admin123`

The database file `hostel.db` is created automatically when the app starts.

## Main features
- Admin login and dashboard
- Add and view student records
- Add rooms and allocate students to available rooms
- Create fee records and mark them paid
- Submit and resolve complaints
- Record daily attendance

## Before public deployment
This is a classroom starter project, not a production-ready system. Change the secret key and demo login, use hashed passwords, add CSRF protection, validate all data, configure persistent database storage, and test backups. Do not put real student personal information into a public demo.

## Suggested GitHub and deployment process
1. Create a GitHub account at https://github.com.
2. Create a new public repository named `hostel-management-system`.
3. Upload this project's files (do not upload your `venv` folder or real database).
4. For deployment, create an account at https://render.com and connect the GitHub repository.
5. Choose a Python web service. Build command: `pip install -r requirements.txt`. Start command: `gunicorn app:app`.
6. Add persistent disk/database storage before relying on SQLite online. A hosted SQLite file on temporary storage can be lost after redeploys. For a more reliable hosted version, use PostgreSQL.
7. Copy the public Render URL and submit it to your teacher.

## Project documentation

### 1. Introduction
The Hostel Management System is a web-based application designed to help hostel administration manage student information, room allocation, fee records, complaints and attendance in one place. Manual registers can cause duplicate records, delays and difficulty finding information. This system stores records in a structured database and provides an admin dashboard for common tasks.

**Objectives**
- Maintain accurate student records.
- Track room capacity and allocation.
- Record monthly hostel fees and payment status.
- Receive and monitor student complaints.
- Maintain daily attendance records.
- Reduce paperwork and make information easier to retrieve.

**Scope**
The current version is an administrator-operated prototype. It includes student, room, fee, complaint and attendance modules. Student self-service accounts, online payments, SMS alerts and parent portals are outside the current scope.

### 2. Waterfall Model
The project follows the Waterfall Software Development Life Cycle. Each phase is completed and reviewed before moving to the next phase.

1. **Requirement analysis:** Identify the users, problems and required features.
2. **System design:** Prepare the use cases, database tables and interface layout.
3. **Implementation:** Develop the application using Python Flask, HTML, CSS and SQLite.
4. **Testing:** Test login, student creation, room allocation, fee updates, complaints and attendance.
5. **Deployment:** Run locally for demonstration, then publish through a hosting service.
6. **Maintenance:** Fix errors, improve security and add features when required.

### 3. Database Logical Design
The database contains five main entities.

**STUDENT** (`student_id` PK, name, roll_no UNIQUE, department, phone, guardian_phone, room_id FK)

**ROOM** (`room_id` PK, room_no UNIQUE, capacity, occupied, status)

**FEE** (`fee_id` PK, student_id FK, amount, month, status, paid_on)

**COMPLAINT** (`complaint_id` PK, student_id FK, subject, details, status, submitted_on)

**ATTENDANCE** (`attendance_id` PK, student_id FK, date, status). A unique constraint on (`student_id`, `date`) prevents duplicate attendance for the same student on the same date.

**Relationships**
- One room can be assigned to many students, subject to its capacity. Each student can have zero or one room.
- One student can have many fee records.
- One student can submit many complaints.
- One student can have many attendance records.

Primary keys uniquely identify records. Foreign keys connect related tables and maintain referential integrity.

### 4. Use Case Description
**Primary actor: Hostel Administrator**
- Log in and log out.
- View dashboard statistics.
- Add and view student records.
- Delete a student record.
- Add rooms and view room occupancy.
- Allocate a student to an available room when adding the student.
- Create fee records and mark fees as paid.
- View complaints and mark complaints as resolved.
- Record and view attendance.

**Use case flow: Allocate a room**
1. Administrator logs in.
2. Administrator opens Student Records.
3. Administrator enters student information.
4. Administrator selects a room with available capacity.
5. System saves the student and updates room occupancy.
6. System displays a success message.

### 5. Requirement Analysis

**Functional requirements**
- FR1: The system shall allow the administrator to log in and log out.
- FR2: The system shall add and display student records.
- FR3: The system shall maintain room numbers, capacity and occupancy.
- FR4: The system shall allocate students only to rooms shown as available.
- FR5: The system shall create fee records and update payment status.
- FR6: The system shall record complaints and update their status.
- FR7: The system shall record attendance by student and date.
- FR8: The dashboard shall display student, room, unpaid-fee and pending-complaint counts.

**Non-functional requirements**
- NFR1: The interface should be simple and easy to understand.
- NFR2: The system should respond to normal actions within a few seconds on a standard computer.
- NFR3: Database relationships should preserve record consistency.
- NFR4: The system should validate required fields and unique roll numbers.
- NFR5: Access to management pages should require administrator login.
- NFR6: The application should be maintainable and run on common operating systems with Python installed.

## Suggested testing checklist
- Login with correct and incorrect credentials.
- Add two students with different roll numbers.
- Try adding a duplicate roll number.
- Allocate students and check room occupancy.
- Create a fee and mark it paid.
- Submit a complaint and resolve it.
- Record attendance twice for the same student and date, confirming it updates instead of duplicating.
- Log out and confirm management pages redirect to login.

## Important submission note
Add your own name, registration number, course, teacher name and screenshots to the report. Run the application and test every feature before submitting. Your teacher should receive both the GitHub source-code link and the deployed website link if the assignment asks for both.
