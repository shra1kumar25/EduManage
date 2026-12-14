
from datetime import datetime, timedelta, timezone
import secrets
import hashlib

from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from pwdlib import PasswordHash

from fastapi import (
    FastAPI,
    HTTPException,
    Response,
    Request,
    Depends
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field

from database import (
    students_collection,
    users_collection,
    sessions_collection
)

from task_routes import router as task_router


# Password hashing
password_hash = PasswordHash.recommended()


# FastAPI application
app = FastAPI(
    title="EduManage API",
    description="Student Management System",
    version="1.0.0"
)

app.include_router(task_router)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Student model
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=5, le=100)
    course: str = Field(..., min_length=2, max_length=100)
    is_active: bool = True


# Signup model
class UserSignup(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


# Login model
class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


# Authentication dependency
def require_authenticated_user(request: Request):

    session_token = request.cookies.get("edumanage_session")

    if not session_token:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    token_hash = hashlib.sha256(
        session_token.encode()
    ).hexdigest()

    session = sessions_collection.find_one({
        "token_hash": token_hash
    })

    if session is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid session"
        )

    # MongoDB returns naive UTC datetimes
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    if session["expires_at"] <= now:
        sessions_collection.delete_one({
            "_id": session["_id"]
        })

        raise HTTPException(
            status_code=401,
            detail="Session expired"
        )

    user = users_collection.find_one({
        "_id": ObjectId(session["user_id"]),
        "is_active": True
    })

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="User not found or inactive"
        )

    return user


# Verify current login session
@app.get("/auth/me")
def get_current_user(
    current_user: dict = Depends(require_authenticated_user)
):

    return {
        "authenticated": True,
        "user": {
            "id": str(current_user["_id"]),
            "name": current_user["name"],
            "email": current_user["email"]
        }
    }


# Logout API
@app.post("/auth/logout")
def logout(request: Request, response: Response):

    session_token = request.cookies.get("edumanage_session")

    if session_token:
        token_hash = hashlib.sha256(
            session_token.encode()
        ).hexdigest()

        sessions_collection.delete_one({
            "token_hash": token_hash
        })

    response.delete_cookie(
        key="edumanage_session",
        httponly=True,
        secure=False,
        samesite="lax",
        path="/"
    )

    return {
        "message": "Logout successful"
    }


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to EduManage API!",
        "status": "Running",
        "version": "1.0.0"
    }


# Health check
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "EduManage"
    }


# Get all students - Authentication required
@app.get("/students")
def get_students(
    current_user: dict = Depends(require_authenticated_user)
):

    students = list(students_collection.find())

    for student in students:
        student["_id"] = str(student["_id"])

    return students


# Get student by ID - Authentication required
@app.get("/students/{student_id}")
def get_student(
    student_id: str,
    current_user: dict = Depends(require_authenticated_user)
):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student = students_collection.find_one({
        "_id": ObjectId(student_id)
    })

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student["_id"] = str(student["_id"])

    return student


# Create student - Authentication required
@app.post("/students", status_code=201)
def create_student(
    student: StudentCreate,
    current_user: dict = Depends(require_authenticated_user)
):

    student_data = student.model_dump()

    result = students_collection.insert_one(student_data)

    return {
        "message": "Student created successfully",
        "student_id": str(result.inserted_id)
    }


# Update student - Authentication required
@app.put("/students/{student_id}")
def update_student(
    student_id: str,
    student: StudentCreate,
    current_user: dict = Depends(require_authenticated_user)
):

    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    result = students_collection.update_one(
        {"_id": ObjectId(student_id)},
        {"$set": student.model_dump()}
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student updated successfully",
        "student_id": student_id
    }

# Delete student - Authentication required
@app.delete("/students/{student_id}")
def delete_student(
    student_id: str,
    current_user: dict = Depends(require_authenticated_user)
):
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    result = students_collection.delete_one(
        {"_id": ObjectId(student_id)}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    return {
        "message": "Student deleted successfully",
        "student_id": student_id
    }

# Signup API
@app.post("/auth/signup", status_code=201)
def signup(user: UserSignup):

    hashed_password = password_hash.hash(user.password)

    user_data = {
        "name": user.name,
        "email": str(user.email).lower(),
        "hashed_password": hashed_password,
        "is_active": True,
        "created_at": datetime.now(timezone.utc)
    }

    try:
        result = users_collection.insert_one(user_data)

    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return {
        "message": "User registered successfully",
        "user_id": str(result.inserted_id),
        "name": user.name,
        "email": str(user.email).lower()
    }


# Login API
@app.post("/auth/login")
def login(user: UserLogin, response: Response):

    existing_user = users_collection.find_one({
        "email": str(user.email).lower()
    })

    if (
        existing_user is None
        or not password_hash.verify(
            user.password,
            existing_user["hashed_password"]
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not existing_user.get("is_active", False):
        raise HTTPException(
            status_code=403,
            detail="User account is inactive"
        )

    # Generate secure random session token
    session_token = secrets.token_urlsafe(32)

    # Hash token before storing in MongoDB
    token_hash = hashlib.sha256(
        session_token.encode()
    ).hexdigest()

    # Session expiry: 1 hour
    expires_at = datetime.now(timezone.utc) + timedelta(hours=1)

    sessions_collection.insert_one({
        "token_hash": token_hash,
        "user_id": str(existing_user["_id"]),
        "created_at": datetime.now(timezone.utc),
        "expires_at": expires_at
    })

    # Set HTTP-only session cookie
    response.set_cookie(
        key="edumanage_session",
        value=session_token,
        httponly=True,
        secure=False,  # Local HTTP development only
        samesite="lax",
        max_age=3600,
        path="/"
    )

    return {
        "message": "Login successful",
        "user": {
            "id": str(existing_user["_id"]),
            "name": existing_user["name"],
            "email": existing_user["email"]
        },
        "session_expires_in": "1 hour"
    }
