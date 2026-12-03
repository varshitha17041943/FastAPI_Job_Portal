# CareerConnect — Full-Stack Job Portal

A full-stack web application built with **Python, FastAPI, SQLAlchemy ORM, SQLite, Jinja2, HTML, and CSS** that enables recruiters to post jobs and review applications while allowing candidates to register, search roles, upload resumes, and track application statuses.

## Features

- **Browse, Search & Sort Jobs:** Filter open positions by Job ID, Title, Company, Location, Job Type, or Required Skills, and sort listings by company, title, location, or salary.
- **Post New Jobs:** Recruiter form to publish job openings with required skills, salary details, deadlines, and hiring status.
- **Candidate Registration & Login:** Secure candidate account creation and profile dashboard displaying personal qualifications, skills, and submitted application history.
- **Authenticated Job Applications & Resume Upload:** Candidates apply using their registered credentials and upload PDF/DOC/DOCX resumes directly to the server.
- **Recruiter Application Panel:** View all submitted applications, open/download uploaded candidate resumes, and update application statuses (`Applied`, `Shortlisted`, `Selected`, `Rejected`).

## Tech Stack

- **Backend:** Python, FastAPI
- **Database & ORM:** SQLite, SQLAlchemy
- **Frontend:** Jinja2 Templates, HTML5, CSS3

## Project Structure

- `database.py` — SQLite engine and SQLAlchemy session configuration
- `model.py` — Database models (`Jobs`, `Candidates`, `Applications`)
- `main.py` — FastAPI routes, form handlers, and file upload logic
- `requirements.txt` — Project dependencies
- `job_portal.db` — SQLite database
- `uploads/` — Directory storing uploaded candidate resumes
- `static/style.css` — Responsive stylesheet
- `templates/` — Jinja2 HTML templates (`base.html`, `index.html`, `post_job.html`, `register.html`, `login.html`, `apply.html`, `applications.html`)

## Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/varshitha17041943/fastapi_job_portal.git](https://github.com/varshitha17041943/fastapi_job_portal.git)
   cd fastapi_job_portal
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv job_env
   # On Windows:
   job_env\Scripts\activate
   # On macOS/Linux:
   source job_env/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   uvicorn main:app --reload
   ```

5. **Open in browser:**
   Navigate to `http://127.0.0.1:8000`
