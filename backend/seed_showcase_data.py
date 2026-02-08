"""
Comprehensive seed data for Trendy Vastu showcase
Adds realistic agents, properties, leads, site visits, and bookings
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
db_name = os.environ['DB_NAME']

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed_showcase_data():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Clear existing data for fresh start
    print("🗑️  Clearing existing data...")
    await db.users.delete_many({})
    await db.leads.delete_many({})
    await db.properties.delete_many({})
    await db.site_visits.delete_many({})
    await db.bookings.delete_many({})
    
    # Create Users (Agents + Manager)
    print("👥 Creating users...")
    users = [
        {
            "username": "manager1",
            "password_hash": pwd_context.hash("password123"),
            "name": "Rajesh Kumar",
            "role": "manager",
            "phone": "+919876543210",
            "created_at": datetime.utcnow()
        },
        {
            "username": "agent1",
            "password_hash": pwd_context.hash("password123"),
            "name": "Priya Sharma",
            "role": "agent",
            "phone": "+919876543211",
            "created_at": datetime.utcnow()
        },
        {
            "username": "agent2",
            "password_hash": pwd_context.hash("password123"),
            "name": "Amit Patel",
            "role": "agent",
            "phone": "+919876543212",
            "created_at": datetime.utcnow()
        },
        {
            "username": "agent3",
            "password_hash": pwd_context.hash("password123"),
            "name": "Sneha Reddy",
            "role": "agent",
            "phone": "+919876543213",
            "created_at": datetime.utcnow()
        },
        {
            "username": "agent4",
            "password_hash": pwd_context.hash("password123"),
            "name": "Arjun Singh",
            "role": "agent",
            "phone": "+919876543214",
            "created_at": datetime.utcnow()
        },
    ]
    
    user_results = await db.users.insert_many(users)
    user_ids = [str(id) for id in user_results.inserted_ids]
    print(f"✅ Created {len(user_ids)} users (1 manager + 4 agents)")
    
    # Create Properties
    print("🏘️  Creating properties...")
    properties = [
        # Whitefield Properties
        {
            "name": "Prestige Lakeside Habitat",
            "location": "Whitefield, Bangalore",
            "price": 8500000,
            "area": 1450,
            "property_type": "flat",
            "bhk": "3BHK",
            "description": "Premium 3BHK apartment with lake view, spacious balconies and modern amenities",
            "amenities": ["Swimming Pool", "Gym", "Club House", "Children's Play Area", "24/7 Security", "Power Backup"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Brigade Orchards",
            "location": "Whitefield, Bangalore",
            "price": 6200000,
            "area": 1200,
            "property_type": "flat",
            "bhk": "2BHK",
            "description": "Well-designed 2BHK with premium fixtures and excellent connectivity",
            "amenities": ["Gym", "Swimming Pool", "Parking", "Security", "Garden"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # Koramangala Properties
        {
            "name": "Sobha Indraprastha",
            "location": "Koramangala, Bangalore",
            "price": 12500000,
            "area": 1800,
            "property_type": "flat",
            "bhk": "3BHK",
            "description": "Luxury apartment in prime Koramangala with world-class amenities",
            "amenities": ["Swimming Pool", "Gym", "Spa", "Club House", "Tennis Court", "Concierge Service"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[2],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Mantri Energia",
            "location": "Koramangala, Bangalore",
            "price": 9800000,
            "area": 1550,
            "property_type": "flat",
            "bhk": "3BHK",
            "description": "Premium 3BHK with smart home features and panoramic views",
            "amenities": ["Smart Home", "Gym", "Swimming Pool", "Party Hall", "Security"],
            "photos": [],
            "status": "booked",
            "created_by": user_ids[2],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # HSR Layout Properties
        {
            "name": "Purva Riviera",
            "location": "HSR Layout, Bangalore",
            "price": 18500000,
            "area": 3200,
            "property_type": "villa",
            "bhk": "4BHK",
            "description": "Spacious independent villa with private garden and modern architecture",
            "amenities": ["Private Garden", "Swimming Pool", "Parking", "Security", "Modular Kitchen", "Terrace"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[3],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Total Environment",
            "location": "HSR Layout, Bangalore",
            "price": 22000000,
            "area": 3800,
            "property_type": "villa",
            "bhk": "5BHK",
            "description": "Ultra-luxury villa with premium finishes and sustainable design",
            "amenities": ["Private Garden", "Home Theater", "Gym", "Swimming Pool", "Smart Home", "Solar Panels"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[3],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # Marathahalli Properties
        {
            "name": "DTCP Approved Plot - Tech Park",
            "location": "Marathahalli, Bangalore",
            "price": 4200000,
            "area": 1400,
            "property_type": "plot",
            "bhk": None,
            "description": "Prime plot near IT corridor with all approvals and utilities",
            "amenities": ["DTCP Approved", "Gated Community", "Water Supply", "Electricity", "Street Lights"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[4],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "RMZ Eco Space Plot",
            "location": "Marathahalli, Bangalore",
            "price": 5800000,
            "area": 2000,
            "property_type": "plot",
            "bhk": None,
            "description": "Corner plot with excellent road connectivity and commercial potential",
            "amenities": ["DTCP Approved", "Corner Plot", "Gated Community", "Security"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[4],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # Indiranagar Properties
        {
            "name": "Salarpuria Sattva Luxuria",
            "location": "Indiranagar, Bangalore",
            "price": 15000000,
            "area": 2200,
            "property_type": "flat",
            "bhk": "4BHK",
            "description": "Ultra-premium 4BHK penthouse with private terrace",
            "amenities": ["Private Terrace", "Swimming Pool", "Gym", "Concierge", "Valet Parking", "Club House"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Embassy Residency",
            "location": "Indiranagar, Bangalore",
            "price": 8900000,
            "area": 1350,
            "property_type": "flat",
            "bhk": "2BHK",
            "description": "Premium 2BHK in the heart of Indiranagar with excellent amenities",
            "amenities": ["Gym", "Swimming Pool", "Power Backup", "Security", "Club House"],
            "photos": [],
            "status": "sold",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=30),
            "updated_at": datetime.utcnow() - timedelta(days=5)
        },
        # Electronic City Properties
        {
            "name": "Assetz Soul & Soil",
            "location": "Electronic City, Bangalore",
            "price": 5500000,
            "area": 1100,
            "property_type": "flat",
            "bhk": "2BHK",
            "description": "Affordable 2BHK near IT companies with great connectivity",
            "amenities": ["Gym", "Swimming Pool", "Parking", "Security", "Garden"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[2],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Prestige Tech Park View",
            "location": "Electronic City, Bangalore",
            "price": 7200000,
            "area": 1350,
            "property_type": "flat",
            "bhk": "3BHK",
            "description": "Modern 3BHK with tech park view and smart facilities",
            "amenities": ["Smart Home", "Gym", "Swimming Pool", "Club House", "Security"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[2],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # JP Nagar Properties
        {
            "name": "Gopalan Splendour",
            "location": "JP Nagar, Bangalore",
            "price": 9500000,
            "area": 1600,
            "property_type": "flat",
            "bhk": "3BHK",
            "description": "Spacious 3BHK with premium amenities and great ventilation",
            "amenities": ["Gym", "Swimming Pool", "Club House", "Children Play Area", "Security"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[3],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Green Valley Villas",
            "location": "JP Nagar, Bangalore",
            "price": 25000000,
            "area": 4000,
            "property_type": "villa",
            "bhk": "5BHK",
            "description": "Luxury villa with landscaped garden and premium interiors",
            "amenities": ["Private Garden", "Swimming Pool", "Home Theater", "Gym", "Smart Home", "Solar Panels"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[3],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # Sarjapur Road Properties
        {
            "name": "Adarsh Palm Retreat",
            "location": "Sarjapur Road, Bangalore",
            "price": 7800000,
            "area": 1400,
            "property_type": "flat",
            "bhk": "3BHK",
            "description": "Well-designed 3BHK with modern amenities on Sarjapur Road",
            "amenities": ["Swimming Pool", "Gym", "Club House", "Security", "Children Play Area"],
            "photos": [],
            "status": "available",
            "created_by": user_ids[4],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
    ]
    
    prop_results = await db.properties.insert_many(properties)
    prop_ids = [str(id) for id in prop_results.inserted_ids]
    print(f"✅ Created {len(prop_ids)} properties across multiple locations")
    
    # Create Leads
    print("👤 Creating leads...")
    leads = [
        # Agent 1 Leads
        {
            "name": "Suresh Babu",
            "phone": "+919988776655",
            "budget": 8000000,
            "location": "Whitefield",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "new",
            "notes": "Looking for 3BHK near tech parks",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[1],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Meena Iyer",
            "phone": "+919988776656",
            "budget": 12000000,
            "location": "Indiranagar",
            "property_type": "flat",
            "source": "ad",
            "status": "contacted",
            "notes": "Interested in premium properties, budget flexible",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=2),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Karthik Rao",
            "phone": "+919988776657",
            "budget": 6500000,
            "location": "Whitefield",
            "property_type": "flat",
            "source": "referral",
            "status": "site_visit_done",
            "notes": "Visited Brigade Orchards, liked the project",
            "follow_up_date": datetime.utcnow() + timedelta(days=2),
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=5),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Lakshmi Menon",
            "phone": "+919988776658",
            "budget": 15000000,
            "location": "Indiranagar",
            "property_type": "flat",
            "source": "call",
            "status": "negotiation",
            "notes": "Negotiating price for Salarpuria Luxuria",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=7),
            "updated_at": datetime.utcnow()
        },
        # Agent 2 Leads
        {
            "name": "Ramesh Gupta",
            "phone": "+919988776659",
            "budget": 10000000,
            "location": "Koramangala",
            "property_type": "flat",
            "source": "ad",
            "status": "booked",
            "notes": "Booked Mantri Energia, token paid",
            "follow_up_date": None,
            "created_by": user_ids[2],
            "created_at": datetime.utcnow() - timedelta(days=10),
            "updated_at": datetime.utcnow() - timedelta(days=1)
        },
        {
            "name": "Divya Krishnan",
            "phone": "+919988776660",
            "budget": 5500000,
            "location": "Electronic City",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "new",
            "notes": "Looking for 2BHK near workplace",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[2],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Anand Kumar",
            "phone": "+919988776661",
            "budget": 7000000,
            "location": "Electronic City",
            "property_type": "flat",
            "source": "referral",
            "status": "contacted",
            "notes": "Friend referred, interested in Tech Park View",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[2],
            "created_at": datetime.utcnow() - timedelta(days=1),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Preethi Nair",
            "phone": "+919988776662",
            "budget": 12500000,
            "location": "Koramangala",
            "property_type": "flat",
            "source": "call",
            "status": "site_visit_done",
            "notes": "Visited Sobha Indraprastha, very interested",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_ids[2],
            "created_at": datetime.utcnow() - timedelta(days=3),
            "updated_at": datetime.utcnow()
        },
        # Agent 3 Leads
        {
            "name": "Vikram Singh",
            "phone": "+919988776663",
            "budget": 20000000,
            "location": "HSR Layout",
            "property_type": "villa",
            "source": "ad",
            "status": "negotiation",
            "notes": "Interested in Total Environment villa",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[3],
            "created_at": datetime.utcnow() - timedelta(days=6),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Sanjay Reddy",
            "phone": "+919988776664",
            "budget": 18000000,
            "location": "HSR Layout",
            "property_type": "villa",
            "source": "whatsapp",
            "status": "site_visit_done",
            "notes": "Visited Purva Riviera, liked the location",
            "follow_up_date": datetime.utcnow() + timedelta(days=2),
            "created_by": user_ids[3],
            "created_at": datetime.utcnow() - timedelta(days=4),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Nisha Patel",
            "phone": "+919988776665",
            "budget": 9500000,
            "location": "JP Nagar",
            "property_type": "flat",
            "source": "referral",
            "status": "contacted",
            "notes": "Looking for spacious 3BHK",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[3],
            "created_at": datetime.utcnow() - timedelta(days=1),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Arun Sharma",
            "phone": "+919988776666",
            "budget": 25000000,
            "location": "JP Nagar",
            "property_type": "villa",
            "source": "call",
            "status": "new",
            "notes": "High-value client, looking for luxury villa",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_ids[3],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        # Agent 4 Leads
        {
            "name": "Mohit Agarwal",
            "phone": "+919988776667",
            "budget": 4500000,
            "location": "Marathahalli",
            "property_type": "plot",
            "source": "ad",
            "status": "contacted",
            "notes": "Looking for investment plot near IT corridor",
            "follow_up_date": datetime.utcnow() + timedelta(days=2),
            "created_by": user_ids[4],
            "created_at": datetime.utcnow() - timedelta(days=2),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Sneha Joshi",
            "phone": "+919988776668",
            "budget": 7800000,
            "location": "Sarjapur Road",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "new",
            "notes": "New lead, interested in Adarsh Palm Retreat",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[4],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Rajesh Iyer",
            "phone": "+919988776669",
            "budget": 5800000,
            "location": "Marathahalli",
            "property_type": "plot",
            "source": "referral",
            "status": "site_visit_done",
            "notes": "Visited RMZ Eco Space plot, interested",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[4],
            "created_at": datetime.utcnow() - timedelta(days=3),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Kavya Reddy",
            "phone": "+919988776670",
            "budget": 8000000,
            "location": "Sarjapur Road",
            "property_type": "flat",
            "source": "call",
            "status": "contacted",
            "notes": "Second time buyer, looking for upgrade",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_ids[4],
            "created_at": datetime.utcnow() - timedelta(days=1),
            "updated_at": datetime.utcnow()
        },
    ]
    
    lead_results = await db.leads.insert_many(leads)
    lead_ids = [str(id) for id in lead_results.inserted_ids]
    print(f"✅ Created {len(lead_ids)} leads distributed across agents")
    
    # Create Site Visits
    print("📅 Creating site visits...")
    site_visits = [
        {
            "lead_id": lead_ids[2],  # Karthik Rao
            "property_id": prop_ids[1],  # Brigade Orchards
            "scheduled_date": datetime.utcnow() - timedelta(days=3),
            "status": "completed",
            "feedback": "Client liked the property, good layout and amenities",
            "interested": True,
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=5),
            "updated_at": datetime.utcnow() - timedelta(days=3)
        },
        {
            "lead_id": lead_ids[1],  # Meena Iyer
            "property_id": prop_ids[8],  # Salarpuria Luxuria
            "scheduled_date": datetime.utcnow() + timedelta(hours=3),
            "status": "scheduled",
            "feedback": None,
            "interested": None,
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=1),
            "updated_at": datetime.utcnow()
        },
        {
            "lead_id": lead_ids[7],  # Preethi Nair
            "property_id": prop_ids[2],  # Sobha Indraprastha
            "scheduled_date": datetime.utcnow() - timedelta(days=2),
            "status": "completed",
            "feedback": "Excellent property, client very impressed with amenities",
            "interested": True,
            "created_by": user_ids[2],
            "created_at": datetime.utcnow() - timedelta(days=4),
            "updated_at": datetime.utcnow() - timedelta(days=2)
        },
        {
            "lead_id": lead_ids[9],  # Sanjay Reddy
            "property_id": prop_ids[4],  # Purva Riviera
            "scheduled_date": datetime.utcnow() - timedelta(days=1),
            "status": "completed",
            "feedback": "Client liked the villa, but wants to see more options",
            "interested": True,
            "created_by": user_ids[3],
            "created_at": datetime.utcnow() - timedelta(days=5),
            "updated_at": datetime.utcnow() - timedelta(days=1)
        },
        {
            "lead_id": lead_ids[8],  # Vikram Singh
            "property_id": prop_ids[5],  # Total Environment
            "scheduled_date": datetime.utcnow() + timedelta(days=1, hours=10),
            "status": "scheduled",
            "feedback": None,
            "interested": None,
            "created_by": user_ids[3],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "lead_id": lead_ids[14],  # Rajesh Iyer
            "property_id": prop_ids[7],  # RMZ Eco Space Plot
            "scheduled_date": datetime.utcnow() - timedelta(days=2),
            "status": "completed",
            "feedback": "Good plot location, client considering investment",
            "interested": True,
            "created_by": user_ids[4],
            "created_at": datetime.utcnow() - timedelta(days=4),
            "updated_at": datetime.utcnow() - timedelta(days=2)
        },
        {
            "lead_id": lead_ids[13],  # Sneha Joshi
            "property_id": prop_ids[14],  # Adarsh Palm Retreat
            "scheduled_date": datetime.utcnow() + timedelta(days=2, hours=14),
            "status": "scheduled",
            "feedback": None,
            "interested": None,
            "created_by": user_ids[4],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
    ]
    
    await db.site_visits.insert_many(site_visits)
    print(f"✅ Created {len(site_visits)} site visits")
    
    # Create Bookings
    print("💰 Creating bookings...")
    bookings = [
        {
            "lead_id": lead_ids[4],  # Ramesh Gupta
            "property_id": prop_ids[3],  # Mantri Energia
            "booking_amount": 1000000,
            "total_amount": 9800000,
            "pending_amount": 8800000,
            "payment_mode": "bank_transfer",
            "booking_date": datetime.utcnow() - timedelta(days=8),
            "agent_commission_percent": 2.0,
            "agent_commission_amount": 196000,
            "documents": [],
            "status": "booked",
            "notes": "Token amount received, registration in progress",
            "created_by": user_ids[2],
            "created_at": datetime.utcnow() - timedelta(days=8),
            "updated_at": datetime.utcnow() - timedelta(days=1)
        },
        {
            "lead_id": lead_ids[3],  # Lakshmi Menon (from Agent 1)
            "property_id": prop_ids[8],  # Salarpuria Luxuria
            "booking_amount": 1500000,
            "total_amount": 15000000,
            "pending_amount": 13500000,
            "payment_mode": "bank_transfer",
            "booking_date": datetime.utcnow() - timedelta(days=3),
            "agent_commission_percent": 2.0,
            "agent_commission_amount": 300000,
            "documents": [],
            "status": "booked",
            "notes": "High-value booking, premium property",
            "created_by": user_ids[1],
            "created_at": datetime.utcnow() - timedelta(days=3),
            "updated_at": datetime.utcnow()
        },
    ]
    
    await db.bookings.insert_many(bookings)
    print(f"✅ Created {len(bookings)} bookings")
    
    # Update lead and property statuses for booked items
    await db.leads.update_one(
        {"_id": lead_results.inserted_ids[4]},
        {"$set": {"status": "booked", "updated_at": datetime.utcnow()}}
    )
    await db.properties.update_one(
        {"_id": prop_results.inserted_ids[3]},
        {"$set": {"status": "booked", "updated_at": datetime.utcnow()}}
    )
    
    print("\n" + "="*60)
    print("🎉 SHOWCASE DATA SEEDED SUCCESSFULLY!")
    print("="*60)
    print(f"\n📊 Summary:")
    print(f"  👥 Users: {len(users)} (1 Manager + 4 Agents)")
    print(f"  🏘️  Properties: {len(properties)} (across 8+ locations)")
    print(f"  👤 Leads: {len(leads)} (distributed across all agents)")
    print(f"  📅 Site Visits: {len(site_visits)}")
    print(f"  💰 Bookings: {len(bookings)}")
    print("\n🔐 Login Credentials:")
    print("  Manager: manager1 / password123")
    print("  Agent 1: agent1 / password123 (Priya Sharma)")
    print("  Agent 2: agent2 / password123 (Amit Patel)")
    print("  Agent 3: agent3 / password123 (Sneha Reddy)")
    print("  Agent 4: agent4 / password123 (Arjun Singh)")
    print("\n✨ Ready for showcase!")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_showcase_data())
