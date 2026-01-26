#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Trendy Vastu Real Estate CRM
Tests all authentication, CRUD operations, dashboard stats, and role-based access control
"""

import requests
import json
from datetime import datetime, timedelta
import sys

# Backend URL from frontend/.env
BASE_URL = "https://agent-hub-78.preview.emergentagent.com/api"

# Test credentials
TEST_USERS = {
    "agent1": {"username": "agent1", "password": "password123", "role": "agent"},
    "agent2": {"username": "agent2", "password": "password123", "role": "agent"},
    "manager1": {"username": "manager1", "password": "password123", "role": "manager"}
}

class APITester:
    def __init__(self):
        self.session = requests.Session()
        self.tokens = {}
        self.test_results = []
        
    def log_test(self, test_name, success, message="", response_data=None):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "response_data": response_data
        })
        
    def make_request(self, method, endpoint, data=None, token=None, expected_status=200):
        """Make HTTP request with proper error handling"""
        url = f"{BASE_URL}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
            
        try:
            if method.upper() == "GET":
                response = self.session.get(url, headers=headers, timeout=30)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data, headers=headers, timeout=30)
            elif method.upper() == "PUT":
                response = self.session.put(url, json=data, headers=headers, timeout=30)
            else:
                raise ValueError(f"Unsupported method: {method}")
                
            return response
            
        except requests.exceptions.Timeout:
            print(f"❌ Timeout for {method} {endpoint}")
            return None
        except requests.exceptions.ConnectionError as e:
            print(f"❌ Connection error for {method} {endpoint}: {str(e)}")
            return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Request error for {method} {endpoint}: {str(e)}")
            return None
    
    def test_authentication(self):
        """Test authentication endpoints"""
        print("\n🔐 Testing Authentication...")
        
        # Test 1: Valid login for agent1
        response = self.make_request("POST", "/auth/login", {
            "username": "agent1",
            "password": "password123"
        })
        
        if response and response.status_code == 200:
            data = response.json()
            if "access_token" in data and "user" in data:
                self.tokens["agent1"] = data["access_token"]
                self.log_test("Login agent1", True, f"Token received, user role: {data['user']['role']}")
            else:
                self.log_test("Login agent1", False, "Missing token or user data in response")
        else:
            self.log_test("Login agent1", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 2: Valid login for agent2
        response = self.make_request("POST", "/auth/login", {
            "username": "agent2", 
            "password": "password123"
        })
        
        if response and response.status_code == 200:
            data = response.json()
            self.tokens["agent2"] = data["access_token"]
            self.log_test("Login agent2", True, f"Token received, user role: {data['user']['role']}")
        else:
            self.log_test("Login agent2", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 3: Valid login for manager1
        response = self.make_request("POST", "/auth/login", {
            "username": "manager1",
            "password": "password123"
        })
        
        if response and response.status_code == 200:
            data = response.json()
            self.tokens["manager1"] = data["access_token"]
            self.log_test("Login manager1", True, f"Token received, user role: {data['user']['role']}")
        else:
            self.log_test("Login manager1", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 4: Invalid credentials
        response = self.make_request("POST", "/auth/login", {
            "username": "agent1",
            "password": "wrongpassword"
        })
        
        if response and response.status_code == 401:
            self.log_test("Invalid credentials", True, "Correctly rejected invalid password")
        else:
            self.log_test("Invalid credentials", False, f"Expected 401, got {response.status_code if response else 'No response'}")
        
        # Test 5: Missing fields
        response = self.make_request("POST", "/auth/login", {
            "username": "agent1"
        })
        
        if response and response.status_code in [400, 422]:
            self.log_test("Missing password field", True, "Correctly rejected missing password")
        else:
            self.log_test("Missing password field", False, f"Expected 400/422, got {response.status_code if response else 'No response'}")
        
        # Test 6: Get current user with valid token
        if "agent1" in self.tokens:
            response = self.make_request("GET", "/auth/me", token=self.tokens["agent1"])
            if response and response.status_code == 200:
                data = response.json()
                if "username" in data and data["username"] == "agent1":
                    self.log_test("Get current user", True, f"Retrieved user: {data['name']}")
                else:
                    self.log_test("Get current user", False, "Invalid user data returned")
            else:
                self.log_test("Get current user", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 7: Get current user with invalid token
        response = self.make_request("GET", "/auth/me", token="invalid_token")
        if response and response.status_code == 401:
            self.log_test("Invalid token", True, "Correctly rejected invalid token")
        else:
            self.log_test("Invalid token", False, f"Expected 401, got {response.status_code if response else 'No response'}")
    
    def test_leads_crud(self):
        """Test leads CRUD operations"""
        print("\n📋 Testing Leads CRUD Operations...")
        
        if "agent1" not in self.tokens:
            self.log_test("Leads CRUD", False, "No agent1 token available")
            return
        
        # Test 1: Create new lead
        new_lead_data = {
            "name": "Test Customer",
            "phone": "+919999888777",
            "budget": 5500000,
            "location": "Test Location",
            "property_type": "flat",
            "source": "whatsapp",
            "status": "new",
            "notes": "Test lead created by automated test",
            "follow_up_date": (datetime.utcnow() + timedelta(days=1)).isoformat()
        }
        
        response = self.make_request("POST", "/leads", new_lead_data, self.tokens["agent1"])
        created_lead_id = None
        
        if response and response.status_code == 200:
            data = response.json()
            if "id" in data and data["name"] == "Test Customer":
                created_lead_id = data["id"]
                self.log_test("Create lead", True, f"Lead created with ID: {created_lead_id}")
            else:
                self.log_test("Create lead", False, "Invalid lead data returned")
        else:
            self.log_test("Create lead", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 2: Create lead with missing required fields
        response = self.make_request("POST", "/leads", {
            "name": "Incomplete Lead"
            # Missing required fields
        }, self.tokens["agent1"])
        
        if response and response.status_code in [400, 422]:
            self.log_test("Create lead missing fields", True, "Correctly rejected incomplete lead data")
        else:
            self.log_test("Create lead missing fields", False, f"Expected 400/422, got {response.status_code if response else 'No response'}")
        
        # Test 3: Create lead without authentication
        response = self.make_request("POST", "/leads", new_lead_data)
        if response and response.status_code == 401:
            self.log_test("Create lead no auth", True, "Correctly rejected unauthenticated request")
        else:
            self.log_test("Create lead no auth", False, f"Expected 401, got {response.status_code if response else 'No response'}")
        
        # Test 4: Get leads as agent (should see only their leads)
        response = self.make_request("GET", "/leads", token=self.tokens["agent1"])
        agent1_leads = []
        
        if response and response.status_code == 200:
            agent1_leads = response.json()
            self.log_test("Get leads as agent", True, f"Agent1 sees {len(agent1_leads)} leads")
        else:
            self.log_test("Get leads as agent", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 5: Get leads as manager (should see all leads)
        if "manager1" in self.tokens:
            response = self.make_request("GET", "/leads", token=self.tokens["manager1"])
            if response and response.status_code == 200:
                manager_leads = response.json()
                if len(manager_leads) >= len(agent1_leads):
                    self.log_test("Get leads as manager", True, f"Manager sees {len(manager_leads)} leads (≥ agent's {len(agent1_leads)})")
                else:
                    self.log_test("Get leads as manager", False, f"Manager sees fewer leads ({len(manager_leads)}) than agent ({len(agent1_leads)})")
            else:
                self.log_test("Get leads as manager", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 6: Get leads with status filter
        response = self.make_request("GET", "/leads?status=new", token=self.tokens["agent1"])
        if response and response.status_code == 200:
            filtered_leads = response.json()
            all_new = all(lead["status"] == "new" for lead in filtered_leads)
            self.log_test("Filter leads by status", all_new, f"Found {len(filtered_leads)} leads with status 'new'")
        else:
            self.log_test("Filter leads by status", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 7: Get specific lead by ID
        if created_lead_id:
            response = self.make_request("GET", f"/leads/{created_lead_id}", token=self.tokens["agent1"])
            if response and response.status_code == 200:
                lead_data = response.json()
                if lead_data["id"] == created_lead_id:
                    self.log_test("Get lead by ID", True, f"Retrieved lead: {lead_data['name']}")
                else:
                    self.log_test("Get lead by ID", False, "ID mismatch in returned lead")
            else:
                self.log_test("Get lead by ID", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 8: Get lead with invalid ID
        response = self.make_request("GET", "/leads/invalid_id", token=self.tokens["agent1"])
        if response and response.status_code == 404:
            self.log_test("Get lead invalid ID", True, "Correctly returned 404 for invalid ID")
        else:
            self.log_test("Get lead invalid ID", False, f"Expected 404, got {response.status_code if response else 'No response'}")
        
        # Test 9: Update lead
        if created_lead_id:
            update_data = {
                "status": "contacted",
                "notes": "Updated by automated test - contacted customer"
            }
            response = self.make_request("PUT", f"/leads/{created_lead_id}", update_data, self.tokens["agent1"])
            if response and response.status_code == 200:
                updated_lead = response.json()
                if updated_lead["status"] == "contacted":
                    self.log_test("Update lead", True, f"Lead status updated to: {updated_lead['status']}")
                else:
                    self.log_test("Update lead", False, "Lead status not updated correctly")
            else:
                self.log_test("Update lead", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 10: Test unauthorized access (agent trying to access another agent's lead)
        if "agent2" in self.tokens and agent1_leads:
            # Try to access agent1's lead with agent2's token
            agent1_lead_id = agent1_leads[0]["id"]
            response = self.make_request("GET", f"/leads/{agent1_lead_id}", token=self.tokens["agent2"])
            if response and response.status_code == 403:
                self.log_test("Unauthorized lead access", True, "Correctly blocked cross-agent access")
            else:
                self.log_test("Unauthorized lead access", False, f"Expected 403, got {response.status_code if response else 'No response'}")
    
    def test_dashboard_stats(self):
        """Test dashboard statistics"""
        print("\n📊 Testing Dashboard Statistics...")
        
        # Test 1: Get stats as agent
        if "agent1" in self.tokens:
            response = self.make_request("GET", "/dashboard/stats", token=self.tokens["agent1"])
            if response and response.status_code == 200:
                stats = response.json()
                required_fields = ["new_leads_today", "follow_ups_today", "site_visits_today", "active_deals", "closed_deals_month"]
                has_all_fields = all(field in stats for field in required_fields)
                
                if has_all_fields:
                    self.log_test("Dashboard stats agent", True, f"Stats: {stats}")
                else:
                    missing = [f for f in required_fields if f not in stats]
                    self.log_test("Dashboard stats agent", False, f"Missing fields: {missing}")
            else:
                self.log_test("Dashboard stats agent", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 2: Get stats as manager
        if "manager1" in self.tokens:
            response = self.make_request("GET", "/dashboard/stats", token=self.tokens["manager1"])
            if response and response.status_code == 200:
                manager_stats = response.json()
                self.log_test("Dashboard stats manager", True, f"Manager stats: {manager_stats}")
            else:
                self.log_test("Dashboard stats manager", False, f"Status: {response.status_code if response else 'No response'}")
        
        # Test 3: Get stats without authentication
        response = self.make_request("GET", "/dashboard/stats")
        if response and response.status_code == 401:
            self.log_test("Dashboard stats no auth", True, "Correctly rejected unauthenticated request")
        else:
            self.log_test("Dashboard stats no auth", False, f"Expected 401, got {response.status_code if response else 'No response'}")
    
    def test_edge_cases(self):
        """Test edge cases and error handling"""
        print("\n⚠️  Testing Edge Cases...")
        
        # Test 1: Malformed JSON
        try:
            url = f"{BASE_URL}/auth/login"
            headers = {"Content-Type": "application/json"}
            response = self.session.post(url, data="invalid json", headers=headers)
            if response.status_code in [400, 422]:
                self.log_test("Malformed JSON", True, "Correctly rejected malformed JSON")
            else:
                self.log_test("Malformed JSON", False, f"Expected 400/422, got {response.status_code}")
        except Exception as e:
            self.log_test("Malformed JSON", False, f"Exception: {str(e)}")
        
        # Test 2: Invalid data types in lead creation
        if "agent1" in self.tokens:
            invalid_lead = {
                "name": "Test Lead",
                "phone": "+919999888777",
                "budget": "not_a_number",  # Should be float
                "location": "Test Location",
                "property_type": "flat",
                "source": "whatsapp"
            }
            response = self.make_request("POST", "/leads", invalid_lead, self.tokens["agent1"])
            if response and response.status_code in [400, 422]:
                self.log_test("Invalid data types", True, "Correctly rejected invalid budget type")
            else:
                self.log_test("Invalid data types", False, f"Expected 400/422, got {response.status_code if response else 'No response'}")
    
    def test_api_root(self):
        """Test API root endpoint"""
        print("\n🏠 Testing API Root...")
        
        response = self.make_request("GET", "/")
        if response and response.status_code == 200:
            data = response.json()
            if "message" in data:
                self.log_test("API Root", True, f"API message: {data['message']}")
            else:
                self.log_test("API Root", False, "No message in root response")
        else:
            self.log_test("API Root", False, f"Status: {response.status_code if response else 'No response'}")
    
    def run_all_tests(self):
        """Run all test suites"""
        print(f"🚀 Starting Comprehensive Backend API Testing")
        print(f"🌐 Backend URL: {BASE_URL}")
        print("=" * 60)
        
        # Run test suites
        self.test_api_root()
        self.test_authentication()
        self.test_leads_crud()
        self.test_dashboard_stats()
        self.test_edge_cases()
        
        # Summary
        print("\n" + "=" * 60)
        print("📋 TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result["success"])
        total = len(self.test_results)
        failed_tests = [result for result in self.test_results if not result["success"]]
        
        print(f"✅ Passed: {passed}/{total}")
        print(f"❌ Failed: {total - passed}/{total}")
        
        if failed_tests:
            print("\n🔍 FAILED TESTS:")
            for test in failed_tests:
                print(f"  ❌ {test['test']}: {test['message']}")
        
        print(f"\n🎯 Overall Success Rate: {(passed/total)*100:.1f}%")
        
        return passed == total

if __name__ == "__main__":
    tester = APITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)