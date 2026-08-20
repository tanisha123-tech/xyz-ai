from datetime import date

from fastapi import FastAPI, HTTPException, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

from mock_data.school_data import (
    students,
    parents,
    teachers,
    attendance_records
)

from auth.auth import (
    authenticate_user,
    create_access_token,
    get_current_user,
    oauth2_scheme
)

from ai.ai_service import generate_response


# =========================================================
# APP
# =========================================================

app = FastAPI(title="XYZ AI School API")


# =========================================================
# CORS
# =========================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =========================================================
# REQUEST MODELS
# =========================================================

class ChatRequest(BaseModel):
    message: str


# =========================================================
# BASIC
# =========================================================

@app.get("/")
def root():
    return {
        "message": "XYZ AI Backend is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


# =========================================================
# LOGIN
# =========================================================

@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends()
):

    user = authenticate_user(
        form_data.username,
        form_data.password
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    token = create_access_token({
        "sub": user["email"],
        "role": user["role"],
        "user_id": user["user_id"]
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user["role"],
        "user_id": user["user_id"]
    }


# =========================================================
# CURRENT USER
# =========================================================

@app.get("/me")
def get_me(
    token: str = Depends(oauth2_scheme)
):

    return get_current_user(token)


# =========================================================
# STUDENT ATTENDANCE
# =========================================================

@app.get("/students/{student_id}/attendance")
def get_student_attendance_api(
    student_id: str,
    token: str = Depends(oauth2_scheme)
):

    user = get_current_user(token)

    if user["role"] != "student":
        raise HTTPException(
            status_code=403,
            detail="Only students can access this endpoint"
        )

    if user["user_id"] != student_id:
        raise HTTPException(
            status_code=403,
            detail="You can only view your own attendance"
        )

    student = students.get(student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "student": student["name"],
        "attendance": student["attendance"]
    }


# =========================================================
# PARENT ATTENDANCE
# =========================================================

@app.get("/parents/{parent_id}/children")
def get_children_attendance(
    parent_id: str,
    token: str = Depends(oauth2_scheme)
):

    user = get_current_user(token)

    if user["role"] != "parent":
        raise HTTPException(
            status_code=403,
            detail="Only parents can access this endpoint"
        )

    if user["user_id"] != parent_id:
        raise HTTPException(
            status_code=403,
            detail="You can only view your own child's attendance"
        )

    parent = parents.get(parent_id)

    if not parent:
        raise HTTPException(
            status_code=404,
            detail="Parent not found"
        )

    result = []

    for child_id in parent["children"]:

        child = students.get(child_id)

        if child:
            result.append({
                "student_id": child_id,
                "student": child["name"],
                "attendance": child["attendance"]
            })

    return {
        "parent": parent["name"],
        "children": result
    }


# =========================================================
# PRINCIPAL ANALYTICS
# =========================================================

@app.get("/management/attendance")
def get_school_attendance_api(
    token: str = Depends(oauth2_scheme)
):

    user = get_current_user(token)

    if user["role"] != "principal":
        raise HTTPException(
            status_code=403,
            detail="Only the principal can access school analytics"
        )

    if not students:

        return {
            "total_students": 0,
            "overall_attendance": 0
        }

    total = sum(
        student["attendance"]
        for student in students.values()
    )

    average = total / len(students)

    return {
        "total_students": len(students),
        "overall_attendance": round(average, 2)
    }


# =========================================================
# TEACHER — MARK ATTENDANCE
# =========================================================

@app.post("/teachers/attendance")
def mark_attendance(
    student_id: str = Body(...),
    status: str = Body(...),
    token: str = Depends(oauth2_scheme)
):

    user = get_current_user(token)

    if user["role"] != "teacher":
        raise HTTPException(
            status_code=403,
            detail="Only teachers can mark attendance"
        )

    student = students.get(student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    status = status.lower()

    if status not in ["present", "absent"]:
        raise HTTPException(
            status_code=400,
            detail="Status must be present or absent"
        )

    today = str(date.today())

    if student_id not in attendance_records:
        attendance_records[student_id] = []

    existing_record = None

    for record in attendance_records[student_id]:

        if record["date"] == today:
            existing_record = record
            break

    if existing_record:

        existing_record["status"] = status
        existing_record["marked_by"] = user["email"]

    else:

        attendance_records[student_id].append({
            "date": today,
            "status": status,
            "marked_by": user["email"]
        })

    return {
        "message": "Attendance marked successfully",
        "student": student["name"],
        "date": today,
        "status": status,
        "marked_by": user["email"]
    }


# =========================================================
# TODAY'S ATTENDANCE
# =========================================================

@app.get("/students/{student_id}/attendance/today")
def get_today_attendance(
    student_id: str,
    token: str = Depends(oauth2_scheme)
):

    user = get_current_user(token)

    student = students.get(student_id)

    if not student:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    if user["role"] == "student":

        if user["user_id"] != student_id:
            raise HTTPException(
                status_code=403,
                detail="You can only view your own attendance"
            )

    elif user["role"] == "parent":

        parent = parents.get(user["user_id"])

        if not parent or student_id not in parent["children"]:
            raise HTTPException(
                status_code=403,
                detail="You can only view your child's attendance"
            )

    elif user["role"] not in ["teacher", "principal"]:

        raise HTTPException(
            status_code=403,
            detail="You do not have permission"
        )

    today = str(date.today())

    records = attendance_records.get(student_id, [])

    for record in records:

        if record["date"] == today:

            return {
                "student": student["name"],
                "date": today,
                "status": record["status"]
            }

    return {
        "student": student["name"],
        "date": today,
        "status": "not marked"
    }


# =========================================================
# AUTHENTICATED CHAT
# =========================================================

@app.post("/chat")
def chat(
    request: ChatRequest,
    token: str = Depends(oauth2_scheme)
):

    user = get_current_user(token)

    response = generate_response(
        request.message,
        user["role"],
        user["user_id"]
    )

    return {
        "response": response,
        "role": user["role"],
        "user_id": user["user_id"]
    }


# =========================================================
# DEMO VOICE CHAT
# =========================================================
# This endpoint is used by the browser voice interface.
# It is intentionally a simple demo endpoint.

@app.post("/voice-chat")
def voice_chat(
    request: ChatRequest
):

    response = generate_response(
        request.message,
        "student",
        "S001"
    )

    return {
        "response": response
    }