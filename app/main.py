
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from pymongo.errors import DuplicateKeyError

from app.db import (
    users_collection,
    notes_collection,
    study_packs_collection
)

from app.auth import (
    hash_password,
    verify_password,
    create_access_token,
    verify_access_token
)

from app.models import NoteIn
from app.services import generate_pack


# Create FastAPI application
app = FastAPI(
    title="AI Study Notes Assistant",
    description="Generate study materials from your notes using local AI.",
    version="1.0.0"
)

security = HTTPBearer()


# Request model for registration
class RegisterIn(BaseModel):
    email: EmailStr
    password: str


# Request model for login
class LoginIn(BaseModel):
    email: EmailStr
    password: str


# Convert MongoDB document ID into string
def serialize_note(note):
    note["_id"] = str(note["_id"])
    note["user_id"] = str(note["user_id"])
    return note


# Verify JWT and identify logged-in user
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    try:
        user_id = verify_access_token(token)

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = users_collection.find_one({
        "_id": ObjectId(user_id)
    })

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return str(user["_id"])


# Home route
@app.get("/")
def home():
    return {
        "message": "AI Study Notes Assistant API is running!"
    }


# USER REGISTRATION
@app.post("/auth/register", status_code=201)
def register(user: RegisterIn):

    email = user.email.lower()

    existing_user = users_collection.find_one({
        "email": email
    })

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    user_data = {
        "email": email,
        "password_hash": hash_password(user.password),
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
        "message": "Registration successful",
        "user_id": str(result.inserted_id)
    }


# USER LOGIN
@app.post("/auth/login")
def login(user: LoginIn):

    email = user.email.lower()

    existing_user = users_collection.find_one({
        "email": email
    })

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not verify_password(
        user.password,
        existing_user["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(
        str(existing_user["_id"])
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# CREATE NOTE AND GENERATE STUDY PACK
@app.post("/notes", status_code=201)
async def create_note(
    note: NoteIn,
    user_id: str = Depends(get_current_user)
):

    # Generate study material using Ollama
    study_pack = await generate_pack(note.content)

    current_time = datetime.now(timezone.utc)

    # Save note in MongoDB
    note_data = {
        "user_id": user_id,
        "title": note.title,
        "subject": note.subject,
        "content": note.content,
        "created_at": current_time
    }

    note_result = notes_collection.insert_one(note_data)

    note_id = note_result.inserted_id

    # Save generated study pack
    study_pack_data = {
        "user_id": user_id,
        "note_id": str(note_id),
        "model": "qwen2.5:0.5b",
        "result": study_pack.model_dump(),
        "created_at": current_time
    }

    study_packs_collection.insert_one(study_pack_data)

    return {
        "message": "Note and study pack created successfully",
        "note_id": str(note_id),
        "study_pack": study_pack.model_dump()
    }


# LIST LOGGED-IN USER'S NOTES
@app.get("/notes")
def list_notes(
    user_id: str = Depends(get_current_user)
):

    notes = list(
        notes_collection.find({
            "user_id": user_id
        })
    )

    return [
        serialize_note(note)
        for note in notes
    ]


# READ ONE NOTE
@app.get("/notes/{note_id}")
def get_note(
    note_id: str,
    user_id: str = Depends(get_current_user)
):

    if not ObjectId.is_valid(note_id):
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    note = notes_collection.find_one({
        "_id": ObjectId(note_id),
        "user_id": user_id
    })

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    study_pack = study_packs_collection.find_one({
        "note_id": note_id,
        "user_id": user_id
    })

    return {
        "note": serialize_note(note),
        "study_pack": study_pack["result"] if study_pack else None
    }


# DELETE NOTE AND ITS STUDY PACK
@app.delete("/notes/{note_id}", status_code=204)
def delete_note(
    note_id: str,
    user_id: str = Depends(get_current_user)
):

    if not ObjectId.is_valid(note_id):
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    result = notes_collection.delete_one({
        "_id": ObjectId(note_id),
        "user_id": user_id
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    study_packs_collection.delete_many({
        "note_id": note_id,
        "user_id": user_id
    })

    return None
