from fastapi import FastAPI, APIRouter, HTTPException, Depends, status, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime, timedelta
from passlib.context import CryptContext
from jose import JWTError, jwt
from bson import ObjectId
import pandas as pd
import io

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.environ.get('SECRET_KEY', 'trendy-vastu-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

security = HTTPBearer()

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ==================== MODELS ====================

# User Models
class User(BaseModel):
    id: Optional[str] = None
    username: str
    name: str
    role: str
    phone: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserInDB(User):
    password_hash: str

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: User

# Lead Models
class Lead(BaseModel):
    id: Optional[str] = None
    name: str
    phone: str
    budget: float
    location: str
    property_type: str
    source: str
    status: str = "new"
    notes: Optional[str] = None
    follow_up_date: Optional[datetime] = None
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class LeadCreate(BaseModel):
    name: str
    phone: str
    budget: float
    location: str
    property_type: str
    source: str
    status: str = "new"
    notes: Optional[str] = None
    follow_up_date: Optional[datetime] = None

class LeadUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    budget: Optional[float] = None
    location: Optional[str] = None
    property_type: Optional[str] = None
    source: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[datetime] = None

# Property Models
class Property(BaseModel):
    id: Optional[str] = None
    name: str
    location: str
    price: float
    area: float  # in sq ft
    property_type: str  # "flat", "villa", "plot"
    bhk: Optional[str] = None  # "1BHK", "2BHK", "3BHK", etc
    description: Optional[str] = None
    amenities: Optional[List[str]] = []
    photos: Optional[List[str]] = []  # base64 encoded
    status: str = "available"  # "available", "booked", "sold"
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class PropertyCreate(BaseModel):
    name: str
    location: str
    price: float
    area: float
    property_type: str
    bhk: Optional[str] = None
    description: Optional[str] = None
    amenities: Optional[List[str]] = []
    photos: Optional[List[str]] = []
    status: str = "available"

class PropertyUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    price: Optional[float] = None
    area: Optional[float] = None
    property_type: Optional[str] = None
    bhk: Optional[str] = None
    description: Optional[str] = None
    amenities: Optional[List[str]] = None
    photos: Optional[List[str]] = None
    status: Optional[str] = None

# Site Visit Models
class SiteVisit(BaseModel):
    id: Optional[str] = None
    lead_id: str
    property_id: str
    scheduled_date: datetime
    status: str = "scheduled"  # "scheduled", "completed", "cancelled"
    feedback: Optional[str] = None
    interested: Optional[bool] = None
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class SiteVisitCreate(BaseModel):
    lead_id: str
    property_id: str
    scheduled_date: datetime
    status: str = "scheduled"

class SiteVisitUpdate(BaseModel):
    scheduled_date: Optional[datetime] = None
    status: Optional[str] = None
    feedback: Optional[str] = None
    interested: Optional[bool] = None

# Booking Models
class Booking(BaseModel):
    id: Optional[str] = None
    lead_id: str
    property_id: str
    booking_amount: float
    total_amount: float
    pending_amount: float
    payment_mode: str  # "cash", "cheque", "bank_transfer", "upi"
    booking_date: datetime
    agent_commission_percent: float = 2.0
    agent_commission_amount: float = 0.0
    documents: Optional[List[str]] = []  # base64 encoded
    status: str = "booked"  # "booked", "completed", "cancelled"
    notes: Optional[str] = None
    created_by: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class BookingCreate(BaseModel):
    lead_id: str
    property_id: str
    booking_amount: float
    total_amount: float
    payment_mode: str
    booking_date: datetime
    agent_commission_percent: float = 2.0
    documents: Optional[List[str]] = []
    notes: Optional[str] = None

class BookingUpdate(BaseModel):
    booking_amount: Optional[float] = None
    total_amount: Optional[float] = None
    payment_mode: Optional[str] = None
    booking_date: Optional[datetime] = None
    agent_commission_percent: Optional[float] = None
    documents: Optional[List[str]] = None
    status: Optional[str] = None
    notes: Optional[str] = None

# Dashboard Models
class DashboardStats(BaseModel):
    new_leads_today: int
    follow_ups_today: int
    site_visits_today: int
    active_deals: int
    closed_deals_month: int
    properties_available: int
    total_bookings_month: int
    commission_earned_month: float

# ==================== HELPER FUNCTIONS ====================

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = await db.users.find_one({"username": username})
    if user is None:
        raise credentials_exception
    
    user["id"] = str(user["_id"])
    return User(**user)

def serialize_doc(doc):
    """Convert MongoDB document to JSON-serializable format"""
    if doc:
        doc["id"] = str(doc["_id"])
        del doc["_id"]
        if "password_hash" in doc:
            del doc["password_hash"]
    return doc

# ==================== AUTH ENDPOINTS ====================

@api_router.post("/auth/login", response_model=LoginResponse)
async def login(login_data: LoginRequest):
    user = await db.users.find_one({"username": login_data.username})
    if not user or not verify_password(login_data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    
    user_data = serialize_doc(user)
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=User(**user_data)
    )

@api_router.get("/auth/me", response_model=User)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

# ==================== LEAD ENDPOINTS ====================

@api_router.post("/leads", response_model=Lead)
async def create_lead(lead_data: LeadCreate, current_user: User = Depends(get_current_user)):
    lead_dict = lead_data.dict()
    lead_dict["created_by"] = current_user.id
    lead_dict["created_at"] = datetime.utcnow()
    lead_dict["updated_at"] = datetime.utcnow()
    
    result = await db.leads.insert_one(lead_dict)
    lead_dict["id"] = str(result.inserted_id)
    
    return Lead(**lead_dict)

@api_router.get("/leads", response_model=List[Lead])
async def get_leads(
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {}
    
    if current_user.role == "agent":
        query["created_by"] = current_user.id
    
    if status:
        query["status"] = status
    
    leads = await db.leads.find(query).sort("created_at", -1).to_list(1000)
    
    for lead in leads:
        lead["id"] = str(lead["_id"])
        del lead["_id"]
    
    return [Lead(**lead) for lead in leads]

@api_router.get("/leads/{lead_id}", response_model=Lead)
async def get_lead(lead_id: str, current_user: User = Depends(get_current_user)):
    try:
        lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    except:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    if current_user.role == "agent" and lead["created_by"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this lead")
    
    lead["id"] = str(lead["_id"])
    del lead["_id"]
    
    return Lead(**lead)

@api_router.put("/leads/{lead_id}", response_model=Lead)
async def update_lead(
    lead_id: str,
    lead_data: LeadUpdate,
    current_user: User = Depends(get_current_user)
):
    try:
        lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    except:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    if current_user.role == "agent" and lead["created_by"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this lead")
    
    update_dict = {k: v for k, v in lead_data.dict().items() if v is not None}
    update_dict["updated_at"] = datetime.utcnow()
    
    await db.leads.update_one({"_id": ObjectId(lead_id)}, {"$set": update_dict})
    
    updated_lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    updated_lead["id"] = str(updated_lead["_id"])
    del updated_lead["_id"]
    
    return Lead(**updated_lead)

# ==================== PROPERTY ENDPOINTS ====================

@api_router.post("/properties", response_model=Property)
async def create_property(property_data: PropertyCreate, current_user: User = Depends(get_current_user)):
    property_dict = property_data.dict()
    property_dict["created_by"] = current_user.id
    property_dict["created_at"] = datetime.utcnow()
    property_dict["updated_at"] = datetime.utcnow()
    
    result = await db.properties.insert_one(property_dict)
    property_dict["id"] = str(result.inserted_id)
    
    return Property(**property_dict)

@api_router.get("/properties", response_model=List[Property])
async def get_properties(
    status: Optional[str] = None,
    property_type: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    location: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {}
    
    if status:
        query["status"] = status
    if property_type:
        query["property_type"] = property_type
    if min_price is not None:
        query.setdefault("price", {})["$gte"] = min_price
    if max_price is not None:
        query.setdefault("price", {})["$lte"] = max_price
    if location:
        query["location"] = {"$regex": location, "$options": "i"}
    
    properties = await db.properties.find(query).sort("created_at", -1).to_list(1000)
    
    for prop in properties:
        prop["id"] = str(prop["_id"])
        del prop["_id"]
    
    return [Property(**prop) for prop in properties]

@api_router.get("/properties/{property_id}", response_model=Property)
async def get_property(property_id: str, current_user: User = Depends(get_current_user)):
    try:
        prop = await db.properties.find_one({"_id": ObjectId(property_id)})
    except:
        raise HTTPException(status_code=404, detail="Property not found")
    
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    prop["id"] = str(prop["_id"])
    del prop["_id"]
    
    return Property(**prop)

@api_router.put("/properties/{property_id}", response_model=Property)
async def update_property(
    property_id: str,
    property_data: PropertyUpdate,
    current_user: User = Depends(get_current_user)
):
    try:
        prop = await db.properties.find_one({"_id": ObjectId(property_id)})
    except:
        raise HTTPException(status_code=404, detail="Property not found")
    
    if not prop:
        raise HTTPException(status_code=404, detail="Property not found")
    
    update_dict = {k: v for k, v in property_data.dict().items() if v is not None}
    update_dict["updated_at"] = datetime.utcnow()
    
    await db.properties.update_one({"_id": ObjectId(property_id)}, {"$set": update_dict})
    
    updated_prop = await db.properties.find_one({"_id": ObjectId(property_id)})
    updated_prop["id"] = str(updated_prop["_id"])
    del updated_prop["_id"]
    
    return Property(**updated_prop)

@api_router.delete("/properties/{property_id}")
async def delete_property(property_id: str, current_user: User = Depends(get_current_user)):
    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Only managers can delete properties")
    
    try:
        result = await db.properties.delete_one({"_id": ObjectId(property_id)})
    except:
        raise HTTPException(status_code=404, detail="Property not found")
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Property not found")
    
    return {"message": "Property deleted successfully"}

# ==================== SITE VISIT ENDPOINTS ====================

@api_router.post("/site-visits", response_model=SiteVisit)
async def create_site_visit(visit_data: SiteVisitCreate, current_user: User = Depends(get_current_user)):
    visit_dict = visit_data.dict()
    visit_dict["created_by"] = current_user.id
    visit_dict["created_at"] = datetime.utcnow()
    visit_dict["updated_at"] = datetime.utcnow()
    
    result = await db.site_visits.insert_one(visit_dict)
    visit_dict["id"] = str(result.inserted_id)
    
    return SiteVisit(**visit_dict)

@api_router.get("/site-visits", response_model=List[SiteVisit])
async def get_site_visits(
    lead_id: Optional[str] = None,
    property_id: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {}
    
    if current_user.role == "agent":
        query["created_by"] = current_user.id
    
    if lead_id:
        query["lead_id"] = lead_id
    if property_id:
        query["property_id"] = property_id
    if status:
        query["status"] = status
    
    visits = await db.site_visits.find(query).sort("scheduled_date", -1).to_list(1000)
    
    for visit in visits:
        visit["id"] = str(visit["_id"])
        del visit["_id"]
    
    return [SiteVisit(**visit) for visit in visits]

@api_router.get("/site-visits/{visit_id}", response_model=SiteVisit)
async def get_site_visit(visit_id: str, current_user: User = Depends(get_current_user)):
    try:
        visit = await db.site_visits.find_one({"_id": ObjectId(visit_id)})
    except:
        raise HTTPException(status_code=404, detail="Site visit not found")
    
    if not visit:
        raise HTTPException(status_code=404, detail="Site visit not found")
    
    if current_user.role == "agent" and visit["created_by"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    visit["id"] = str(visit["_id"])
    del visit["_id"]
    
    return SiteVisit(**visit)

@api_router.put("/site-visits/{visit_id}", response_model=SiteVisit)
async def update_site_visit(
    visit_id: str,
    visit_data: SiteVisitUpdate,
    current_user: User = Depends(get_current_user)
):
    try:
        visit = await db.site_visits.find_one({"_id": ObjectId(visit_id)})
    except:
        raise HTTPException(status_code=404, detail="Site visit not found")
    
    if not visit:
        raise HTTPException(status_code=404, detail="Site visit not found")
    
    if current_user.role == "agent" and visit["created_by"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    update_dict = {k: v for k, v in visit_data.dict().items() if v is not None}
    update_dict["updated_at"] = datetime.utcnow()
    
    await db.site_visits.update_one({"_id": ObjectId(visit_id)}, {"$set": update_dict})
    
    updated_visit = await db.site_visits.find_one({"_id": ObjectId(visit_id)})
    updated_visit["id"] = str(updated_visit["_id"])
    del updated_visit["_id"]
    
    return SiteVisit(**updated_visit)

# ==================== BOOKING ENDPOINTS ====================

@api_router.post("/bookings", response_model=Booking)
async def create_booking(booking_data: BookingCreate, current_user: User = Depends(get_current_user)):
    booking_dict = booking_data.dict()
    booking_dict["created_by"] = current_user.id
    booking_dict["created_at"] = datetime.utcnow()
    booking_dict["updated_at"] = datetime.utcnow()
    
    # Calculate derived fields
    booking_dict["pending_amount"] = booking_dict["total_amount"] - booking_dict["booking_amount"]
    booking_dict["agent_commission_amount"] = (
        booking_dict["total_amount"] * booking_dict["agent_commission_percent"] / 100
    )
    
    result = await db.bookings.insert_one(booking_dict)
    booking_dict["id"] = str(result.inserted_id)
    
    # Update property status to booked
    await db.properties.update_one(
        {"_id": ObjectId(booking_dict["property_id"])},
        {"$set": {"status": "booked", "updated_at": datetime.utcnow()}}
    )
    
    # Update lead status to booked
    await db.leads.update_one(
        {"_id": ObjectId(booking_dict["lead_id"])},
        {"$set": {"status": "booked", "updated_at": datetime.utcnow()}}
    )
    
    return Booking(**booking_dict)

@api_router.get("/bookings", response_model=List[Booking])
async def get_bookings(
    lead_id: Optional[str] = None,
    property_id: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    query = {}
    
    if current_user.role == "agent":
        query["created_by"] = current_user.id
    
    if lead_id:
        query["lead_id"] = lead_id
    if property_id:
        query["property_id"] = property_id
    if status:
        query["status"] = status
    
    bookings = await db.bookings.find(query).sort("booking_date", -1).to_list(1000)
    
    for booking in bookings:
        booking["id"] = str(booking["_id"])
        del booking["_id"]
    
    return [Booking(**booking) for booking in bookings]

@api_router.get("/bookings/{booking_id}", response_model=Booking)
async def get_booking(booking_id: str, current_user: User = Depends(get_current_user)):
    try:
        booking = await db.bookings.find_one({"_id": ObjectId(booking_id)})
    except:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if current_user.role == "agent" and booking["created_by"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    booking["id"] = str(booking["_id"])
    del booking["_id"]
    
    return Booking(**booking)

@api_router.put("/bookings/{booking_id}", response_model=Booking)
async def update_booking(
    booking_id: str,
    booking_data: BookingUpdate,
    current_user: User = Depends(get_current_user)
):
    try:
        booking = await db.bookings.find_one({"_id": ObjectId(booking_id)})
    except:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    
    if current_user.role == "agent" and booking["created_by"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    update_dict = {k: v for k, v in booking_data.dict().items() if v is not None}
    update_dict["updated_at"] = datetime.utcnow()
    
    # Recalculate if amounts changed
    if "total_amount" in update_dict or "booking_amount" in update_dict:
        total = update_dict.get("total_amount", booking["total_amount"])
        booked = update_dict.get("booking_amount", booking["booking_amount"])
        update_dict["pending_amount"] = total - booked
        
        commission_percent = update_dict.get("agent_commission_percent", booking["agent_commission_percent"])
        update_dict["agent_commission_amount"] = total * commission_percent / 100
    
    await db.bookings.update_one({"_id": ObjectId(booking_id)}, {"$set": update_dict})
    
    # Update property status if booking completed
    if update_dict.get("status") == "completed":
        await db.properties.update_one(
            {"_id": ObjectId(booking["property_id"])},
            {"$set": {"status": "sold", "updated_at": datetime.utcnow()}}
        )
        await db.leads.update_one(
            {"_id": ObjectId(booking["lead_id"])},
            {"$set": {"status": "closed", "updated_at": datetime.utcnow()}}
        )
    
    updated_booking = await db.bookings.find_one({"_id": ObjectId(booking_id)})
    updated_booking["id"] = str(updated_booking["_id"])
    del updated_booking["_id"]
    
    return Booking(**updated_booking)

# ==================== DASHBOARD ENDPOINTS ====================

@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(current_user: User = Depends(get_current_user)):
    query = {}
    if current_user.role == "agent":
        query["created_by"] = current_user.id
    
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    month_start = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    
    # New leads today
    new_leads_today = await db.leads.count_documents({
        **query,
        "created_at": {"$gte": today_start, "$lt": today_end}
    })
    
    # Follow-ups due today
    follow_ups_today = await db.leads.count_documents({
        **query,
        "follow_up_date": {"$gte": today_start, "$lt": today_end}
    })
    
    # Site visits today
    site_visits_today = await db.site_visits.count_documents({
        **query,
        "scheduled_date": {"$gte": today_start, "$lt": today_end},
        "status": {"$ne": "cancelled"}
    })
    
    # Active deals
    active_deals = await db.leads.count_documents({
        **query,
        "status": {"$in": ["contacted", "site_visit_done", "negotiation"]}
    })
    
    # Closed deals this month
    closed_deals_month = await db.leads.count_documents({
        **query,
        "status": "closed",
        "updated_at": {"$gte": month_start}
    })
    
    # Properties available
    prop_query = {} if current_user.role == "manager" else query
    properties_available = await db.properties.count_documents({
        **prop_query,
        "status": "available"
    })
    
    # Total bookings this month
    total_bookings_month = await db.bookings.count_documents({
        **query,
        "booking_date": {"$gte": month_start}
    })
    
    # Commission earned this month
    bookings = await db.bookings.find({
        **query,
        "booking_date": {"$gte": month_start}
    }).to_list(1000)
    
    commission_earned_month = sum(b.get("agent_commission_amount", 0) for b in bookings)
    
    return DashboardStats(
        new_leads_today=new_leads_today,
        follow_ups_today=follow_ups_today,
        site_visits_today=site_visits_today,
        active_deals=active_deals,
        closed_deals_month=closed_deals_month,
        properties_available=properties_available,
        total_bookings_month=total_bookings_month,
        commission_earned_month=commission_earned_month
    )

# ==================== SEED DATA ENDPOINT ====================

@api_router.post("/seed-phase2-data")
async def seed_phase2_data():
    # Check if already seeded
    prop_count = await db.properties.count_documents({})
    if prop_count > 0:
        return {"message": "Phase 2 data already seeded"}
    
    # Get existing users
    users = await db.users.find().to_list(10)
    user_ids = [str(u["_id"]) for u in users]
    
    if len(user_ids) < 2:
        return {"error": "Please seed Phase 1 data first (users and leads)"}
    
    # Create properties
    properties = [
        {
            "name": "Greenview Apartments",
            "location": "Whitefield",
            "price": 6500000,
            "area": 1200,
            "property_type": "flat",
            "bhk": "2BHK",
            "description": "Modern 2BHK apartment with all amenities",
            "amenities": ["Gym", "Swimming Pool", "Parking", "Security"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[0],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Skyline Residency",
            "location": "Koramangala",
            "price": 8500000,
            "area": 1500,
            "property_type": "flat",
            "bhk": "3BHK",
            "description": "Luxury 3BHK with city view",
            "amenities": ["Club House", "Gym", "Garden", "Play Area"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[0],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Villa Paradise",
            "location": "HSR Layout",
            "price": 15000000,
            "area": 3000,
            "property_type": "villa",
            "bhk": "4BHK",
            "description": "Spacious independent villa with garden",
            "amenities": ["Private Garden", "Parking", "Terrace", "Modular Kitchen"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Plot Near ITPL",
            "location": "Marathahalli",
            "price": 3500000,
            "area": 1200,
            "property_type": "plot",
            "bhk": None,
            "description": "DTCP approved plot near IT corridor",
            "amenities": ["Gated Community", "Water Supply", "Electricity"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[0],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Elite Towers",
            "location": "Indiranagar",
            "price": 7000000,
            "area": 1350,
            "property_type": "flat",
            "bhk": "2BHK",
            "description": "Premium apartment in prime location",
            "amenities": ["Gym", "Swimming Pool", "Power Backup", "Elevator"],
            "photos": [],
            "status": "booked",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Garden View Villa",
            "location": "JP Nagar",
            "price": 18000000,
            "area": 3500,
            "property_type": "villa",
            "bhk": "5BHK",
            "description": "Luxury villa with landscaped garden",
            "amenities": ["Private Garden", "Pool", "Gym", "Smart Home"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    
    prop_results = await db.properties.insert_many(properties)
    prop_ids = [str(id) for id in prop_results.inserted_ids]
    
    # Get existing leads
    leads = await db.leads.find().to_list(20)
    lead_ids = [str(l["_id"]) for l in leads[:6]]
    
    # Create site visits
    site_visits = [
        {
            "lead_id": lead_ids[0],
            "property_id": prop_ids[0],
            "scheduled_date": datetime.utcnow() + timedelta(days=1, hours=10),
            "status": "scheduled",
            "feedback": None,
            "interested": None,
            "created_by": user_ids[0],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "lead_id": lead_ids[1],
            "property_id": prop_ids[1],
            "scheduled_date": datetime.utcnow() + timedelta(hours=2),
            "status": "scheduled",
            "feedback": None,
            "interested": None,
            "created_by": user_ids[0],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "lead_id": lead_ids[2],
            "property_id": prop_ids[2],
            "scheduled_date": datetime.utcnow() - timedelta(days=2),
            "status": "completed",
            "feedback": "Client liked the property, ready to proceed",
            "interested": True,
            "created_by": user_ids[0],
            "created_at": datetime.utcnow() - timedelta(days=3),
            "updated_at": datetime.utcnow()
        }
    ]
    
    await db.site_visits.insert_many(site_visits)
    
    # Create bookings
    bookings = [
        {
            "lead_id": lead_ids[3],
            "property_id": prop_ids[4],
            "booking_amount": 700000,
            "total_amount": 7000000,
            "pending_amount": 6300000,
            "payment_mode": "bank_transfer",
            "booking_date": datetime.utcnow() - timedelta(days=5),
            "agent_commission_percent": 2.0,
            "agent_commission_amount": 140000,
            "documents": [],
            "status": "booked",
            "notes": "Token amount received",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=5),
            "updated_at": datetime.utcnow()
        }
    ]
    
    await db.bookings.insert_many(bookings)
    
    return {
        "message": "Phase 2 data seeded successfully",
        "properties": len(properties),
        "site_visits": len(site_visits),
        "bookings": len(bookings)
    }

# ==================== ADVANCED PROPERTY SEARCH ====================

@api_router.get("/properties/search/advanced", response_model=List[Property])
async def advanced_property_search(
    property_type: Optional[str] = None,
    bhk: Optional[str] = None,
    location: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user)
):
    """
    Advanced search for properties with multiple filters
    Agents can use this to quickly find properties matching customer requirements
    """
    query = {}
    
    if property_type:
        query["property_type"] = property_type
    
    if bhk:
        query["bhk"] = bhk
    
    if location:
        # Case-insensitive search for location
        query["location"] = {"$regex": location, "$options": "i"}
    
    if min_price is not None or max_price is not None:
        query["price"] = {}
        if min_price is not None:
            query["price"]["$gte"] = min_price
        if max_price is not None:
            query["price"]["$lte"] = max_price
    
    if status:
        query["status"] = status
    else:
        # By default, only show available properties
        query["status"] = "available"
    
    properties = await db.properties.find(query).sort("price", 1).to_list(1000)
    
    for prop in properties:
        prop["id"] = str(prop["_id"])
        del prop["_id"]
    
    return [Property(**prop) for prop in properties]

# ==================== EXCEL IMPORT FOR LEADS ====================

@api_router.post("/leads/import-excel")
async def import_leads_from_excel(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Import leads from Excel file
    Expected columns: Name, Phone, Budget, Location, Property Type, Source, Status, Notes, Follow Up Date
    """
    
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="File must be Excel format (.xlsx or .xls)")
    
    try:
        # Read Excel file
        contents = await file.read()
        df = pd.read_excel(io.BytesIO(contents))
        
        # Validate required columns
        required_columns = ['Name', 'Phone', 'Budget', 'Location', 'Property Type', 'Source']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise HTTPException(
                status_code=400,
                detail=f"Missing required columns: {', '.join(missing_columns)}"
            )
        
        # Process each row
        leads_created = 0
        errors = []
        
        for index, row in df.iterrows():
            try:
                # Prepare lead data
                lead_data = {
                    "name": str(row['Name']).strip(),
                    "phone": str(row['Phone']).strip(),
                    "budget": float(row['Budget']),
                    "location": str(row['Location']).strip(),
                    "property_type": str(row['Property Type']).strip().lower(),
                    "source": str(row['Source']).strip().lower(),
                    "status": str(row.get('Status', 'new')).strip().lower() if pd.notna(row.get('Status')) else 'new',
                    "notes": str(row.get('Notes', '')).strip() if pd.notna(row.get('Notes')) else None,
                    "follow_up_date": None,
                    "created_by": current_user.id,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                }
                
                # Parse follow-up date if provided
                if 'Follow Up Date' in df.columns and pd.notna(row.get('Follow Up Date')):
                    try:
                        follow_up = pd.to_datetime(row['Follow Up Date'])
                        lead_data["follow_up_date"] = follow_up.to_pydatetime()
                    except:
                        pass
                
                # Validate property type
                if lead_data["property_type"] not in ['flat', 'villa', 'plot']:
                    lead_data["property_type"] = 'flat'
                
                # Validate source
                if lead_data["source"] not in ['call', 'whatsapp', 'ad', 'referral']:
                    lead_data["source"] = 'call'
                
                # Validate status
                valid_statuses = ['new', 'contacted', 'site_visit_done', 'negotiation', 'booked', 'closed']
                if lead_data["status"] not in valid_statuses:
                    lead_data["status"] = 'new'
                
                # Insert lead
                await db.leads.insert_one(lead_data)
                leads_created += 1
                
            except Exception as e:
                errors.append(f"Row {index + 2}: {str(e)}")
        
        return {
            "success": True,
            "message": f"Successfully imported {leads_created} leads",
            "leads_created": leads_created,
            "total_rows": len(df),
            "errors": errors if errors else None
        }
        
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="Excel file is empty")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing Excel file: {str(e)}")

@api_router.get("/leads/download-template")
async def download_excel_template(current_user: User = Depends(get_current_user)):
    """
    Download Excel template for lead import
    """
    from fastapi.responses import StreamingResponse
    
    # Create sample data
    sample_data = {
        'Name': ['Rahul Sharma', 'Priya Gupta'],
        'Phone': ['+919876543210', '+919876543211'],
        'Budget': [5000000, 8000000],
        'Location': ['Whitefield', 'Koramangala'],
        'Property Type': ['flat', 'villa'],
        'Source': ['call', 'whatsapp'],
        'Status': ['new', 'contacted'],
        'Notes': ['Looking for 2BHK', 'Interested in luxury villa'],
        'Follow Up Date': ['2026-02-10', '2026-02-12']
    }
    
    df = pd.DataFrame(sample_data)
    
    # Create Excel file in memory
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Leads Template')
    
    output.seek(0)
    
    return StreamingResponse(
        output,
        media_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={'Content-Disposition': 'attachment; filename=leads_import_template.xlsx'}
    )

# ==================== ROOT ROUTES ====================

@api_router.get("/")
async def root():
    return {"message": "Trendy Vastu API - Phase 2", "version": "2.0"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
