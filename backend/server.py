from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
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

class User(BaseModel):
    id: Optional[str] = None
    username: str
    name: str
    role: str  # "agent" or "manager"
    phone: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserInDB(User):
    password_hash: str

class UserCreate(BaseModel):
    username: str
    password: str
    name: str
    role: str
    phone: Optional[str] = None

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str
    user: User

class Lead(BaseModel):
    id: Optional[str] = None
    name: str
    phone: str
    budget: float
    location: str
    property_type: str  # "flat", "villa", "plot"
    source: str  # "call", "whatsapp", "ad", "referral"
    status: str = "new"  # "new", "contacted", "site_visit_done", "negotiation", "booked", "closed"
    notes: Optional[str] = None
    follow_up_date: Optional[datetime] = None
    created_by: str  # user_id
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

class DashboardStats(BaseModel):
    new_leads_today: int
    follow_ups_today: int
    site_visits_today: int
    active_deals: int
    closed_deals_month: int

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
    
    # Agents see only their leads, managers see all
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
    
    # Check permission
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
    
    # Check permission
    if current_user.role == "agent" and lead["created_by"] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to update this lead")
    
    update_dict = {k: v for k, v in lead_data.dict().items() if v is not None}
    update_dict["updated_at"] = datetime.utcnow()
    
    await db.leads.update_one({"_id": ObjectId(lead_id)}, {"$set": update_dict})
    
    updated_lead = await db.leads.find_one({"_id": ObjectId(lead_id)})
    updated_lead["id"] = str(updated_lead["_id"])
    del updated_lead["_id"]
    
    return Lead(**updated_lead)

# ==================== DASHBOARD ENDPOINTS ====================

@api_router.get("/dashboard/stats", response_model=DashboardStats)
async def get_dashboard_stats(current_user: User = Depends(get_current_user)):
    query = {}
    if current_user.role == "agent":
        query["created_by"] = current_user.id
    
    # Today's date range
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    
    # Month start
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
    
    # Site visits today (we'll implement this in Phase 2, for now return 0)
    site_visits_today = 0
    
    # Active deals (status: contacted, site_visit_done, negotiation)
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
    
    return DashboardStats(
        new_leads_today=new_leads_today,
        follow_ups_today=follow_ups_today,
        site_visits_today=site_visits_today,
        active_deals=active_deals,
        closed_deals_month=closed_deals_month
    )

# ==================== SEED DATA ENDPOINT ====================

@api_router.post("/seed-data")
async def seed_data():
    # Check if data already exists
    user_count = await db.users.count_documents({})
    if user_count > 0:
        return {"message": "Data already seeded"}
    
    # Create users
    users = [
        {
            "username": "agent1",
            "password_hash": get_password_hash("password123"),
            "name": "Rajesh Kumar",
            "role": "agent",
            "phone": "+919876543210",
            "created_at": datetime.utcnow()
        },
        {
            "username": "agent2",
            "password_hash": get_password_hash("password123"),
            "name": "Priya Sharma",
            "role": "agent",
            "phone": "+919876543211",
            "created_at": datetime.utcnow()
        },
        {
            "username": "manager1",
            "password_hash": get_password_hash("password123"),
            "name": "Amit Patel",
            "role": "manager",
            "phone": "+919876543212",
            "created_at": datetime.utcnow()
        }
    ]
    
    user_results = await db.users.insert_many(users)
    user_ids = [str(id) for id in user_results.inserted_ids]
    
    # Create sample leads
    leads = [
        {
            "name": "Suresh Reddy",
            "phone": "+919988776655",
            "budget": 5000000,
            "location": "Whitefield",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "new",
            "notes": "Interested in 2BHK",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[0],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Meena Iyer",
            "phone": "+919988776656",
            "budget": 8000000,
            "location": "Koramangala",
            "property_type": "villa",
            "source": "ad",
            "status": "contacted",
            "notes": "Looking for 3BHK villa with garden",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_ids[0],
            "created_at": datetime.utcnow() - timedelta(days=2),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Vikram Singh",
            "phone": "+919988776657",
            "budget": 3000000,
            "location": "Marathahalli",
            "property_type": "plot",
            "source": "referral",
            "status": "site_visit_done",
            "notes": "Visited plot near ITPL",
            "follow_up_date": datetime.utcnow() + timedelta(days=2),
            "created_by": user_ids[0],
            "created_at": datetime.utcnow() - timedelta(days=5),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Lakshmi Nair",
            "phone": "+919988776658",
            "budget": 6500000,
            "location": "Indiranagar",
            "property_type": "flat",
            "source": "call",
            "status": "negotiation",
            "notes": "Price negotiation ongoing",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=7),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Ramesh Gupta",
            "phone": "+919988776659",
            "budget": 12000000,
            "location": "HSR Layout",
            "property_type": "villa",
            "source": "ad",
            "status": "booked",
            "notes": "Token amount paid",
            "follow_up_date": None,
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=10),
            "updated_at": datetime.utcnow() - timedelta(days=1)
        },
        {
            "name": "Divya Krishnan",
            "phone": "+919988776660",
            "budget": 4500000,
            "location": "Electronic City",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "closed",
            "notes": "Deal closed, registration done",
            "follow_up_date": None,
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=20),
            "updated_at": datetime.utcnow() - timedelta(days=2)
        },
        {
            "name": "Karthik Rao",
            "phone": "+919988776661",
            "budget": 7000000,
            "location": "Jayanagar",
            "property_type": "flat",
            "source": "referral",
            "status": "new",
            "notes": "Friend referred, needs 3BHK",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_ids[0],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Anita Desai",
            "phone": "+919988776662",
            "budget": 15000000,
            "location": "JP Nagar",
            "property_type": "villa",
            "source": "call",
            "status": "contacted",
            "notes": "High-value client, luxury villa",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=1),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Mohit Agarwal",
            "phone": "+919988776663",
            "budget": 2500000,
            "location": "Yelahanka",
            "property_type": "plot",
            "source": "ad",
            "status": "new",
            "notes": "Looking for investment plot",
            "follow_up_date": datetime.utcnow() + timedelta(days=3),
            "created_by": user_ids[0],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Sneha Menon",
            "phone": "+919988776664",
            "budget": 9000000,
            "location": "Bellandur",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "closed",
            "notes": "Deal completed this month",
            "follow_up_date": None,
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=15),
            "updated_at": datetime.utcnow() - timedelta(days=5)
        }
    ]
    
    await db.leads.insert_many(leads)
    
    return {
        "message": "Sample data seeded successfully",
        "users": 3,
        "leads": 10
    }

# ==================== ROOT ROUTES ====================

@api_router.get("/")
async def root():
    return {"message": "Trendy Vastu API", "version": "1.0"}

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
