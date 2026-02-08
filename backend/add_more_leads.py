"""
Add more leads for better showcase
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
db_name = os.environ['DB_NAME']

async def add_more_leads():
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    
    # Get all users
    users = await db.users.find().to_list(10)
    user_dict = {u['username']: str(u['_id']) for u in users}
    
    print("👤 Adding more leads...")
    
    new_leads = [
        # More leads for Agent 1 (Priya Sharma)
        {
            "name": "Deepak Reddy",
            "phone": "+919988776671",
            "budget": 9000000,
            "location": "Whitefield",
            "property_type": "flat",
            "source": "call",
            "status": "new",
            "notes": "Looking for ready to move 3BHK",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_dict['agent1'],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Pooja Iyer",
            "phone": "+919988776672",
            "budget": 7500000,
            "location": "Indiranagar",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "contacted",
            "notes": "Interested in 2-3 BHK, prefers Indiranagar",
            "follow_up_date": datetime.utcnow() + timedelta(days=2),
            "created_by": user_dict['agent1'],
            "created_at": datetime.utcnow() - timedelta(days=1),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Harish Kumar",
            "phone": "+919988776673",
            "budget": 5500000,
            "location": "Whitefield",
            "property_type": "flat",
            "source": "ad",
            "status": "new",
            "notes": "First time buyer, needs guidance",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_dict['agent1'],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        
        # More leads for Agent 2 (Amit Patel)
        {
            "name": "Srinivas Rao",
            "phone": "+919988776674",
            "budget": 11000000,
            "location": "Koramangala",
            "property_type": "flat",
            "source": "referral",
            "status": "negotiation",
            "notes": "Ready to close deal, just negotiating price",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_dict['agent2'],
            "created_at": datetime.utcnow() - timedelta(days=4),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Kavitha Menon",
            "phone": "+919988776675",
            "budget": 6000000,
            "location": "Electronic City",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "site_visit_done",
            "notes": "Visited property, feedback positive",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_dict['agent2'],
            "created_at": datetime.utcnow() - timedelta(days=2),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Ravi Shankar",
            "phone": "+919988776676",
            "budget": 8500000,
            "location": "Koramangala",
            "property_type": "flat",
            "source": "call",
            "status": "new",
            "notes": "Urgent requirement, relocating from Mumbai",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_dict['agent2'],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        
        # More leads for Agent 3 (Sneha Reddy)
        {
            "name": "Mahesh Babu",
            "phone": "+919988776677",
            "budget": 22000000,
            "location": "HSR Layout",
            "property_type": "villa",
            "source": "ad",
            "status": "contacted",
            "notes": "Looking for luxury villa, budget not a constraint",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_dict['agent3'],
            "created_at": datetime.utcnow() - timedelta(days=1),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Divya Sharma",
            "phone": "+919988776678",
            "budget": 10000000,
            "location": "JP Nagar",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "new",
            "notes": "Interested in Gopalan Splendour",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_dict['agent3'],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Prakash Reddy",
            "phone": "+919988776679",
            "budget": 19000000,
            "location": "HSR Layout",
            "property_type": "villa",
            "source": "referral",
            "status": "site_visit_done",
            "notes": "Site visit completed for Purva Riviera, very interested",
            "follow_up_date": datetime.utcnow() + timedelta(days=2),
            "created_by": user_dict['agent3'],
            "created_at": datetime.utcnow() - timedelta(days=3),
            "updated_at": datetime.utcnow()
        },
        
        # More leads for Agent 4 (Arjun Singh)
        {
            "name": "Sudhir Jain",
            "phone": "+919988776680",
            "budget": 5000000,
            "location": "Marathahalli",
            "property_type": "plot",
            "source": "call",
            "status": "contacted",
            "notes": "Investor looking for multiple plots",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_dict['agent4'],
            "created_at": datetime.utcnow() - timedelta(days=1),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Anita Verma",
            "phone": "+919988776681",
            "budget": 7500000,
            "location": "Sarjapur Road",
            "property_type": "flat",
            "source": "ad",
            "status": "negotiation",
            "notes": "Price negotiation ongoing for Adarsh property",
            "follow_up_date": datetime.utcnow(),
            "created_by": user_dict['agent4'],
            "created_at": datetime.utcnow() - timedelta(days=5),
            "updated_at": datetime.utcnow()
        },
        {
            "name": "Krishna Murthy",
            "phone": "+919988776682",
            "budget": 4800000,
            "location": "Marathahalli",
            "property_type": "plot",
            "source": "whatsapp",
            "status": "new",
            "notes": "First time land buyer, needs consultation",
            "follow_up_date": datetime.utcnow() + timedelta(days=1),
            "created_by": user_dict['agent4'],
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
    ]
    
    await db.leads.insert_many(new_leads)
    print(f"✅ Added {len(new_leads)} new leads")
    
    # Get total count
    total_leads = await db.leads.count_documents({})
    print(f"📊 Total leads now: {total_leads}")
    
    # Count per agent
    for username in ['agent1', 'agent2', 'agent3', 'agent4']:
        count = await db.leads.count_documents({"created_by": user_dict[username]})
        agent = await db.users.find_one({"username": username})
        print(f"  {agent['name']}: {count} leads")
    
    client.close()
    print("\n✨ Done! Manager can now see all leads.")

if __name__ == "__main__":
    asyncio.run(add_more_leads())
