
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from pwdlib import PasswordHash

from database import students_collection, users_collection


# Password hashing
password_hash = PasswordHash.recommended()


# FastAPI application
app = FastAPI(
    title="EduManage API",
    description="Student Management System",
    version="1.0.0"
)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Student request model
class StudentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    age: int = Field(..., ge=5, le=100)
    course: str = Field(..., min_length=2, max_length=100)
    is_active: bool = True


# Signup request model
class UserSignup(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)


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


# Get all students
@app.get("/students")
def get_students():
    students = list(students_collection.find())

    for student in students:
        student["_id"] = str(student["_id"])

    return students


# Get student by ID
@app.get("/students/{student_id}")
def get_student(student_id: str):
    if not ObjectId.is_valid(student_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid student ID"
        )

    student = students_collection.find_one(
        {"_id": ObjectId(student_id)}
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    student["_id"] = str(student["_id"])
    return student


# Create student
@app.post("/students", status_code=201)
def create_student(student: StudentCreate):
    student_data = student.model_dump()
    result = students_collection.insert_one(student_data)

    return {
        "message": "Student created successfully",
        "student_id": str(result.inserted_id)
    }


# User signup
@app.post("/auth/signup", status_code=201)
def signup(user: UserSignup):

    # Hash the password using Argon2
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
