from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import supabase
from auth.jwt_auth import hash_password, verify_password, create_token

router = APIRouter()

class RegisterRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/api/auth/register")
def register(req: RegisterRequest):
    existing = supabase.table("users").select("*").eq("email", req.email).execute()
    if existing.data:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed = hash_password(req.password)
    result = supabase.table("users").insert({
        "email": req.email,
        "password_hash": hashed
    }).execute()
    
    return {"message": "User registered successfully"}

@router.post("/api/auth/login")
def login(req: LoginRequest):
    user = supabase.table("users").select("*").eq("email", req.email).execute()
    
    if not user.data:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    user_data = user.data[0]
    if not verify_password(req.password, user_data["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    token = create_token({"sub": user_data["email"]})
    return {"access_token": token, "token_type": "bearer"}