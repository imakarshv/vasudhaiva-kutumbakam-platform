import os
from dotenv import load_dotenv
from starlette.middleware.sessions import SessionMiddleware
from pwdlib import PasswordHash
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import sqlite3
from app.database import create_activities_table
from fastapi import Form
from fastapi.responses import RedirectResponse

from fastapi import HTTPException

app = FastAPI(title="Vasudhaiva Kutumbakam")
load_dotenv()

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET"),
    same_site="lax",
    https_only=False,  # Local development only
)

password_hash = PasswordHash.recommended()

app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")
# ---------------- Idea Submissions Database ---------------- #

def create_ideas_table():
    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS idea_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT NOT NULL,
            private_discussion INTEGER,
            idea_title TEXT NOT NULL,
            problem TEXT NOT NULL,
            solution TEXT NOT NULL,
            beneficiaries TEXT NOT NULL,
            evidence TEXT,
            implementation TEXT,
            support TEXT,
            participation TEXT NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


create_ideas_table()


def create_contributors_table():
    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS contributor_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            location TEXT NOT NULL,
            interests TEXT NOT NULL,
            skills TEXT NOT NULL,
            experience TEXT,
            availability TEXT NOT NULL,
            contributions TEXT NOT NULL,
            message TEXT,
            additional_info TEXT,
            consent INTEGER NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


create_contributors_table()


def create_seva_volunteers_table():
    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS seva_volunteer_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            location TEXT NOT NULL,
            activities TEXT NOT NULL,
            skills TEXT NOT NULL,
            contributions TEXT NOT NULL,
            availability TEXT NOT NULL,
            mode TEXT NOT NULL,
            accessibility TEXT,
            consent INTEGER NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


create_seva_volunteers_table()

def create_sikshana_table():
    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS sikshana_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            location TEXT NOT NULL,
            role TEXT NOT NULL,
            expertise TEXT,
            qualifications TEXT,
            topics TEXT,
            preferred_format TEXT NOT NULL,
            availability TEXT NOT NULL,
            additional_info TEXT,
            consent INTEGER NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


create_sikshana_table()

# ---------------- Contact Messages Database ---------------- #

def create_contact_messages_table():
    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


create_contact_messages_table()

create_activities_table()

# ---------------- Home ---------------- #

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="public/home.html",
        context={}
    )


# ---------------- About ---------------- #

@app.get("/about", response_class=HTMLResponse)
async def about(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="public/about.html",
        context={}
    )

# ---------------- From Thought to Action ---------------- #

@app.get("/work", response_class=HTMLResponse)
async def work(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="public/our-ideas.html",
        context={}
    )



# ---------------- Submit an Idea ---------------- #

@app.post("/submit-idea")
async def submit_idea(
    name: str = Form(...),
    contact: str = Form(...),
    private_discussion: str | None = Form(None),
    idea_title: str = Form(...),
    problem: str = Form(...),
    solution: str = Form(...),
    beneficiaries: str = Form(...),
    evidence: str = Form(""),
    implementation: str = Form(""),
    support: str = Form(""),
    participation: str = Form(...)
):
    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        INSERT INTO idea_submissions (
            name, contact, private_discussion,
            idea_title, problem, solution,
            beneficiaries, evidence, implementation,
            support, participation
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        contact,
        1 if private_discussion else 0,
        idea_title,
        problem,
        solution,
        beneficiaries,
        evidence,
        implementation,
        support,
        participation
    ))

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/work?submitted=true",
        status_code=303
    )

@app.post("/submit-contributor")
async def submit_contributor(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(""),
    location: str = Form(...),
    interests: list[str] = Form(...),
    skills: list[str] = Form(...),
    experience: str = Form(""),
    availability: str = Form(...),
    contributions: list[str] = Form(...),
    message: str = Form(""),
    additional_info: str = Form(""),
    consent: str = Form(...)
):
    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        INSERT INTO contributor_submissions (
            name, email, phone, location,
            interests, skills, experience,
            availability, contributions,
            message, additional_info, consent
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        email,
        phone,
        location,
        ", ".join(interests),
        ", ".join(skills),
        experience,
        availability,
        ", ".join(contributions),
        message,
        additional_info,
        1 if consent == "yes" else 0
    ))

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/work?contributor_submitted=true",
        status_code=303
    )

@app.post("/submit-seva-volunteer")
async def submit_seva_volunteer(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    location: str = Form(...),
    activities: list[str] = Form(...),
    skills: str = Form(...),
    contributions: list[str] = Form(...),
    availability: str = Form(...),
    mode: str = Form(...),
    accessibility: str = Form(""),
    consent: str = Form(...)
):
    allowed_activities = {
        "Environment and Nature",
        "Water Resources and Climate Action",
        "Education and Mentoring",
        "Elderly Care",
        "Healthcare and Donation",
        "Food and Essential Needs",
        "Livelihoods and Economic Empowerment",
        "Women Empowerment and Inclusion",
        "Civic Responsibility",
        "Community Infrastructure",
        "Disaster Relief",
        "Knowledge and Technology",
        "Yoga, Meditation and Sports",
        "Giving and Community Solidarity"
    }

    allowed_contributions = {
        "Time",
        "Expertise",
        "Physical effort",
        "Resources",
        "Financial support"
    }

    if not activities or not set(activities).issubset(allowed_activities):
        raise HTTPException(
            status_code=400,
            detail="Please select at least one valid SEVA activity."
        )

    if not contributions or not set(contributions).issubset(allowed_contributions):
        raise HTTPException(
            status_code=400,
            detail="Please select at least one valid contribution."
        )

    if consent != "yes":
        raise HTTPException(
            status_code=400,
            detail="Consent is required."
        )

    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        INSERT INTO seva_volunteer_submissions (
            name, email, phone, location, activities,
            skills, contributions, availability, mode,
            accessibility, consent
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        email,
        phone,
        location,
        ", ".join(activities),
        skills,
        ", ".join(contributions),
        availability,
        mode,
        accessibility,
        1
    ))

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/work?seva_submitted=true",
        status_code=303
    )

@app.post("/submit-sikshana")
async def submit_sikshana(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(""),
    location: str = Form(...),
    role: str = Form(...),
    expertise: str = Form(""),
    qualifications: str = Form(""),
    topics: str = Form(""),
    format: str = Form(...),
    availability: str = Form(...),
    additional_info: str = Form(""),
    consent: str = Form(...)
):
    allowed_roles = {
        "Teacher / Mentor",
        "Learner",
        "Both"
    }

    allowed_formats = {
        "Online",
        "In-person",
        "Either"
    }

    allowed_availability = {
        "One-time",
        "Occasional",
        "Regular",
        "Flexible"
    }

    if role not in allowed_roles:
        raise HTTPException(
            status_code=400,
            detail="Please select a valid participation role."
        )

    if format not in allowed_formats:
        raise HTTPException(
            status_code=400,
            detail="Please select a valid preferred format."
        )

    if availability not in allowed_availability:
        raise HTTPException(
            status_code=400,
            detail="Please select a valid availability."
        )

    if consent != "yes":
        raise HTTPException(
            status_code=400,
            detail="Consent is required."
        )

    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        INSERT INTO sikshana_submissions (
            name, email, phone, location, role,
            expertise, qualifications, topics,
            preferred_format, availability,
            additional_info, consent
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        email,
        phone,
        location,
        role,
        expertise,
        qualifications,
        topics,
        format,
        availability,
        additional_info,
        1
    ))

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/work?sikshana_submitted=true",
        status_code=303
    )

# ---------------- Philosophy ---------------- #

@app.get("/philosophy", response_class=HTMLResponse)
async def philosophy(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="public/philosophy.html",
        context={}
    )


# ---------------- Gallery ---------------- #

@app.get("/gallery", response_class=HTMLResponse)
async def gallery(request: Request):

    connection = sqlite3.connect("ideas.db")
    connection.row_factory = sqlite3.Row

    activities = connection.execute("""
        SELECT *
        FROM activities
        ORDER BY activity_date DESC
    """).fetchall()

    connection.close()

    return templates.TemplateResponse(
        request=request,
        name="public/gallery.html",
        context={
            "activities": activities
        }
    )


# ---------------- Insights ---------------- #

@app.get("/insights", response_class=HTMLResponse)
async def insights(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="public/insights.html",
        context={}
    )



# ---------------- Contact ---------------- #

@app.get("/contact", response_class=HTMLResponse)
async def contact(request: Request):

    submitted = request.query_params.get("submitted") == "true"

    return templates.TemplateResponse(
        request=request,
        name="public/contact.html",
        context={
            "submitted": submitted
        }
    )


# ---------------- Submit Contact Message ---------------- #

@app.post("/submit-contact")
async def contact_submit(
    full_name: str = Form(...),
    email: str = Form(...),
    subject: str = Form(...),
    message: str = Form(...)
):

    full_name = full_name.strip()
    email = email.strip()
    subject = subject.strip()
    message = message.strip()

    if not full_name or not email or not subject or not message:
        raise HTTPException(
            status_code=400,
            detail="All contact form fields are required."
        )

    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address."
        )

    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        INSERT INTO contact_messages (
            full_name,
            email,
            subject,
            message
        )
        VALUES (?, ?, ?, ?)
    """, (
        full_name,
        email,
        subject,
        message
    ))

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/contact?submitted=true",
        status_code=303
    )

# =========================
# ADMIN LOGIN
# =========================

@app.get("/admin", response_class=HTMLResponse)
async def admin_login_page(request: Request):
    if request.session.get("admin_logged_in"):
        return RedirectResponse(url="/admin/dashboard", status_code=303)

    return templates.TemplateResponse(
    request=request,
    name="admin/login.html",
    context={"error": None},
)


@app.post("/admin/login")
async def admin_login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    stored_username = os.getenv("ADMIN_USERNAME")
    stored_password_hash = os.getenv("ADMIN_PASSWORD_HASH")

    if (
        username == stored_username
        and stored_password_hash
        and password_hash.verify(password, stored_password_hash)
    ):
        request.session["admin_logged_in"] = True
        return RedirectResponse(url="/admin/dashboard", status_code=303)

    return templates.TemplateResponse(
    request=request,
    name="admin/login.html",
    context={
        "error": "Invalid username or password. Please try again.",
    },
    status_code=401,
)

# =========================
# ADMIN DASHBOARD
# =========================

@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    if not request.session.get("admin_logged_in"):
        return RedirectResponse(url="/admin", status_code=303)

    return templates.TemplateResponse(
    request=request,
    name="admin/dashboard.html",
    context={},
)


# =========================
# ADMIN ACTIVITIES
# =========================

import uuid
from pathlib import Path
from fastapi import UploadFile, File
from fastapi.responses import RedirectResponse

UPLOAD_DIR = Path("app/static/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}

MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB


def require_admin(request: Request):
    return request.session.get("admin_logged_in") is True


# -------------------------
# LIST ACTIVITIES
# -------------------------

@app.get("/admin/activities", response_class=HTMLResponse)
async def admin_activities(request: Request):

    if not require_admin(request):
        return RedirectResponse(url="/admin", status_code=303)

    connection = sqlite3.connect("ideas.db")
    connection.row_factory = sqlite3.Row

    activities = connection.execute("""
        SELECT *
        FROM activities
        ORDER BY activity_date DESC, id DESC
    """).fetchall()

    connection.close()

    return templates.TemplateResponse(
        request=request,
        name="admin/activities.html",
        context={"activities": activities},
    )


# -------------------------
# ADD ACTIVITY PAGE
# -------------------------

@app.get("/admin/activities/new", response_class=HTMLResponse)
async def new_activity_page(request: Request):

    if not require_admin(request):
        return RedirectResponse(url="/admin", status_code=303)

    return templates.TemplateResponse(
        request=request,
        name="admin/activity_form.html",
        context={
            "activity": None,
            "page_title": "Add New Activity",
            "form_action": "/admin/activities/new",
        },
    )


# -------------------------
# CREATE ACTIVITY
# -------------------------

@app.post("/admin/activities/new")
async def create_activity(
    request: Request,
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    activity_date: str = Form(...),
    image: UploadFile | None = File(None),
):

    if not require_admin(request):
        return RedirectResponse(url="/admin", status_code=303)

    image_path = None

    if image and image.filename:

        if image.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=400,
                detail="Only JPG, PNG and WEBP images are allowed.",
            )

        image_content = await image.read()

        if len(image_content) > MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=400,
                detail="Image must be 5 MB or smaller.",
            )

        extension = ALLOWED_IMAGE_TYPES[image.content_type]
        filename = f"{uuid.uuid4().hex}{extension}"

        file_path = UPLOAD_DIR / filename
        file_path.write_bytes(image_content)

        image_path = f"/static/uploads/{filename}"

    connection = sqlite3.connect("ideas.db")

    connection.execute("""
        INSERT INTO activities (
            title,
            description,
            category,
            activity_date,
            image_path
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        title.strip(),
        description.strip(),
        category.strip(),
        activity_date,
        image_path,
    ))

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/admin/activities",
        status_code=303,
    )


# -------------------------
# EDIT ACTIVITY PAGE
# -------------------------

@app.get("/admin/activities/{activity_id}/edit",
         response_class=HTMLResponse)
async def edit_activity_page(
    request: Request,
    activity_id: int,
):

    if not require_admin(request):
        return RedirectResponse(url="/admin", status_code=303)

    connection = sqlite3.connect("ideas.db")
    connection.row_factory = sqlite3.Row

    activity = connection.execute("""
        SELECT *
        FROM activities
        WHERE id = ?
    """, (activity_id,)).fetchone()

    connection.close()

    if not activity:
        raise HTTPException(
            status_code=404,
            detail="Activity not found.",
        )

    return templates.TemplateResponse(
        request=request,
        name="admin/activity_form.html",
        context={
            "activity": activity,
            "page_title": "Edit Activity",
            "form_action": f"/admin/activities/{activity_id}/edit",
        },
    )


# -------------------------
# UPDATE ACTIVITY
# -------------------------

@app.post("/admin/activities/{activity_id}/edit")
async def update_activity(
    request: Request,
    activity_id: int,
    title: str = Form(...),
    description: str = Form(...),
    category: str = Form(...),
    activity_date: str = Form(...),
    image: UploadFile | None = File(None),
):

    if not require_admin(request):
        return RedirectResponse(url="/admin", status_code=303)

    connection = sqlite3.connect("ideas.db")
    connection.row_factory = sqlite3.Row

    existing = connection.execute("""
        SELECT *
        FROM activities
        WHERE id = ?
    """, (activity_id,)).fetchone()

    if not existing:
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Activity not found.",
        )

    image_path = existing["image_path"]

    if image and image.filename:

        if image.content_type not in ALLOWED_IMAGE_TYPES:
            connection.close()
            raise HTTPException(
                status_code=400,
                detail="Only JPG, PNG and WEBP images are allowed.",
            )

        image_content = await image.read()

        if len(image_content) > MAX_IMAGE_SIZE:
            connection.close()
            raise HTTPException(
                status_code=400,
                detail="Image must be 5 MB or smaller.",
            )

        extension = ALLOWED_IMAGE_TYPES[image.content_type]
        filename = f"{uuid.uuid4().hex}{extension}"

        file_path = UPLOAD_DIR / filename
        file_path.write_bytes(image_content)

        image_path = f"/static/uploads/{filename}"

    connection.execute("""
        UPDATE activities
        SET title = ?,
            description = ?,
            category = ?,
            activity_date = ?,
            image_path = ?
        WHERE id = ?
    """, (
        title.strip(),
        description.strip(),
        category.strip(),
        activity_date,
        image_path,
        activity_id,
    ))

    connection.commit()
    connection.close()

    return RedirectResponse(
        url="/admin/activities",
        status_code=303,
    )


# -------------------------
# DELETE ACTIVITY
# -------------------------

@app.post("/admin/activities/{activity_id}/delete")
async def delete_activity(
    request: Request,
    activity_id: int,
):

    if not require_admin(request):
        return RedirectResponse(url="/admin", status_code=303)

    connection = sqlite3.connect("ideas.db")
    connection.row_factory = sqlite3.Row

    activity = connection.execute("""
        SELECT *
        FROM activities
        WHERE id = ?
    """, (activity_id,)).fetchone()

    if not activity:
        connection.close()
        raise HTTPException(
            status_code=404,
            detail="Activity not found.",
        )

    image_path = activity["image_path"]

    connection.execute("""
        DELETE FROM activities
        WHERE id = ?
    """, (activity_id,))

    connection.commit()
    connection.close()

    if image_path and image_path.startswith("/static/uploads/"):
        filename = image_path.split("/")[-1]
        file_path = UPLOAD_DIR / filename

        if file_path.exists():
            file_path.unlink()

    return RedirectResponse(
        url="/admin/activities",
        status_code=303,
    )


# -------------------------
# ADMIN LOGOUT
# -------------------------

@app.get("/admin/logout")
async def admin_logout(request: Request):

    request.session.clear()

    return RedirectResponse(
        url="/admin",
        status_code=303,
    )
