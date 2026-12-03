from datetime import date
import os
import shutil
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from database import Base, LocalSession, engine
from model import Applications, Candidates, Jobs

app = FastAPI()
Base.metadata.create_all(bind=engine)

os.makedirs("uploads", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
templates = Jinja2Templates(directory="templates")


# 1. Home / Browse, Search & Sort Jobs
@app.get("/", response_class=HTMLResponse)
def home(request: Request, search: str = "", sort_by: str = ""):
    db = LocalSession()
    query = db.query(Jobs)

    if search.strip():
        s = search.strip()
        if s.isdigit():
            query = query.filter(Jobs.job_id == int(s))
        else:
            query = query.filter(
                (Jobs.job_title.ilike(f"%{s}%"))
                | (Jobs.location.ilike(f"%{s}%"))
                | (Jobs.company_name.ilike(f"%{s}%"))
                | (Jobs.job_type.ilike(f"%{s}%"))
                | (Jobs.required_skills.ilike(f"%{s}%"))
            )

    if sort_by == "company":
        query = query.order_by(Jobs.company_name.asc())
    elif sort_by == "salary":
        query = query.order_by(Jobs.salary.desc())
    elif sort_by == "title":
        query = query.order_by(Jobs.job_title.asc())
    elif sort_by == "location":
        query = query.order_by(Jobs.location.asc())
    else:
        query = query.order_by(Jobs.job_id.desc())

    jobs = query.all()
    db.close()
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "jobs": jobs,
            "search": search,
            "sort_by": sort_by,
        },
    )


# 2. Post a New Job
@app.get("/add_job", response_class=HTMLResponse)
def add_job_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="post_job.html",
        context={"today": str(date.today())},
    )


@app.post("/add_job")
def add_job(
    job_title: str = Form(...),
    company_name: str = Form(...),
    description: str = Form(...),
    required_skills: str = Form(...),
    location: str = Form(...),
    salary: str = Form(...),
    job_type: str = Form(...),
    posted_date: str = Form(...),
    application_last_date: str = Form(...),
    status: str = Form("1"),
):
    db = LocalSession()
    new_job = Jobs(
        job_title=job_title,
        company_name=company_name,
        description=description,
        required_skills=required_skills,
        location=location,
        salary=salary,
        job_type=job_type,
        posted_date=posted_date,
        application_last_date=application_last_date,
        status=status,
    )
    db.add(new_job)
    db.commit()
    db.close()
    return RedirectResponse(url="/", status_code=303)


# 3. Candidate Registration & Login
@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"message": None},
    )


@app.post("/register", response_class=HTMLResponse)
def register_candidate(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    password: str = Form(...),
    skills: str = Form(...),
    qualification: str = Form(...),
    experience: str = Form(...),
    resume_information: str = Form(...),
):
    db = LocalSession()
    existing = db.query(Candidates).filter(Candidates.email == email).first()
    if existing:
        db.close()
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={
                "message": "Email already registered! Please login instead.",
            },
        )

    new_candidate = Candidates(
        name=name,
        email=email,
        phone=phone,
        password=password,
        skills=skills,
        qualification=qualification,
        experience=experience,
        resume_information=resume_information,
    )
    db.add(new_candidate)
    db.commit()
    db.refresh(new_candidate)
    cid = new_candidate.candidate_id
    db.close()
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={
            "message": (
                f"Registered successfully! Your Candidate ID is {cid}. You can"
                " now apply using your Email & Password."
            ),
        },
    )


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"candidate": None, "applications": [], "error": None},
    )


@app.post("/login", response_class=HTMLResponse)
def login_candidate(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
):
    db = LocalSession()
    candidate = (
        db.query(Candidates)
        .filter(Candidates.email == email, Candidates.password == password)
        .first()
    )
    if not candidate:
        db.close()
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "candidate": None,
                "applications": [],
                "error": "Invalid email or password.",
            },
        )

    apps = (
        db.query(Applications)
        .filter(Applications.candidate_id == candidate.candidate_id)
        .all()
    )
    my_apps = []
    for a in apps:
        job = db.query(Jobs).filter(Jobs.job_id == a.job_id).first()
        my_apps.append({
            "app": a,
            "job_title": job.job_title if job else f"Job #{a.job_id}",
            "company_name": job.company_name if job else "Unknown",
        })
    db.close()
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"candidate": candidate, "applications": my_apps, "error": None},
    )


# 4. Apply for a Job (Authenticated + Real Resume Upload)
@app.get("/apply/{job_id}", response_class=HTMLResponse)
def apply_page(request: Request, job_id: int):
    db = LocalSession()
    job = db.query(Jobs).filter(Jobs.job_id == job_id).first()
    db.close()
    if not job:
        return RedirectResponse(url="/", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="apply.html",
        context={"job": job, "error": None},
    )


@app.post("/apply/{job_id}", response_class=HTMLResponse)
def apply_job(
    request: Request,
    job_id: int,
    email: str = Form(...),
    password: str = Form(...),
    resume_file: UploadFile = File(...),
    cover_letter: str = Form(...),
):
    db = LocalSession()
    job = db.query(Jobs).filter(Jobs.job_id == job_id).first()
    candidate = (
        db.query(Candidates)
        .filter(Candidates.email == email, Candidates.password == password)
        .first()
    )

    if not candidate:
        db.close()
        return templates.TemplateResponse(
            request=request,
            name="apply.html",
            context={
                "job": job,
                "error": (
                    "Invalid Email or Password. Please register first or check"
                    " your credentials."
                ),
            },
        )

    # Save uploaded resume file safely
    safe_filename = f"cand_{candidate.candidate_id}_{resume_file.filename}"
    file_path = os.path.join("uploads", safe_filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume_file.file, buffer)

    today_str = str(date.today())
    new_app = Applications(
        job_id=job_id,
        candidate_id=candidate.candidate_id,
        application_date=today_str,
        application_status="Applied",
        resume=safe_filename,
        cover_letter=cover_letter,
        updated_at=today_str,
    )
    db.add(new_app)
    db.commit()
    db.close()
    return RedirectResponse(url="/applications", status_code=303)


# 5. View All Applications & Update Status
@app.get("/applications", response_class=HTMLResponse)
def view_applications(request: Request):
    db = LocalSession()
    apps = (
        db.query(Applications)
        .order_by(Applications.application_id.desc())
        .all()
    )

    enriched_apps = []
    for a in apps:
        job = db.query(Jobs).filter(Jobs.job_id == a.job_id).first()
        cand = (
            db.query(Candidates)
            .filter(Candidates.candidate_id == a.candidate_id)
            .first()
        )
        enriched_apps.append({
            "app": a,
            "job_title": job.job_title if job else f"Job #{a.job_id}",
            "company_name": job.company_name if job else "Unknown",
            "candidate_name": (
                cand.name if cand else f"Candidate #{a.candidate_id}"
            ),
        })

    db.close()
    return templates.TemplateResponse(
        request=request,
        name="applications.html",
        context={"applications": enriched_apps},
    )


@app.post("/update_status")
def update_application_status(
    application_id: int = Form(...), application_status: str = Form(...)
):
    db = LocalSession()
    application = (
        db.query(Applications)
        .filter(Applications.application_id == application_id)
        .first()
    )
    if application:
        application.application_status = application_status
        application.updated_at = str(date.today())
        db.commit()
    db.close()
    return RedirectResponse(url="/applications", status_code=303)