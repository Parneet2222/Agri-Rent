#!/usr/bin/env python3
"""
AgriTools Platform - Combined Application
Backend API + Frontend in one file for VS Code simplicity
"""

import streamlit as st
import requests
import json
import sys
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uvicorn
import threading
import time
import webbrowser
import hashlib
from pathlib import Path
import os

# Optional AI/ML imports with fallbacks
PANDAS_AVAILABLE = False
SKLEARN_AVAILABLE = False

try:
    import pandas as pd
    import numpy as np
    PANDAS_AVAILABLE = True
except ImportError:
    pd = None
    np = None

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    TfidfVectorizer = None
    cosine_similarity = None

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  


app = FastAPI(title="AgriTools API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Temporary in-memory storage (replace with database later)
users_db = {}
jobs_db = [
    {
        "id": "1",
        "title": "Farm Worker Needed",
        "description": "Looking for experienced farm worker for seasonal work",
        "category": "Agriculture",
        "jobType": "Full-time",
        "experience": "2+ years",
        "postedBy": "john@farm.com",
        "applications": []
    },
    {
        "id": "2", 
        "title": "Garden Maintenance",
        "description": "Weekly garden maintenance and landscaping work",
        "category": "Landscaping",
        "jobType": "Part-time",
        "experience": "1+ year",
        "postedBy": "sarah@garden.com",
        "applications": []
    },
    {
        "id": "3",
        "title": "Tractor Operator",
        "description": "Experienced tractor operator needed for field operations",
        "category": "Agriculture",
        "jobType": "Full-time",
        "experience": "3+ years",
        "postedBy": "mike@agri.com",
        "applications": []
    },
    {
        "id": "4",
        "title": "Crop Harvesting Assistant",
        "description": "Help with crop harvesting during peak season",
        "category": "Agriculture",
        "jobType": "Seasonal",
        "experience": "1+ year",
        "postedBy": "harvest@farm.com",
        "applications": []
    },
    {
        "id": "5",
        "title": "Irrigation Specialist",
        "description": "Manage irrigation systems and water management",
        "category": "Agriculture",
        "jobType": "Full-time",
        "experience": "2+ years",
        "postedBy": "water@irrigation.com",
        "applications": []
    },
    {
        "id": "6",
        "title": "Greenhouse Technician",
        "description": "Maintain greenhouse operations and plant care",
        "category": "Agriculture",
        "jobType": "Full-time",
        "experience": "2+ years",
        "postedBy": "green@house.com",
        "applications": []
    },
    {
        "id": "7",
        "title": "Livestock Caretaker",
        "description": "Care for farm animals and livestock management",
        "category": "Agriculture",
        "jobType": "Full-time",
        "experience": "2+ years",
        "postedBy": "livestock@farm.com",
        "applications": []
    },
    {
        "id": "8",
        "title": "Farm Equipment Mechanic",
        "description": "Repair and maintain agricultural machinery",
        "category": "Agriculture",
        "jobType": "Full-time",
        "experience": "3+ years",
        "postedBy": "mechanic@tools.com",
        "applications": []
    },
    {
        "id": "9",
        "title": "Organic Farming Assistant",
        "description": "Work with organic farming practices and techniques",
        "category": "Agriculture",
        "jobType": "Part-time",
        "experience": "1+ year",
        "postedBy": "organic@farm.com",
        "applications": []
    },
    {
        "id": "10",
        "title": "Agricultural Sales Representative",
        "description": "Sell agricultural products and equipment",
        "category": "Sales",
        "jobType": "Full-time",
        "experience": "2+ years",
        "postedBy": "sales@agri.com",
        "applications": []
    },
    {
        "id": "11",
        "title": "Farm Supervisor",
        "description": "Supervise farm operations and manage workers",
        "category": "Management",
        "jobType": "Full-time",
        "experience": "5+ years",
        "postedBy": "supervisor@farm.com",
        "applications": []
    },
    {
        "id": "12",
        "title": "Seed Processing Worker",
        "description": "Process and package seeds for distribution",
        "category": "Agriculture",
        "jobType": "Full-time",
        "experience": "1+ year",
        "postedBy": "seeds@processing.com",
        "applications": []
    }
]
tools_db = [
    # HEAVY MACHINERY
    {"id": "1", "name": "TRACTOR", "description": "Heavy-duty tractor for field work", "category": "Heavy Machinery", "condition": "Excellent", "dailyRate": 2500},
    {"id": "2", "name": "CULTIVATOR", "description": "Soil cultivation and preparation", "category": "Heavy Machinery", "condition": "Good", "dailyRate": 2000},
    {"id": "3", "name": "TROLLEY/TRAILER", "description": "Transport equipment and materials", "category": "Heavy Machinery", "condition": "Good", "dailyRate": 1800},
    {"id": "4", "name": "HARVESTER (POTATO/SUGARCANE)", "description": "Specialized crop harvesting", "category": "Heavy Machinery", "condition": "Excellent", "dailyRate": 3000},
    {"id": "5", "name": "BALE LIFTER", "description": "Lift and move bales", "category": "Heavy Machinery", "condition": "Good", "dailyRate": 2200},
    {"id": "6", "name": "BALER", "description": "Bale hay and straw", "category": "Heavy Machinery", "condition": "Good", "dailyRate": 2500},
    {"id": "7", "name": "HOLE DIGGER", "description": "Dig holes for planting", "category": "Heavy Machinery", "condition": "Good", "dailyRate": 2000},
    {"id": "8", "name": "CRANE/BACKHOE", "description": "Heavy lifting and digging", "category": "Heavy Machinery", "condition": "Excellent", "dailyRate": 3000},
    
    # FARMING EQUIPMENT
    {"id": "9", "name": "HARROW", "description": "Soil preparation and leveling", "category": "Farming Equipment", "condition": "Good", "dailyRate": 1500},
    {"id": "10", "name": "ROTAVATOR", "description": "Soil tilling and preparation", "category": "Farming Equipment", "condition": "Good", "dailyRate": 2000},
    {"id": "11", "name": "BRUSH CUTTER", "description": "Cut grass and brush", "category": "Farming Equipment", "condition": "Good", "dailyRate": 1500},
    {"id": "12", "name": "SPRAYER", "description": "Crop protection and fertilization", "category": "Farming Equipment", "condition": "Good", "dailyRate": 1800},
    {"id": "13", "name": "TARPAULIN", "description": "Cover and protect crops", "category": "Farming Equipment", "condition": "Good", "dailyRate": 1500},
    {"id": "14", "name": "POWER WEEDER", "description": "Weed removal and soil cultivation", "category": "Farming Equipment", "condition": "Good", "dailyRate": 2000},
    {"id": "15", "name": "POWER TILLER", "description": "Soil preparation and tilling", "category": "Farming Equipment", "condition": "Good", "dailyRate": 2200},
    {"id": "16", "name": "POWER REAPER", "description": "Crop harvesting machine", "category": "Farming Equipment", "condition": "Good", "dailyRate": 2500},
    {"id": "17", "name": "EARTH AUGER", "description": "Dig holes for posts and plants", "category": "Farming Equipment", "condition": "Good", "dailyRate": 1800},
    {"id": "18", "name": "MOWERS & TRIMMERS", "description": "Grass cutting and trimming", "category": "Farming Equipment", "condition": "Good", "dailyRate": 1500},
    {"id": "19", "name": "PLOUGH", "description": "Traditional soil preparation", "category": "Farming Equipment", "condition": "Good", "dailyRate": 1800},
    {"id": "20", "name": "CULTIVATOR", "description": "Soil cultivation and weed control", "category": "Farming Equipment", "condition": "Good", "dailyRate": 2000},
    {"id": "21", "name": "HARVESTER", "description": "Crop harvesting machine", "category": "Farming Equipment", "condition": "Good", "dailyRate": 2500},
    {"id": "22", "name": "SEEDER", "description": "Plant seeds efficiently", "category": "Farming Equipment", "condition": "Good", "dailyRate": 2000},
    
    # HAND TOOLS
    {"id": "23", "name": "SPADE/SHOVEL", "description": "Digging and moving soil", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "24", "name": "HAND FORK", "description": "Loosen soil and remove weeds", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "25", "name": "HOE", "description": "Weeding and soil preparation", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "26", "name": "RAKE", "description": "Level soil and remove debris", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "27", "name": "PRUNING SHEARS", "description": "Trim and prune plants", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "28", "name": "HAND TROWEL", "description": "Planting and transplanting", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "29", "name": "WHEELBARROW", "description": "Transport materials", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "30", "name": "HAND CULTIVATOR", "description": "Small-scale soil cultivation", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "31", "name": "WEEDING KNIFE", "description": "Remove weeds manually", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "32", "name": "HAND SAW", "description": "Cut branches and wood", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500},
    {"id": "33", "name": "HAY FORK", "description": "Handle hay and straw", "category": "Hand Tools", "condition": "Good", "dailyRate": 1500}
]

# JWT settings
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Security
security = HTTPBearer()

# Pydantic models
class UserBase(BaseModel):
    email: str
    firstName: str
    lastName: str
    clientName: str
    phone: str
    userType: str

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: str  # Changed from EmailStr to str
    password: str

class ForgotPasswordRequest(BaseModel):
    email: str

class ResetPasswordRequest(BaseModel):
    email: str
    reset_code: str
    new_password: str

class JobApplication(BaseModel):
    jobId: str
    applicantEmail: str
    coverLetter: str
    experience: str

# Booking Models
class ToolBookingRequest(BaseModel):
    tool_id: str
    customer_name: str
    phone_number: str
    start_date: str
    end_date: str
    location: str
    address: str
    payment_method: str
    payment_details: str

class PaymentRequest(BaseModel):
    booking_id: str
    amount: float
    payment_method: str
    card_number: Optional[str] = None
    upi_id: Optional[str] = None
    expiry_date: Optional[str] = None
    cvv: Optional[str] = None

class DeliveryStatusUpdate(BaseModel):
    booking_id: str
    status: str  # "delivered" or "returned"
    notes: Optional[str] = None

# Helper functions
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    # Simple token generation without jwt dependency
    token_data = f"{data.get('sub', '')}:{expire.isoformat()}"
    return hashlib.sha256(token_data.encode()).hexdigest()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        # Simple token validation without jwt dependency
        for user_id, user in users_db.items():
            if user.get("token") == token:
                return user
        raise HTTPException(status_code=401, detail="Invalid token")
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============================================================================
# BOOKING SERVICES
# ============================================================================

# Temporary in-memory storage for bookings
bookings_db = []
payments_db = []
delivery_status_db = []

class BookingService:
    def __init__(self):
        self.bookings = bookings_db
        self.payments = payments_db
        self.delivery_status = delivery_status_db
    
    def create_booking(self, request: ToolBookingRequest):
        """Create a new tool booking"""
        try:
            # Find the tool
            tool = None
            for t in tools_db:
                if t["id"] == request.tool_id:
                    tool = t
                    break
            
            if not tool:
                raise ValueError("Tool not found")
            
            # Calculate total cost
            start_date = datetime.fromisoformat(request.start_date)
            end_date = datetime.fromisoformat(request.end_date)
            days = (end_date - start_date).days + 1
            total_cost = days * tool["dailyRate"]
            
            # Create booking
            booking_id = f"BK{len(self.bookings) + 1:04d}"
            booking = {
                "id": booking_id,
                "tool_id": request.tool_id,
                "tool_name": tool["name"],
                "customer_name": request.customer_name,
                "phone_number": request.phone_number,
                "start_date": request.start_date,
                "end_date": request.end_date,
                "location": request.location,
                "address": request.address,
                "total_cost": total_cost,
                "status": "pending_payment",
                "created_at": datetime.now(timezone.utc).isoformat()
            }
            
            self.bookings.append(booking)
            return booking
        except Exception as e:
            print(f"Error creating booking: {e}")
            raise ValueError(f"Failed to create booking: {str(e)}")
    
    def process_payment(self, request: PaymentRequest):
        """Process payment for booking"""
        try:
            # Find booking
            booking = None
            for b in self.bookings:
                if b["id"] == request.booking_id:
                    booking = b
                    break
            
            if not booking:
                raise ValueError("Booking not found")
            
            # Validate payment amount
            if request.amount != booking["total_cost"]:
                raise ValueError("Payment amount mismatch")
            
            # Process payment (simplified)
            payment_id = f"PAY{len(self.payments) + 1:04d}"
            payment = {
                "id": payment_id,
                "booking_id": request.booking_id,
                "amount": request.amount,
                "payment_method": request.payment_method,
                "card_number": request.card_number,
                "upi_id": request.upi_id,
                "status": "completed",
                "processed_at": datetime.now(timezone.utc).isoformat()
            }
            
            self.payments.append(payment)
            
            # Update booking status
            booking["status"] = "confirmed"
            booking["payment_id"] = payment_id
            
            return payment
        except Exception as e:
            print(f"Error processing payment: {e}")
            raise ValueError(f"Failed to process payment: {str(e)}")
    
    def update_delivery_status(self, request: DeliveryStatusUpdate):
        """Update delivery status"""
        try:
            # Find booking
            booking = None
            for b in self.bookings:
                if b["id"] == request.booking_id:
                    booking = b
                    break
            
            if not booking:
                raise ValueError("Booking not found")
            
            # Create delivery status record
            status_id = f"DS{len(self.delivery_status) + 1:04d}"
            status_record = {
                "id": status_id,
                "booking_id": request.booking_id,
                "status": request.status,
                "notes": request.notes,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }
            
            self.delivery_status.append(status_record)
            
            # Update booking status
            if request.status == "delivered":
                booking["status"] = "delivered"
            elif request.status == "returned":
                booking["status"] = "returned"
            
            return status_record
        except Exception as e:
            print(f"Error updating delivery status: {e}")
            raise ValueError(f"Failed to update delivery status: {str(e)}")
    
    def get_booking_status(self, booking_id: str):
        """Get booking status with delivery updates"""
        try:
            # Find booking
            booking = None
            for b in self.bookings:
                if b["id"] == booking_id:
                    booking = b
                    break
            
            if not booking:
                raise ValueError("Booking not found")
            
            # Get delivery status history
            delivery_history = [ds for ds in self.delivery_status if ds["booking_id"] == booking_id]
            
            return {
                "booking": booking,
                "delivery_history": delivery_history
            }
        except Exception as e:
            print(f"Error getting booking status: {e}")
            raise ValueError(f"Failed to get booking status: {str(e)}")

# Initialize booking service
booking_service = BookingService()

# Health check function
def check_backend_health():
    """Check if backend is running and healthy"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

# Basic endpoints
@app.get("/")
async def root():
    return {"message": "AgriTools API is running!", "status": "success"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/auth/register")
async def register(user: UserCreate):
    # Check if user already exists
    for existing_user in users_db.values():
        if existing_user["email"] == user.email:
            raise HTTPException(status_code=400, detail="User already exists")
    
    # Create user document
    user_id = str(len(users_db) + 1)
    user_doc = {
        "id": user_id,
        "email": user.email,
        "firstName": user.firstName,
        "lastName": user.lastName,
        "clientName": user.clientName,
        "phone": user.phone,
        "userType": user.userType,
        "password": user.password,  # In production, hash this!
        "isVerified": False,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "updatedAt": datetime.now(timezone.utc).isoformat()
    }
    
    users_db[user_id] = user_doc
    
    # Create access token
    access_token = create_access_token(data={"sub": user_id})
    user_doc["token"] = access_token
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": user.email,
            "firstName": user.firstName,
            "lastName": user.lastName,
            "clientName": user.clientName,
            "phone": user.phone,
            "userType": user.userType,
            "isVerified": False
        }
    }

@app.post("/api/auth/login")
async def login(user_credentials: UserLogin):
    # Find user
    user = None
    for u in users_db.values():
        if u["email"] == user_credentials.email and u["password"] == user_credentials.password:
            user = u
            break
    
    if not user:
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    # Create access token
    access_token = create_access_token(data={"sub": user["id"]})
    user["token"] = access_token
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "firstName": user["firstName"],
            "lastName": user["lastName"],
            "clientName": user["clientName"],
            "phone": user["phone"],
            "userType": user["userType"],
            "isVerified": user["isVerified"]
        }
    }

@app.get("/api/auth/user")
async def get_user(current_user: dict = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "email": current_user["email"],
        "firstName": current_user["firstName"],
        "lastName": current_user["lastName"],
        "clientName": current_user["clientName"],
        "userType": current_user["userType"],
        "phone": current_user["phone"],
        "isVerified": current_user["isVerified"]
    }

# Job posting endpoint (only for job posters)
@app.post("/api/jobs")
async def create_job(job_data: dict, current_user: dict = Depends(get_current_user)):
    if current_user["userType"] != "employer":
        raise HTTPException(status_code=403, detail="Only employers can post jobs")
    
    job_id = str(len(jobs_db) + 1)
    new_job = {
        "id": job_id,
        "title": job_data["title"],
        "description": job_data["description"],
        "category": job_data["category"],
        "jobType": job_data["jobType"],
        "experience": job_data["experience"],
        "postedBy": current_user["email"],
        "applications": []
    }
    
    jobs_db.append(new_job)
    return new_job

# Job application endpoint
@app.post("/api/jobs/{job_id}/apply")
async def apply_for_job(job_id: str, application: JobApplication, current_user: dict = Depends(get_current_user)):
    if current_user["userType"] != "jobseeker":
        raise HTTPException(status_code=403, detail="Only job seekers can apply for jobs")
    
    # Find the job
    job = None
    for j in jobs_db:
        if j["id"] == job_id:
            job = j
            break
    
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Check if already applied
    for app in job["applications"]:
        if app["applicantEmail"] == current_user["email"]:
            raise HTTPException(status_code=400, detail="Already applied for this job")
    
    # Add application
    application_data = {
        "applicantEmail": current_user["email"],
        "applicantName": f"{current_user['firstName']} {current_user['lastName']}",
        "coverLetter": application.coverLetter,
        "experience": application.experience,
        "appliedAt": datetime.now().isoformat()
    }
    
    job["applications"].append(application_data)
    return {"message": "Application submitted successfully"}

# API endpoints that frontend expects
@app.get("/api/jobs")
async def get_jobs():
    return jobs_db

@app.get("/api/tools")
async def get_tools():
    return tools_db

# ============================================================================
# BOOKING API ENDPOINTS
# ============================================================================

@app.post("/api/bookings")
async def create_booking(request: ToolBookingRequest):
    """Create a new tool booking"""
    try:
        booking = booking_service.create_booking(request)
        return {
            "success": True,
            "booking": booking,
            "message": f"Booking created successfully! Booking ID: {booking['id']}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/payments")
async def process_payment(request: PaymentRequest):
    """Process payment for booking"""
    try:
        payment = booking_service.process_payment(request)
        return {
            "success": True,
            "payment": payment,
            "message": f"Payment processed successfully! Payment ID: {payment['id']}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/delivery-status")
async def update_delivery_status(request: DeliveryStatusUpdate):
    """Update delivery status"""
    try:
        status_record = booking_service.update_delivery_status(request)
        return {
            "success": True,
            "status": status_record,
            "message": f"Delivery status updated to: {request.status}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/bookings/{booking_id}")
async def get_booking_status(booking_id: str):
    """Get booking status with delivery updates"""
    try:
        result = booking_service.get_booking_status(booking_id)
        return {
            "success": True,
            "booking": result["booking"],
            "delivery_history": result["delivery_history"]
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.get("/api/bookings")
async def get_all_bookings():
    """Get all bookings (for admin purposes)"""
    return {
        "success": True,
        "bookings": bookings_db
    }

# Password Reset Endpoints
@app.post("/api/auth/forgot-password")
async def forgot_password(request: ForgotPasswordRequest):
    """Send password reset code to user email"""
    # Find user
    user = None
    for u in users_db.values():
        if u["email"] == request.email:
            user = u
            break
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Generate reset code (simple implementation)
    reset_code = str(hashlib.md5(f"{user['email']}{datetime.now().isoformat()}".encode()).hexdigest())[:8]
    user["reset_code"] = reset_code
    user["reset_expires"] = (datetime.now() + timedelta(hours=1)).isoformat()
    
    # In production, send email here
    print(f"Reset code for {user['email']}: {reset_code}")
    
    return {
        "success": True,
        "message": f"Reset code sent to {request.email}",
        "reset_code": reset_code  # Remove this in production
    }

@app.post("/api/auth/reset-password")
async def reset_password(request: ResetPasswordRequest):
    """Reset user password with reset code"""
    # Find user
    user = None
    for u in users_db.values():
        if u["email"] == request.email:
            user = u
            break
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check reset code
    if not user.get("reset_code") or user["reset_code"] != request.reset_code:
        raise HTTPException(status_code=400, detail="Invalid reset code")
    
    # Check expiration
    if datetime.now() > datetime.fromisoformat(user.get("reset_expires", "1970-01-01")):
        raise HTTPException(status_code=400, detail="Reset code expired")
    
    # Update password
    user["password"] = request.new_password
    user.pop("reset_code", None)
    user.pop("reset_expires", None)
    user["updatedAt"] = datetime.now(timezone.utc).isoformat()
    
    return {
        "success": True,
        "message": "Password reset successfully"
    }

# ============================================================================
# FRONTEND CODE (Original - No Changes, Just Added Apply Button)
# ============================================================================

# Page configuration
st.set_page_config(
    page_title="AgriTools Platform",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS for beautiful and interactive design
st.markdown("""
<style>
    .main .block-container {
        background: linear-gradient(135deg, #f0f8f0 0%, #e8f5e8 100%);
        padding: 2rem;
    }
    .stApp {
        background: linear-gradient(135deg, #f0f8f0 0%, #e8f5e8 100%);
    }
    .stSidebar {
        background: linear-gradient(180deg, #2e7d32 0%, #4caf50 100%);
        color: white;
    }
    .stSidebar .stButton > button {
        background-color: rgba(255,255,255,0.1);
        color: white;
        border: 1px solid rgba(255,255,255,0.3);
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: all 0.3s ease;
        width: 100%;
        margin: 0.2rem 0;
    }
    .stSidebar .stButton > button:hover {
        background-color: rgba(255,255,255,0.2);
        transform: translateX(5px);
    }
    .stButton > button {
        background: linear-gradient(45deg, #4CAF50, #45a049);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.7rem 2rem;
        font-weight: bold;
        font-size: 1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(76, 175, 80, 0.3);
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(76, 175, 80, 0.4);
    }
    .stExpander {
        background: linear-gradient(135deg, #ffffff 0%, #f8fff8 100%);
        border: 2px solid #4CAF50;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    .stExpander .streamlit-expanderHeader {
        background: linear-gradient(90deg, #4CAF50, #66bb6a);
        color: white;
        border-radius: 15px 15px 0 0;
        font-weight: bold;
    }
    .stInfo {
        background: linear-gradient(135deg, #e8f5e8 0%, #f1f8e9 100%);
        border-left: 5px solid #4CAF50;
        border-radius: 10px;
        padding: 1rem;
        box-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    .stSuccess {
        background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%);
        border: 1px solid #4CAF50;
        border-radius: 10px;
        color: #2e7d32;
    }
    .stError {
        background: linear-gradient(135deg, #ffebee 0%, #ffcdd2 100%);
        border: 1px solid #f44336;
        border-radius: 10px;
        color: #c62828;
    }
    .stWarning {
        background: linear-gradient(135deg, #fff3e0 0%, #ffe0b2 100%);
        border: 1px solid #ff9800;
        border-radius: 10px;
        color: #e65100;
    }
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fff8 100%);
        border: 2px solid #4CAF50;
        border-radius: 15px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        transition: transform 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-5px);
    }
    .hero-section {
        background: linear-gradient(135deg, #4CAF50 0%, #66bb6a 100%);
        color: white;
        padding: 3rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 25px rgba(76, 175, 80, 0.3);
    }
    .feature-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        transition: transform 0.3s ease;
        border: 2px solid transparent;
    }
    .feature-card:hover {
        transform: translateY(-5px);
        border-color: #4CAF50;
    }
    .tool-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8fff8 100%);
        border: 2px solid #4CAF50;
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .price-tag {
        background: linear-gradient(45deg, #4CAF50, #45a049);
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
    }
    .chat-message {
        background: linear-gradient(135deg, #e3f2fd 0%, #f3e5f5 100%);
        border-radius: 15px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #4CAF50;
    }
    .user-message {
        background: linear-gradient(135deg, #e8f5e8 0%, #f1f8e9 100%);
        border-left: 4px solid #66bb6a;
    }
    /* Interactive Animations */
    .hero-section {
        animation: heroPulse 3s ease-in-out infinite;
    }
    @keyframes heroPulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.02); }
        100% { transform: scale(1); }
    }
    .feature-card {
        animation: cardFloat 4s ease-in-out infinite;
    }
    @keyframes cardFloat {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-5px); }
        100% { transform: translateY(0px); }
    }
    .feature-card:hover {
        transform: translateY(-10px) scale(1.05);
        box-shadow: 0 8px 25px rgba(76, 175, 80, 0.3);
    }
    .tool-card {
        animation: toolCardSlide 2s ease-in-out infinite;
    }
    @keyframes toolCardSlide {
        0% { transform: translateX(0px); }
        50% { transform: translateX(3px); }
        100% { transform: translateX(0px); }
    }
    .tool-card:hover {
        transform: translateY(-5px) rotate(2deg);
        box-shadow: 0 8px 25px rgba(76, 175, 80, 0.4);
    }
    .price-tag {
        animation: priceTagBounce 2s ease-in-out infinite;
    }
    @keyframes priceTagBounce {
        0% { transform: scale(1); }
        50% { transform: scale(1.1); }
        100% { transform: scale(1); }
    }
    .metric-card {
        animation: metricCardGlow 3s ease-in-out infinite;
    }
    @keyframes metricCardGlow {
        0% { box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
        50% { box-shadow: 0 4px 25px rgba(76, 175, 80, 0.3); }
        100% { box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
    }
    .metric-card:hover {
        transform: translateY(-5px) scale(1.05);
    }
    .qr-code-container {
        background: white;
        border: 3px solid #4CAF50;
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 8px 25px rgba(76, 175, 80, 0.3);
        animation: qrCodePulse 2s ease-in-out infinite;
    }
    @keyframes qrCodePulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.05); }
        100% { transform: scale(1); }
    }
    .payment-success {
        background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%);
        border: 2px solid #4CAF50;
        border-radius: 15px;
        padding: 20px;
        text-align: center;
        animation: successBounce 1s ease-in-out;
    }
    @keyframes successBounce {
        0% { transform: scale(0.8); opacity: 0; }
        50% { transform: scale(1.1); opacity: 0.8; }
        100% { transform: scale(1); opacity: 1; }
    }
    .activity-feed {
        background: linear-gradient(135deg, #f0f8f0 0%, #e8f5e8 100%);
        border-radius: 15px;
        padding: 20px;
        border: 2px solid #4CAF50;
        animation: activitySlide 0.5s ease-in-out;
    }
    @keyframes activitySlide {
        0% { transform: translateX(-100px); opacity: 0; }
        100% { transform: translateX(0); opacity: 1; }
    }
</style>
""", unsafe_allow_html=True)

# API configuration
API_BASE_URL = "http://localhost:5000"

# Session state initialization
if 'user' not in st.session_state:
    st.session_state.user = None
if 'token' not in st.session_state:
    st.session_state.token = None

# Email notification function
def send_booking_email(booking_data, payment_data):
    """Send booking confirmation email"""
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        
        # Email configuration (you can configure these)
        SMTP_SERVER = "smtp.gmail.com"  # Change to your SMTP server
        SMTP_PORT = 587
        EMAIL_ADDRESS = "agritools@example.com"  # Change to your email
        EMAIL_PASSWORD = "your_app_password"  # Change to your app password
        
        # For demo purposes, we'll simulate email sending
        # In production, configure actual SMTP settings
        
        # Create email content
        subject = f"🎉 Tool Booking Confirmed - {booking_data['id']}"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; background-color: #f0f8f0; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
                <h2 style="color: #4CAF50; text-align: center;">🌱 AgriTools Platform</h2>
                <h3 style="color: #2e7d32;">Booking Confirmation</h3>
                
                <div style="background-color: #e8f5e8; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h4 style="color: #4CAF50; margin-top: 0;">Booking Details</h4>
                    <p><strong>Booking ID:</strong> {booking_data['id']}</p>
                    <p><strong>Tool:</strong> {booking_data['tool_name']}</p>
                    <p><strong>Customer:</strong> {booking_data['customer_name']}</p>
                    <p><strong>Phone:</strong> {booking_data['phone_number']}</p>
                    <p><strong>Start Date:</strong> {booking_data['start_date']}</p>
                    <p><strong>End Date:</strong> {booking_data['end_date']}</p>
                    <p><strong>Location:</strong> {booking_data['location']}</p>
                    <p><strong>Address:</strong> {booking_data['address']}</p>
                    <p><strong>Total Cost:</strong> ₹{booking_data['total_cost']:,}</p>
                </div>
                
                <div style="background-color: #e3f2fd; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h4 style="color: #1976d2; margin-top: 0;">Payment Details</h4>
                    <p><strong>Payment ID:</strong> {payment_data['id']}</p>
                    <p><strong>Amount:</strong> ₹{payment_data['amount']:,}</p>
                    <p><strong>Payment Method:</strong> {payment_data['payment_method']}</p>
                    <p><strong>Status:</strong> ✅ Completed</p>
                    <p><strong>Processed:</strong> {payment_data['processed_at']}</p>
                </div>
                
                <div style="background-color: #fff3e0; padding: 20px; border-radius: 8px; margin: 20px 0;">
                    <h4 style="color: #f57c00; margin-top: 0;">Next Steps</h4>
                    <ul>
                        <li>📞 Our team will contact you for delivery arrangements</li>
                        <li>🚚 Tool will be delivered to your specified address</li>
                        <li>📱 You can track delivery status using your Booking ID</li>
                        <li>📧 You'll receive updates via email and SMS</li>
                    </ul>
                </div>
                
                <div style="text-align: center; margin-top: 30px;">
                    <p style="color: #666;">Thank you for choosing AgriTools Platform!</p>
                    <p style="color: #666;">For support, contact us at support@agritools.com</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        # For demo purposes, we'll just log the email content
        # In production, you would send the actual email here
        print("=" * 50)
        print("📧 EMAIL NOTIFICATION")
        print("=" * 50)
        print(f"To: {booking_data['customer_name']} <customer@example.com>")
        print(f"Subject: {subject}")
        print("Content: HTML email with booking confirmation")
        print("=" * 50)
        
        # Simulate email sending success
        return True
        
    except Exception as e:
        print(f"Email sending error: {e}")
        return False
# Helper functions
def make_api_request(endpoint, method="GET", data=None, token=None, timeout=10, retries=3):
    url = f"{API_BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    for attempt in range(retries):
        try:
            if method == "GET":
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == "POST":
                response = requests.post(url, json=data, headers=headers, timeout=timeout)
            else:
                st.error(f"Unsupported HTTP method: {method}")
                return None
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                st.error(f"API endpoint not found: {endpoint}")
                return None
            elif response.status_code == 500:
                st.error(f"Server error: {response.text}")
                return None
            else:
                if attempt < retries - 1:
                    st.warning(f"API Error {response.status_code}, retrying... (attempt {attempt + 1}/{retries})")
                    time.sleep(1)
                    continue
                else:
                    st.error(f"API Error: {response.status_code} - {response.text}")
                    return None
                    
        except requests.exceptions.ConnectionError:
            if attempt < retries - 1:
                st.warning(f"Connection failed, retrying... (attempt {attempt + 1}/{retries})")
                time.sleep(2)
                continue
            else:
                st.error("❌ Cannot connect to backend API. Please ensure the backend is running on http://localhost:5000")
                return None
        except requests.exceptions.Timeout:
            if attempt < retries - 1:
                st.warning(f"Request timeout, retrying... (attempt {attempt + 1}/{retries})")
                time.sleep(1)
                continue
            else:
                st.error("Request timeout. The server is taking too long to respond.")
                return None
        except Exception as e:
            st.error(f"Unexpected error: {str(e)}")
            return None
    
    return None

# Authentication functions
def login_user(email, password):
    data = {"email": email, "password": password}  # Fixed: was "password": "password"
    result = make_api_request("/api/auth/login", method="POST", data=data)
    
    if result:
        st.session_state.user = result.get("user", {})
        st.session_state.token = result.get("access_token", None)
        st.success("Login successful!")
        return True
    return False

def register_user(user_data):
    result = make_api_request("/api/auth/register", method="POST", data=user_data)
    
    if result:
        st.session_state.user = result.get("user", {})
        st.session_state.token = result.get("access_token", None)
        st.success("Registration successful!")
        return True
    return False

def logout_user():
    st.session_state.user = None
    st.session_state.token = None
    st.success("Logged out successfully!")

# Job application function
def apply_for_job(job_id, cover_letter, experience):
    if not st.session_state.user:
        st.error("Please login to apply for jobs")
        return False
    
    data = {
        "jobId": job_id,
        "applicantEmail": st.session_state.user["email"],
        "coverLetter": cover_letter,
        "experience": experience
    }
    
    result = make_api_request(f"/api/jobs/{job_id}/apply", method="POST", data=data, token=st.session_state.token)
    if result:
        st.success("Application submitted successfully!")
        return True
    return False

# Page functions
def home_page():
    # Hero Section
    st.markdown("""
    <div class="hero-section">
        <h1 style="font-size: 3rem; margin-bottom: 1rem;">🌱 AgriTools Platform</h1>
        <h2 style="font-size: 1.5rem; margin-bottom: 2rem; opacity: 0.9;">AI-Powered Agricultural Tools Rental & Job Posting Platform</h2>
        <p style="font-size: 1.2rem; margin-bottom: 2rem; opacity: 0.8;">Connect with agricultural communities, find jobs, rent tools, and get AI-powered farming advice. Build a sustainable future for farming and rural development.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Backend Health Check
    if not check_backend_health():
        st.error("⚠️ **Backend API is not running!** Please start the backend server first.")
        st.info("To start the backend, run: `python agritools_app.py` in your terminal")
        return
    
    # Quick Stats
    st.subheader("📊 Platform Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <h3 style="color: #4CAF50; margin: 0;">33+</h3>
            <p style="margin: 0.5rem 0 0 0;">Tools Available</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <h3 style="color: #4CAF50; margin: 0;">₹1500-3000</h3>
            <p style="margin: 0.5rem 0 0 0;">Daily Rental Range</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <h3 style="color: #4CAF50; margin: 0;">AI-Powered</h3>
            <p style="margin: 0.5rem 0 0 0;">Smart Recommendations</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <h3 style="color: #4CAF50; margin: 0;">24/7</h3>
            <p style="margin: 0.5rem 0 0 0;">Platform Access</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # AI Features Section
    st.subheader("🛠️ Tool Booking Features")
    ai_col1, ai_col2, ai_col3, ai_col4 = st.columns(4)
    
    with ai_col1:
        st.markdown("""
        <div class="feature-card">
            <h4 style="color: #4CAF50; margin-top: 0;">📅 Easy Booking</h4>
            <p>Book agricultural tools with simple form including name, phone, dates, and location details.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with ai_col2:
        st.markdown("""
        <div class="feature-card">
            <h4 style="color: #4CAF50; margin-top: 0;">💳 Secure Payments</h4>
            <p>Pay securely using cards or UPI IDs with our integrated payment gateway for tool rentals.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with ai_col3:
        st.markdown("""
        <div class="feature-card">
            <h4 style="color: #4CAF50; margin-top: 0;">🚚 Delivery Tracking</h4>
            <p>Track your tool delivery and return status with real-time updates and notifications.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with ai_col4:
        st.markdown("""
        <div class="feature-card">
            <h4 style="color: #4CAF50; margin-top: 0;">📱 24/7 Support</h4>
            <p>Get round-the-clock support for all your tool booking and rental needs.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Platform Features Section
    st.subheader("📋 Platform Features")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h4 style="color: #4CAF50; margin-top: 0;">💼 Find Jobs</h4>
            <p>Discover agricultural and household jobs in your area. Connect with employers and grow your career in farming.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <h4 style="color: #4CAF50; margin-top: 0;">🛠️ Rent Tools</h4>
            <p>Access a wide range of agricultural tools and equipment. Save money by renting instead of buying expensive machinery.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <h4 style="color: #4CAF50; margin-top: 0;">🤝 Build Community</h4>
            <p>Connect with fellow farmers and agricultural professionals. Share knowledge, resources, and experiences.</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Tool Booking Quick Access
    st.markdown("---")
    st.subheader("🛠️ Tool Booking")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <h4 style="color: #4CAF50; margin-top: 0;">Ready to Book Tools?</h4>
            <p>Browse our extensive collection of agricultural tools and book them with our easy booking system! Complete with secure payments and delivery tracking.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if st.button("🛠️ Browse & Book Tools", type="primary", use_container_width=True):
            st.session_state.page = "tools"
            st.rerun()
    
    # Interactive Graphics Section
    st.markdown("---")
    st.subheader("📊 Platform Analytics")
    
    # Create interactive charts
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Tool usage chart
        st.markdown("### 🛠️ Tool Usage Trends")
        
        # Sample data for demonstration
        import pandas as pd
        import numpy as np
        
        # Create sample data
        tools_data = {
            'Tool': ['Tractor', 'Cultivator', 'Harvester', 'Sprayer', 'Rotavator'],
            'Bookings': [45, 38, 32, 28, 25],
            'Revenue': [112500, 76000, 80000, 50400, 55000]
        }
        df_tools = pd.DataFrame(tools_data)
        
        # Create bar chart
        st.bar_chart(df_tools.set_index('Tool')['Bookings'])
        
        # Add interactive elements
        selected_tool = st.selectbox("Select Tool for Details", df_tools['Tool'])
        if selected_tool:
            tool_info = df_tools[df_tools['Tool'] == selected_tool].iloc[0]
            st.metric("Total Bookings", tool_info['Bookings'])
            st.metric("Revenue Generated", f"₹{tool_info['Revenue']:,}")
    
    with col2:
        # Revenue chart
        st.markdown("### 💰 Revenue Analytics")
        
        # Create sample revenue data
        revenue_data = {
            'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
            'Revenue': [150000, 180000, 220000, 195000, 250000, 280000]
        }
        df_revenue = pd.DataFrame(revenue_data)
        
        # Create line chart
        st.line_chart(df_revenue.set_index('Month')['Revenue'])
        
        # Add metrics
        col2_1, col2_2 = st.columns(2)
        with col2_1:
            st.metric("Total Revenue", "₹12,75,000")
        with col2_2:
            st.metric("Growth Rate", "+12.5%")
    
    with col3:
        # Customer satisfaction
        st.markdown("### ⭐ Customer Satisfaction")
        
        # Create pie chart data
        satisfaction_data = {
            'Rating': ['5 Stars', '4 Stars', '3 Stars', '2 Stars', '1 Star'],
            'Count': [65, 25, 8, 2, 0]
        }
        df_satisfaction = pd.DataFrame(satisfaction_data)
        
        # Create pie chart
        st.bar_chart(df_satisfaction.set_index('Rating')['Count'])
        
        # Add satisfaction metrics
        st.metric("Average Rating", "4.5/5")
        st.metric("Happy Customers", "90%")
    
    # Interactive map simulation
    st.markdown("---")
    st.subheader("🗺️ Service Coverage Map")
    
    # Create a simple map visualization
    map_data = {
        'City': ['Delhi', 'Mumbai', 'Bangalore', 'Chennai', 'Kolkata', 'Hyderabad'],
        'latitude': [28.6139, 19.0760, 12.9716, 13.0827, 22.5726, 17.3850],
        'longitude': [77.2090, 72.8777, 77.5946, 80.2707, 88.3639, 78.4867],
        'Active_Bookings': [25, 18, 22, 15, 12, 20]
    }
    df_map = pd.DataFrame(map_data)
    
    # Display map data
    st.map(df_map[['latitude', 'longitude']])
    
    # Add city selection
    selected_city = st.selectbox("Select City for Details", df_map['City'])
    if selected_city:
        city_info = df_map[df_map['City'] == selected_city].iloc[0]
        col_map1, col_map2, col_map3 = st.columns(3)
        with col_map1:
            st.metric("Active Bookings", city_info['Active_Bookings'])
        with col_map2:
            st.metric("Latitude", f"{city_info['latitude']:.4f}")
        with col_map3:
            st.metric("Longitude", f"{city_info['longitude']:.4f}")
    
    # Real-time activity feed
    st.markdown("---")
    st.subheader("🔄 Real-time Activity Feed")
    
    # Create activity data
    activities = [
        {"time": "2 minutes ago", "activity": "New booking: Tractor BK0012", "type": "booking"},
        {"time": "5 minutes ago", "activity": "Payment received: ₹2,500", "type": "payment"},
        {"time": "8 minutes ago", "activity": "Tool delivered: Cultivator", "type": "delivery"},
        {"time": "12 minutes ago", "activity": "New user registered: John Doe", "type": "user"},
        {"time": "15 minutes ago", "activity": "Tool returned: Harvester", "type": "return"}
    ]
    
    # Display activity feed
    st.markdown('<div class="activity-feed">', unsafe_allow_html=True)
    for activity in activities:
        icon = "📅" if activity["type"] == "booking" else "💳" if activity["type"] == "payment" else "🚚" if activity["type"] == "delivery" else "👤" if activity["type"] == "user" else "↩️"
        st.markdown(f"{icon} **{activity['activity']}** - *{activity['time']}*")
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Call to Action
    if not st.session_state.user:
        st.markdown("---")
        st.markdown("""
        <div class="feature-card" style="text-align: center; background: linear-gradient(135deg, #e8f5e8 0%, #f1f8e9 100%);">
            <h3 style="color: #4CAF50; margin-top: 0;">🚀 Ready to Get Started?</h3>
            <p style="font-size: 1.1rem;">Use the sidebar to explore available jobs and tools, or create an account to access all features!</p>
        </div>
        """, unsafe_allow_html=True)

def jobs_page():
    st.title("💼 Job Corner")
    
    # Get jobs from API
    jobs = make_api_request("/api/jobs")
    
    if jobs:
        for job in jobs:
            with st.expander(f"📋 {job['title']} - {job['category']}"):
                st.write(f"**Description:** {job['description']}")
                st.write(f"**Job Type:** {job['jobType']}")
                st.write(f"**Experience Required:** {job['experience']}")
                st.write(f"**Posted by:** {job['postedBy']}")
                
                # Show applications count
                applications_count = len(job.get('applications', []))
                st.write(f"**Applications:** {applications_count}")
                
                # Apply button (only for job seekers)
                if st.session_state.user and st.session_state.user.get('userType') == 'user':
                    st.markdown("---")
                    st.subheader("Apply for this Job")
                    
                    cover_letter = st.text_area("Cover Letter", key=f"cover_{job['id']}")
                    experience = st.text_area("Your Experience", key=f"exp_{job['id']}")
                    
                    if st.button(f"📝 Apply for {job['title']}", key=f"apply_{job['id']}"):
                        if cover_letter and experience:
                            apply_for_job(job['id'], cover_letter, experience)
                        else:
                            st.error("Please fill in both cover letter and experience")
                
                # Show applications (only for job poster)
                elif st.session_state.user and st.session_state.user.get('email') == job.get('postedBy'):
                    st.markdown("---")
                    st.subheader("Applications Received")
                    applications = job.get('applications', [])
                    if applications:
                        for app in applications:
                            st.write(f"**Applicant:** {app['applicantName']}")
                            st.write(f"**Experience:** {app['experience']}")
                            st.write(f"**Cover Letter:** {app['coverLetter']}")
                            st.write(f"**Applied:** {app['appliedAt']}")
                            st.markdown("---")
                    else:
                        st.info("No applications yet")
    else:
        st.info("No jobs available at the moment")

def tools_page():
    st.title("🛠️ Available Tools")
    st.markdown("**Choose from 33+ agricultural tools with daily rental rates from ₹1,500 to ₹3,000**")
    
    # Get tools from API
    tools = make_api_request("/api/tools")
    
    if tools:
        # Group tools by category
        categories = {}
        for tool in tools:
            category = tool['category']
            if category not in categories:
                categories[category] = []
            categories[category].append(tool)
        
        # Display tools by category
        for category, category_tools in categories.items():
            st.subheader(f"📂 {category}")
            
            # Create columns for tools
            cols = st.columns(3)
            for i, tool in enumerate(category_tools):
                with cols[i % 3]:
                    st.markdown(f"""
                    <div class="tool-card">
                        <h4 style="color: #4CAF50; margin-top: 0;">{tool['name']}</h4>
                        <p><strong>Description:</strong> {tool['description']}</p>
                        <p><strong>Condition:</strong> {tool['condition']}</p>
                        <div class="price-tag">₹{tool['dailyRate']:,}/day</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button(f"📅 Book {tool['name']}", key=f"book_{tool['id']}", use_container_width=True):
                        st.session_state.selected_tool = tool
                        st.session_state.page = "book_tool"
                        st.rerun()
            
            st.markdown("---")
    else:
        st.info("No tools available at the moment")

def post_job_page():
    st.title("📝 Post a New Job")
    
    if not st.session_state.user:
        st.error("Please login to post jobs")
        return
    
    if st.session_state.user.get('userType') != 'owner':
        st.error("Only employers can post jobs")
        return
    
    with st.form("post_job_form"):
        title = st.text_input("Job Title")
        description = st.text_area("Job Description")
        category = st.selectbox("Category", ["Agriculture", "Landscaping", "Construction", "Other"])
        job_type = st.selectbox("Job Type", ["Full-time", "Part-time", "Contract", "Seasonal"])
        experience = st.text_input("Experience Required")
        
        submitted = st.form_submit_button("Post Job")
        
        if submitted:
            if title and description and experience:
                job_data = {
                    "title": title,
                    "description": description,
                    "category": category,
                    "jobType": job_type,
                    "experience": experience
                }
                
                result = make_api_request("/api/jobs", method="POST", data=job_data, token=st.session_state.token)
                if result:
                    st.success("Job posted successfully!")
                    st.session_state.page = "jobs"
                else:
                    st.error("Failed to post job")
            else:
                st.error("Please fill in all fields")

def auth_page():
    if st.session_state.page == "login":
        st.title("🔐 Login")
        
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login")
            
            if submitted:
                if email and password:
                    if login_user(email, password):
                        st.session_state.page = "home"
                else:
                    st.error("Please fill in all fields")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Don't have an account? Register"):
                st.session_state.page = "register"
        with col2:
            if st.button("Forgot Password?"):
                st.session_state.page = "forgot_password"
    
    elif st.session_state.page == "forgot_password":
        st.title("🔑 Forgot Password")
        
        with st.form("forgot_password_form"):
            email = st.text_input("Enter your email address")
            submitted = st.form_submit_button("Send Reset Code")
            
            if submitted:
                if email:
                    with st.spinner("Sending reset code..."):
                        response = make_api_request("/api/auth/forgot-password", method="POST", data={"email": email})
                    
                    if response and response.get("success"):
                        st.success(f"Reset code sent to {email}")
                        st.info(f"Reset Code: {response.get('reset_code', 'Check console')}")
                        st.session_state.page = "reset_password"
                        st.session_state.reset_email = email
                    else:
                        st.error("Failed to send reset code. Please try again.")
                else:
                    st.error("Please enter your email address")
        
        if st.button("Back to Login"):
            st.session_state.page = "login"
    
    elif st.session_state.page == "reset_password":
        st.title("🔄 Reset Password")
        
        with st.form("reset_password_form"):
            email = st.text_input("Email", value=st.session_state.get("reset_email", ""), disabled=True)
            reset_code = st.text_input("Enter Reset Code")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            submitted = st.form_submit_button("Reset Password")
            
            if submitted:
                if reset_code and new_password and confirm_password:
                    if new_password == confirm_password:
                        with st.spinner("Resetting password..."):
                            response = make_api_request("/api/auth/reset-password", method="POST", data={
                                "email": email,
                                "reset_code": reset_code,
                                "new_password": new_password
                            })
                        
                        if response and response.get("success"):
                            st.success("Password reset successfully! You can now login with your new password.")
                            st.session_state.page = "login"
                        else:
                            st.error("Failed to reset password. Please check your reset code.")
                    else:
                        st.error("Passwords do not match")
                else:
                    st.error("Please fill in all fields")
        
        if st.button("Back to Login"):
            st.session_state.page = "login"
    
    elif st.session_state.page == "register":
        st.title("📝 Register")
        
        with st.form("register_form"):
            email = st.text_input("Email")
            first_name = st.text_input("First Name")
            last_name = st.text_input("Last Name")
            client_name = st.text_input("Client/Company Name")
            phone = st.text_input("Phone")
            user_type = st.selectbox("User Type", ["Owner", "User"])
            password = st.text_input("Password", type="password")
            
            submitted = st.form_submit_button("Register")
            
            if submitted:
                if email and first_name and last_name and password:
                    user_data = {
                        "email": email,
                        "firstName": first_name,
                        "lastName": last_name,
                        "clientName": client_name,
                        "phone": phone,
                        "userType": user_type,
                        "password": password
                    }
                    
                    if register_user(user_data):
                        st.session_state.page = "home"
                else:
                    st.error("Please fill in all required fields")
        
        if st.button("Already have an account? Login"):
            st.session_state.page = "login"

def book_tool_page():
    st.title("📅 Book Tool")
    
    if 'selected_tool' not in st.session_state:
        st.error("No tool selected. Please go back to tools page and select a tool.")
        if st.button("Back to Tools"):
            st.session_state.page = "tools"
            st.rerun()
        return
    
    tool = st.session_state.selected_tool
    
    # Display tool information
    st.markdown(f"""
    <div class="tool-card">
        <h3 style="color: #4CAF50; margin-top: 0;">{tool['name']}</h3>
        <p><strong>Description:</strong> {tool['description']}</p>
        <p><strong>Category:</strong> {tool['category']}</p>
        <p><strong>Condition:</strong> {tool['condition']}</p>
        <div class="price-tag">₹{tool['dailyRate']:,}/day</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Booking form
    with st.form("booking_form"):
        st.subheader("📝 Booking Details")
        
        col1, col2 = st.columns(2)
        
        with col1:
            customer_name = st.text_input("Full Name *", placeholder="Enter your full name")
            phone_number = st.text_input("Phone Number *", placeholder="Enter your phone number")
            location = st.text_input("Location *", placeholder="e.g., Delhi, Mumbai")
        
        with col2:
            start_date = st.date_input("Start Date *", min_value=datetime.now().date())
            end_date = st.date_input("End Date *", min_value=datetime.now().date())
            
        address = st.text_area("Full Address *", placeholder="Enter complete address for delivery")
        
        # Calculate total cost
        if start_date and end_date:
            days = (end_date - start_date).days + 1
            total_cost = days * tool['dailyRate']
            st.info(f"**Total Cost:** ₹{total_cost:,} for {days} day(s)")
        
        submitted = st.form_submit_button("Proceed to Payment")
        
        if submitted:
            if customer_name and phone_number and location and address and start_date and end_date:
                if end_date <= start_date:
                    st.error("End date must be after start date")
                else:
                    # Store booking data
                    st.session_state.booking_data = {
                        "tool_id": tool['id'],
                        "customer_name": customer_name,
                        "phone_number": phone_number,
                        "start_date": start_date.isoformat(),
                        "end_date": end_date.isoformat(),
                        "location": location,
                        "address": address,
                        "total_cost": total_cost
                    }
                    st.session_state.page = "payment"
            st.rerun()
        else:
                st.error("Please fill in all required fields")
    
    if st.button("Back to Tools"):
        st.session_state.page = "tools"
        st.rerun()

def payment_page():
    st.title("💳 Payment")
    
    if 'booking_data' not in st.session_state:
        st.error("No booking data found. Please go back and complete the booking form.")
        if st.button("Back to Tools"):
            st.session_state.page = "tools"
            st.rerun()
        return
    
    booking_data = st.session_state.booking_data
    
    # Display booking summary
    st.subheader("📋 Booking Summary")
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Tool:** {st.session_state.selected_tool['name']}")
        st.write(f"**Customer:** {booking_data['customer_name']}")
        st.write(f"**Phone:** {booking_data['phone_number']}")
    
    with col2:
        st.write(f"**Start Date:** {booking_data['start_date']}")
        st.write(f"**End Date:** {booking_data['end_date']}")
        st.write(f"**Location:** {booking_data['location']}")
    
    st.write(f"**Address:** {booking_data['address']}")
    st.write(f"**Total Amount:** ₹{booking_data['total_cost']:,}")
    
    st.markdown("---")
    
    # Payment form
    with st.form("payment_form"):
        st.subheader("💳 Payment Details")
        
        payment_method = st.selectbox("Payment Method *", ["Credit Card", "Debit Card", "UPI ID"])
        
        if payment_method in ["Credit Card", "Debit Card"]:
            col1, col2 = st.columns(2)
            with col1:
                card_number = st.text_input("Card Number *", placeholder="1234 5678 9012 3456")
                expiry_date = st.text_input("Expiry Date *", placeholder="MM/YY")
            with col2:
                cvv = st.text_input("CVV *", placeholder="123", type="password")
                cardholder_name = st.text_input("Cardholder Name *", placeholder="Name on card")
        else:
            # UPI Payment Section
            st.markdown("### 💳 UPI Payment Details")
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("#### 📱 UPI ID Details")
                upi_id = st.text_input("UPI ID *", placeholder="yourname@paytm", key="upi_id")
                
                # Generate UPI payment link
                if upi_id:
                    upi_link = f"upi://pay?pa={upi_id}&pn=AgriTools&am={booking_data['total_cost']}&cu=INR&tn=Tool+Booking"
                    st.markdown(f"**UPI Payment Link:**")
                    st.code(upi_link, language=None)
                    
                    # Copy to clipboard button
                    if st.button("📋 Copy UPI Link", key="copy_upi"):
                        st.success("UPI link copied! Use this in your UPI app.")
            
            with col2:
                st.markdown("#### 📱 QR Code Payment")
                
                # Generate QR Code for UPI payment
                try:
                    import qrcode
                    from io import BytesIO
                    import base64
                    
                    # Create QR code data
                    qr_data = f"upi://pay?pa={upi_id if upi_id else 'yourname@paytm'}&pn=AgriTools&am={booking_data['total_cost']}&cu=INR&tn=Tool+Booking"
                    
                    # Generate QR code
                    qr = qrcode.QRCode(version=1, box_size=10, border=5)
                    qr.add_data(qr_data)
                    qr.make(fit=True)
                    
                    # Create QR code image
                    qr_img = qr.make_image(fill_color="black", back_color="white")
                    
                    # Convert to base64 for display
                    buffer = BytesIO()
                    qr_img.save(buffer, format='PNG')
                    buffer.seek(0)
                    qr_base64 = base64.b64encode(buffer.getvalue()).decode()
                    
                    # Display QR code
                    st.markdown("**Scan QR Code with UPI App:**")
                    st.markdown(f'<div class="qr-code-container"><img src="data:image/png;base64,{qr_base64}" width="200" height="200"></div>', unsafe_allow_html=True)
                    
                    # Payment instructions
                    st.markdown("")
                    st.markdown("**Payment Instructions:**")
                    st.markdown("1. 📱 Open your UPI app (Paytm, PhonePe, Google Pay, etc.)")
                    st.markdown("2. 📷 Scan the QR code above")
                    st.markdown("3. ✅ Verify amount and pay")
                    st.markdown("4. 📧 You'll receive confirmation email")
                    
                except ImportError:
                    st.warning("QR code generation requires 'qrcode' library. Install with: pip install qrcode[pil]")
                    st.info("Please use the UPI ID method for payment.")
                except Exception as e:
                    st.error(f"Error generating QR code: {str(e)}")
                    st.info("Please use the UPI ID method for payment.")
            
            # UPI Payment Status
            st.markdown("---")
            st.markdown("#### 🔄 Payment Status")
            
            # Simulate UPI payment verification
            payment_verified = st.checkbox("✅ I have completed the UPI payment", key="upi_verified")
            
            if payment_verified:
                st.success("🎉 Payment verification received! Proceeding with booking...")
            else:
                st.info("Please complete the UPI payment and check the verification box.")
            
            card_number = None
            expiry_date = None
            cvv = None
            cardholder_name = None
        
        # Terms and conditions
        terms_accepted = st.checkbox("I agree to the terms and conditions *")
        
        submitted = st.form_submit_button("Pay Now")
        
        if submitted:
            if payment_method in ["Credit Card", "Debit Card"]:
                if not all([card_number, expiry_date, cvv, cardholder_name]):
                    st.error("Please fill in all card details")
                elif not terms_accepted:
                    st.error("Please accept the terms and conditions")
                else:
                    # Process payment
                    with st.spinner("Processing payment..."):
                        payment_data = {
                            "booking_id": "",  # Will be set after booking creation
                            "amount": booking_data['total_cost'],
                            "payment_method": payment_method,
                            "card_number": card_number,
                            "upi_id": None,
                            "expiry_date": expiry_date,
                            "cvv": cvv
                        }
                        
                        # Create booking first
                        booking_request = {
                            "tool_id": booking_data['tool_id'],
                            "customer_name": booking_data['customer_name'],
                            "phone_number": booking_data['phone_number'],
                            "start_date": booking_data['start_date'],
                            "end_date": booking_data['end_date'],
                            "location": booking_data['location'],
                            "address": booking_data['address'],
                            "payment_method": payment_method,
                            "payment_details": card_number
                        }
                        
                        booking_result = make_api_request("/api/bookings", method="POST", data=booking_request)
                        
                        if booking_result and booking_result.get("success"):
                            booking_id = booking_result['booking']['id']
                            payment_data['booking_id'] = booking_id
                            
                            # Process payment
                            payment_result = make_api_request("/api/payments", method="POST", data=payment_data)
                            
                            if payment_result and payment_result.get("success"):
                                # Send email notification
                                email_result = send_booking_email(booking_result['booking'], payment_result['payment'])
                                
                                st.success("🎉 Payment successful! Your tool has been booked.")
                                st.info(f"Booking ID: {booking_id}")
                                st.info(f"Payment ID: {payment_result['payment']['id']}")
                                
                                if email_result:
                                    st.success("📧 Confirmation email sent to your registered email!")
                                else:
                                    st.warning("📧 Email notification failed, but booking is confirmed.")
                                
                                # Clear session data
                                del st.session_state.booking_data
                                del st.session_state.selected_tool
                                
                                st.markdown("---")
                                if st.button("View Booking Status", key="view_status_card"):
                                    st.session_state.page = "booking_status"
                                    st.session_state.view_booking_id = booking_id
                                    st.rerun()
                            else:
                                st.error("Payment failed. Please try again.")
                        else:
                            st.error("Booking failed. Please try again.")
            elif payment_method == "UPI ID":
                if not upi_id:
                    st.error("Please enter your UPI ID")
                elif not payment_verified:
                    st.error("Please complete the UPI payment and verify it")
                elif not terms_accepted:
                    st.error("Please accept the terms and conditions")
                else:
                        # Process UPI payment
                        with st.spinner("Processing UPI payment..."):
                            payment_data = {
                                "booking_id": "",  # Will be set after booking creation
                                "amount": booking_data['total_cost'],
                                "payment_method": payment_method,
                                "card_number": None,
                                "upi_id": upi_id,
                                "expiry_date": None,
                                "cvv": None
                            }
                        
                        # Create booking first
                        booking_request = {
                            "tool_id": booking_data['tool_id'],
                            "customer_name": booking_data['customer_name'],
                            "phone_number": booking_data['phone_number'],
                            "start_date": booking_data['start_date'],
                            "end_date": booking_data['end_date'],
                            "location": booking_data['location'],
                            "address": booking_data['address'],
                            "payment_method": payment_method,
                            "payment_details": upi_id
                        }
                        
                        booking_result = make_api_request("/api/bookings", method="POST", data=booking_request)
                        
                        if booking_result and booking_result.get("success"):
                            booking_id = booking_result['booking']['id']
                            payment_data['booking_id'] = booking_id
                            
                            # Process payment
                            payment_result = make_api_request("/api/payments", method="POST", data=payment_data)
                            
                            if payment_result and payment_result.get("success"):
                                # Send email notification
                                email_result = send_booking_email(booking_result['booking'], payment_result['payment'])
                                
                                st.success("🎉 Payment successful! Your tool has been booked.")
                                st.info(f"Booking ID: {booking_id}")
                                st.info(f"Payment ID: {payment_result['payment']['id']}")
                                
                                if email_result:
                                    st.success("📧 Confirmation email sent to your registered email!")
                                else:
                                    st.warning("📧 Email notification failed, but booking is confirmed.")
                                
                                # Clear session data
                                del st.session_state.booking_data
                                del st.session_state.selected_tool
                                
                                st.markdown("---")
                                if st.button("View Booking Status", key="view_status_card"):
                                    st.session_state.page = "booking_status"
                                    st.session_state.view_booking_id = booking_id
                                    st.rerun()
                            else:
                                st.error("Payment failed. Please try again.")
                        else:
                            st.error("Booking failed. Please try again.")
    
    if st.button("Back to Booking"):
        st.session_state.page = "book_tool"
        st.rerun()

def my_bookings_page():
    st.title("📋 My Bookings")
    
    if not st.session_state.user:
        st.error("Please login to view your bookings")
        return
    
    # Get user's bookings
    user_email = st.session_state.user.get('email')
    
    # For demo purposes, we'll show all bookings
    # In production, filter by user email
    bookings = make_api_request("/api/bookings")
    
    if bookings and bookings.get("success"):
        user_bookings = bookings["bookings"]
        
        if not user_bookings:
            st.info("You haven't made any bookings yet.")
            st.markdown("---")
            st.markdown("### 🛠️ Ready to book your first tool?")
            if st.button("Browse Available Tools", type="primary"):
                st.session_state.page = "tools"
                st.rerun()
            return
        
        st.success(f"Found {len(user_bookings)} booking(s)!")
        
        # Display bookings
        for booking in user_bookings:
            with st.expander(f"📅 {booking['tool_name']} - {booking['id']}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Booking ID:** {booking['id']}")
                    st.write(f"**Tool:** {booking['tool_name']}")
                    st.write(f"**Customer:** {booking['customer_name']}")
                
                with col2:
                    st.write(f"**Start Date:** {booking['start_date']}")
                    st.write(f"**End Date:** {booking['end_date']}")
                    st.write(f"**Location:** {booking['location']}")
                
                with col3:
                    st.write(f"**Total Cost:** ₹{booking['total_cost']:,}")
                    
                    # Status badge with color
                    status = booking['status']
                    status_colors = {
                        "pending_payment": "🟡",
                        "confirmed": "🔵",
                        "delivered": "🟢",
                        "returned": "⚪"
                    }
                    
                    status_emoji = status_colors.get(status, "⚪")
                    st.write(f"**Status:** {status_emoji} {status.replace('_', ' ').title()}")
                
                st.write(f"**Address:** {booking['address']}")
                
                # Action buttons
                col_btn1, col_btn2, col_btn3 = st.columns(3)
                
                with col_btn1:
                    if st.button(f"📋 View Details", key=f"details_{booking['id']}"):
                        st.session_state.page = "booking_status"
                        st.session_state.view_booking_id = booking['id']
                        st.rerun()
                
                with col_btn2:
                    if booking['status'] == "pending_payment":
                        if st.button(f"💳 Complete Payment", key=f"pay_{booking['id']}"):
                            st.info("Please complete your payment to confirm the booking.")
                    elif booking['status'] == "confirmed":
                        st.info("✅ Payment completed! Awaiting delivery.")
                    elif booking['status'] == "delivered":
                        st.success("🚚 Tool delivered! Enjoy using it.")
                    elif booking['status'] == "returned":
                        st.success("↩️ Tool returned successfully!")
                
                with col_btn3:
                    if booking['status'] in ["confirmed", "delivered"]:
                        if st.button(f"📞 Contact Support", key=f"support_{booking['id']}"):
                            st.info("📞 Contact our support team at: support@agritools.com")
                    else:
                        st.info("📞 Need help? Contact: support@agritools.com")
                
                st.markdown("---")
        
        # Summary statistics
        st.markdown("### 📊 Booking Summary")
        col_sum1, col_sum2, col_sum3, col_sum4 = st.columns(4)
        
        with col_sum1:
            total_bookings = len(user_bookings)
            st.metric("Total Bookings", total_bookings)
        
        with col_sum2:
            confirmed_bookings = len([b for b in user_bookings if b['status'] == 'confirmed'])
            st.metric("Confirmed", confirmed_bookings)
        
        with col_sum3:
            delivered_bookings = len([b for b in user_bookings if b['status'] == 'delivered'])
            st.metric("Delivered", delivered_bookings)
        
        with col_sum4:
            total_spent = sum([b['total_cost'] for b in user_bookings])
            st.metric("Total Spent", f"₹{total_spent:,}")
        
        # Quick actions
        st.markdown("### 🚀 Quick Actions")
        col_action1, col_action2, col_action3 = st.columns(3)
        
        with col_action1:
            if st.button("🛠️ Book Another Tool", type="primary", use_container_width=True):
                st.session_state.page = "tools"
                st.rerun()
        
        with col_action2:
            if st.button("💼 Browse Jobs", use_container_width=True):
                st.session_state.page = "jobs"
                st.rerun()
        
        with col_action3:
            if st.button("📞 Contact Support", use_container_width=True):
                st.info("📞 Support: support@agritools.com\n📧 Email: help@agritools.com")
    
    else:
        st.error("Failed to load bookings. Please try again.")


def booking_status_page():
    st.title("📋 Booking Status")
    
    # Booking ID input
    booking_id = st.text_input("Enter Booking ID", value=st.session_state.get('view_booking_id', ''), placeholder="e.g., BK0001")
    
    if st.button("Check Status") or st.session_state.get('view_booking_id'):
        if booking_id:
            with st.spinner("Fetching booking status..."):
                result = make_api_request(f"/api/bookings/{booking_id}")
            
            if result and result.get("success"):
                booking = result['booking']
                delivery_history = result['delivery_history']
                
                # Display booking details
                st.subheader("📋 Booking Details")
        col1, col2 = st.columns(2)
        
        with col1:
                    st.write(f"**Booking ID:** {booking['id']}")
                    st.write(f"**Tool:** {booking['tool_name']}")
                    st.write(f"**Customer:** {booking['customer_name']}")
                    st.write(f"**Phone:** {booking['phone_number']}")
        
        with col2:
            st.write(f"**Start Date:** {booking['start_date']}")
            st.write(f"**End Date:** {booking['end_date']}")
            st.write(f"**Location:** {booking['location']}")
            st.write(f"**Total Cost:** ₹{booking['total_cost']:,}")
                
        st.write(f"**Address:** {booking['address']}")
                
        # Status badge
        status_color = {
                    "pending_payment": "orange",
                    "confirmed": "blue",
                    "delivered": "green",
                    "returned": "gray"
        }.get(booking['status'], "gray")
        
        st.markdown(f"**Status:** <span style='color: {status_color}'>{booking['status'].replace('_', ' ').title()}</span>", unsafe_allow_html=True)
                
        # Delivery history
        if delivery_history:
            st.subheader("🚚 Delivery History")
            for delivery in delivery_history:
                with st.expander(f"📅 {delivery['status'].title()} - {delivery['updated_at']}"):
                    st.write(f"**Status:** {delivery['status'].title()}")
                    st.write(f"**Updated:** {delivery['updated_at']}")
                    if delivery['notes']:
                        st.write(f"**Notes:** {delivery['notes']}")
            else:
                st.info("No delivery updates yet.")
                
                # Admin section for delivery updates
                if st.session_state.user and st.session_state.user.get('userType') == 'employer':
                    st.markdown("---")
                    st.subheader("🔧 Admin: Update Delivery Status")
                    
                    with st.form("delivery_update_form"):
                        new_status = st.selectbox("New Status", ["delivered", "returned"])
                        notes = st.text_area("Notes (Optional)", placeholder="Add any notes about the delivery")
                        
                        if st.form_submit_button("Update Status"):
                            with st.spinner("Updating delivery status..."):
                                update_data = {
                                    "booking_id": booking_id,
                                    "status": new_status,
                                    "notes": notes if notes else None
                                }
                                
                                update_result = make_api_request("/api/delivery-status", method="POST", data=update_data)
                                
                                if update_result and update_result.get("success"):
                                    st.success(f"Delivery status updated to: {new_status}")
                                    st.rerun()
                                else:
                                    st.error("Failed to update delivery status")
                        else:
                            st.error("Booking not found. Please check your Booking ID.")
        else:
                        st.error("Please enter a Booking ID")
    
    if st.button("Back to Tools"):
        st.session_state.page = "tools"
        st.rerun()
    st.title("📋 My Bookings")
    
    if not st.session_state.user:
        st.error("Please login to view your bookings")
        return
    
    # Get user's bookings
    user_email = st.session_state.user.get('email')
    
    # For demo purposes, we'll show all bookings
    # In production, filter by user email
    bookings = make_api_request("/api/bookings")
    
    if bookings and bookings.get("success"):
        user_bookings = bookings["bookings"]
        
        if not user_bookings:
            st.info("You haven't made any bookings yet.")
            st.markdown("---")
            st.markdown("### 🛠️ Ready to book your first tool?")
            if st.button("Browse Available Tools", type="primary"):
                st.session_state.page = "tools"
                st.rerun()
            return
        
        st.success(f"Found {len(user_bookings)} booking(s)!")
        
        # Display bookings
        for booking in user_bookings:
            with st.expander(f"📅 {booking['tool_name']} - {booking['id']}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Booking ID:** {booking['id']}")
                    st.write(f"**Tool:** {booking['tool_name']}")
                    st.write(f"**Customer:** {booking['customer_name']}")
                
                with col2:
                    st.write(f"**Start Date:** {booking['start_date']}")
                    st.write(f"**End Date:** {booking['end_date']}")
                    st.write(f"**Location:** {booking['location']}")
                
                with col3:
                    st.write(f"**Total Cost:** ₹{booking['total_cost']:,}")
                    
                    # Status badge with color
                    status = booking['status']
                    status_colors = {
                        "pending_payment": "🟡",
                        "confirmed": "🔵",
                        "delivered": "🟢",
                        "returned": "⚪"
                    }
                    
                    status_emoji = status_colors.get(status, "⚪")
                    st.write(f"**Status:** {status_emoji} {status.replace('_', ' ').title()}")
                
                st.write(f"**Address:** {booking['address']}")
                
                # Action buttons
                col_btn1, col_btn2, col_btn3 = st.columns(3)
                
                with col_btn1:
                    if st.button(f"📋 View Details", key=f"details_{booking['id']}"):
                        st.session_state.page = "booking_status"
                        st.session_state.view_booking_id = booking['id']
                        st.rerun()
                
                with col_btn2:
                    if booking['status'] == "pending_payment":
                        if st.button(f"💳 Complete Payment", key=f"pay_{booking['id']}"):
                            st.info("Please complete your payment to confirm the booking.")
                    elif booking['status'] == "confirmed":
                        st.info("✅ Payment completed! Awaiting delivery.")
                    elif booking['status'] == "delivered":
                        st.success("🚚 Tool delivered! Enjoy using it.")
                    elif booking['status'] == "returned":
                        st.success("↩️ Tool returned successfully!")
                
                with col_btn3:
                    if booking['status'] in ["confirmed", "delivered"]:
                        if st.button(f"📞 Contact Support", key=f"support_{booking['id']}"):
                            st.info("📞 Contact our support team at: support@agritools.com")
                    else:
                        st.info("📞 Need help? Contact: support@agritools.com")
                
                st.markdown("---")
        
        # Summary statistics
        st.markdown("### 📊 Booking Summary")
        col_sum1, col_sum2, col_sum3, col_sum4 = st.columns(4)
        
        with col_sum1:
            total_bookings = len(user_bookings)
            st.metric("Total Bookings", total_bookings)
        
        with col_sum2:
            confirmed_bookings = len([b for b in user_bookings if b['status'] == 'confirmed'])
            st.metric("Confirmed", confirmed_bookings)
        
        with col_sum3:
            delivered_bookings = len([b for b in user_bookings if b['status'] == 'delivered'])
            st.metric("Delivered", delivered_bookings)
        
        with col_sum4:
            total_spent = sum([b['total_cost'] for b in user_bookings])
            st.metric("Total Spent", f"₹{total_spent:,}")
        
        # Quick actions
        st.markdown("### 🚀 Quick Actions")
        col_action1, col_action2, col_action3 = st.columns(3)
        
        with col_action1:
            if st.button("🛠️ Book Another Tool", type="primary", use_container_width=True):
                st.session_state.page = "tools"
                st.rerun()
        
        with col_action2:
            if st.button("💼 Browse Jobs", use_container_width=True):
                st.session_state.page = "jobs"
                st.rerun()
        
        with col_action3:
            if st.button("📞 Contact Support", use_container_width=True):
                st.info("📞 Support: support@agritools.com\n📧 Email: help@agritools.com")
    
    else:
        st.error("Failed to load bookings. Please try again.")

def booking_status_page():
    st.title("📋 Booking Status")
    
    # Booking ID input
    booking_id = st.text_input("Enter Booking ID", value=st.session_state.get('view_booking_id', ''), placeholder="e.g., BK0001")
    
    if st.button("Check Status") or st.session_state.get('view_booking_id'):
        if booking_id:
            with st.spinner("Fetching booking status..."):
                result = make_api_request(f"/api/bookings/{booking_id}")
            
            if result and result.get("success"):
                booking = result['booking']
                delivery_history = result['delivery_history']
                
                # Display booking details
                st.subheader("📋 Booking Details")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Booking ID:** {booking['id']}")
                    st.write(f"**Tool:** {booking['tool_name']}")
                    st.write(f"**Customer:** {booking['customer_name']}")
                    st.write(f"**Phone:** {booking['phone_number']}")
                
                with col2:
                    st.write(f"**Start Date:** {booking['start_date']}")
                    st.write(f"**End Date:** {booking['end_date']}")
                    st.write(f"**Location:** {booking['location']}")
                    st.write(f"**Total Cost:** ₹{booking['total_cost']:,}")
                
                st.write(f"**Address:** {booking['address']}")
                
                # Status badge
                status_color = {
                    "pending_payment": "orange",
                    "confirmed": "blue",
                    "delivered": "green",
                    "returned": "gray"
                }.get(booking['status'], "gray")
                
                st.markdown(f"**Status:** <span style='color: {status_color}'>{booking['status'].replace('_', ' ').title()}</span>", unsafe_allow_html=True)
                
                # Delivery history
                if delivery_history:
                    st.subheader("🚚 Delivery History")
                    for delivery in delivery_history:
                        with st.expander(f"📅 {delivery['status'].title()} - {delivery['updated_at']}"):
                            st.write(f"**Status:** {delivery['status'].title()}")
                            st.write(f"**Updated:** {delivery['updated_at']}")
                            if delivery['notes']:
                                st.write(f"**Notes:** {delivery['notes']}")
                else:
                    st.info("No delivery updates yet.")
                
                # Admin section for delivery updates
                if st.session_state.user and st.session_state.user.get('userType') == 'employer':
                    st.markdown("---")
                    st.subheader("🔧 Admin: Update Delivery Status")
                    
                    with st.form("delivery_update_form"):
                        new_status = st.selectbox("New Status", ["delivered", "returned"])
                        notes = st.text_area("Notes (Optional)", placeholder="Add any notes about the delivery")
                        
                        if st.form_submit_button("Update Status"):
                            with st.spinner("Updating delivery status..."):
                                update_data = {
                                    "booking_id": booking_id,
                                    "status": new_status,
                                    "notes": notes if notes else None
                                }
                                
                                update_result = make_api_request("/api/delivery-status", method="POST", data=update_data)
                                
                                if update_result and update_result.get("success"):
                                    st.success(f"Delivery status updated to: {new_status}")
                                    st.rerun()
                                else:
                                    st.error("Failed to update delivery status")
            else:
                st.error("Booking not found. Please check your Booking ID.")
        else:
            st.error("Please enter a Booking ID")
    
    if st.button("Back to Tools"):
        st.session_state.page = "tools"
        st.rerun()


def main():
    # Initialize session state
    if 'page' not in st.session_state:
        st.session_state.page = "home"
    
    # Sidebar navigation
    st.sidebar.title("🌱 AgriTools")
    
    if st.session_state.user:
        st.sidebar.write(f"Welcome, {st.session_state.user['firstName']}!")
        st.sidebar.write(f"User Type: {st.session_state.user['userType']}")
        
        if st.sidebar.button("🏠 Home"):
            st.session_state.page = "home"
        if st.sidebar.button("💼 Job Corner"):
            st.session_state.page = "jobs"
        if st.sidebar.button("🛠️ Available Tools"):
            st.session_state.page = "tools"
        if st.sidebar.button("📋 My Bookings"):
            st.session_state.page = "my_bookings"
        if st.session_state.user.get('userType') == 'owner':
            if st.sidebar.button("📝 Post Job"):
                st.session_state.page = "post_job"
        if st.sidebar.button("🚪 Logout"):
            logout_user()
            st.session_state.page = "home"
    else:
        if st.sidebar.button("🚀 Get Started"):
            st.session_state.page = "register"
        if st.sidebar.button("🔐 Login"):
            st.session_state.page = "login"
        if st.sidebar.button("💼 Job Corner"):
            st.session_state.page = "jobs"
        if st.sidebar.button("🛠️ Available Tools"):
            st.session_state.page = "tools"
        if st.sidebar.button("📋 My Bookings"):
            if st.session_state.user:
                st.session_state.page = "my_bookings"
            else:
                st.session_state.page = "login"
                st.info("Please login to view your bookings")
    
    # Page routing
    if st.session_state.page == "home":
        home_page()
    elif st.session_state.page == "jobs":
        jobs_page()
    elif st.session_state.page == "tools":
        tools_page()
    elif st.session_state.page == "my_bookings":
        my_bookings_page()
    elif st.session_state.page == "book_tool":
        book_tool_page()
    elif st.session_state.page == "payment":
        payment_page()
    elif st.session_state.page == "booking_status":
        booking_status_page()
    elif st.session_state.page == "post_job":
        post_job_page()
    elif st.session_state.page in ["login", "register", "forgot_password", "reset_password"]:
        auth_page()

# ============================================================================
# STARTUP FUNCTION
# ============================================================================

def start_backend():
    """Start the backend server in a separate thread"""
    print("🚀 Starting Backend API Server...")
    print("   URL: http://localhost:5000")
    
    def run_server():
        uvicorn.run(app, host="127.0.0.1", port=5000, log_level="info")
    
    server_thread = threading.Thread(target=run_server, daemon=True)
    server_thread.start()
    time.sleep(3)
    print("✅ Backend started successfully!")

def start_frontend():
    """Start the frontend Streamlit app"""
    print("🌐 Starting Frontend Website...")
    print("   URL: http://localhost:8501")
    
    try:
        import subprocess
        frontend_process = subprocess.Popen(
            [sys.executable, "-m", "streamlit", "run", __file__, "--server.port", "8501", "--server.headless", "true"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0
        )
        
        # Wait for frontend to start with better detection
        max_wait = 15  # Maximum wait time in seconds
        wait_interval = 1  # Check every second
        
        for i in range(max_wait):
            time.sleep(wait_interval)
            if frontend_process.poll() is not None:
                # Process has terminated
                stdout, stderr = frontend_process.communicate()
                print(f"❌ Frontend failed to start!")
                print(f"Error output: {stderr.decode() if stderr else 'No error output'}")
                return None
            
            # Try to check if port is available (simple check)
            try:
                import socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex(('localhost', 8501))
                sock.close()
                if result == 0:
                    print("✅ Frontend started successfully!")
                    return frontend_process
            except:
                pass  # Continue waiting
        
        # If we get here, frontend might be starting but we can't verify
        print("⚠️  Frontend appears to be starting (timeout reached)")
        return frontend_process
        
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")
        return None

if __name__ == "__main__":
    # Check if this is being run by streamlit or as main script
    if "streamlit" in sys.modules:
        # Running in streamlit - show frontend
        main()
    else:
        # Running as main script - start both services
        print("🌱 AgriTools Platform - Starting Services...")
        print("=" * 50)
        
        # Start backend
        start_backend()
        
        # Start frontend
        frontend_process = start_frontend()
        
        if frontend_process:
            print("\n🎉 AgriTools Platform is now running!")
            print("📱 Frontend Website: http://localhost:8501")
            print("🔧 Backend API: http://localhost:5000")
            
            # Try to open browser
            try:
                webbrowser.open("http://localhost:8501")
            except:
                pass
            
            print("\n⚠️  Keep this terminal open. Press Ctrl+C to stop.")
            
            try:
                # Keep the main process alive while monitoring frontend
                while frontend_process.poll() is None:
                    time.sleep(1)
                print("❌ Frontend stopped unexpectedly!")
            except KeyboardInterrupt:
                print("\n🛑 Stopping services...")
                if frontend_process:
                    frontend_process.terminate()
                print("✅ All services stopped")
        else:
            print("❌ Failed to start frontend. Please check the logs above.")
