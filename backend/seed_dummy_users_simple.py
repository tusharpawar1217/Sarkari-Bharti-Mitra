"""
Seed Dummy Users for BharatGov AI - Simple SQLite Version

Creates 10 realistic user accounts with complete profile data
to test eligibility checking functionality.

Run: python seed_dummy_users_simple.py
"""

import sqlite3
from datetime import datetime
from pathlib import Path
import hashlib
import bcrypt

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def calculate_age(date_of_birth: str) -> int:
    """Calculate age from date of birth."""
    dob_year = int(date_of_birth.split("-")[0])
    return datetime.now().year - dob_year


# =============================================================================
# DUMMY USER DATA
# =============================================================================

DUMMY_USERS = [
    {
        # User 1: Fresh Graduate - Eligible for SSC CGL
        "email": "rajesh.kumar@example.com",
        "password": "Pass@123",
        "full_name": "Rajesh Kumar",
        "phone_number": "+91-9876543210",
        "profile": {
            "date_of_birth": "1998-05-15",  # Age: 28
            "gender": "male",
            "category": "general",
            "highest_qualification": "graduate",
            "degree_name": "Bachelor of Commerce (B.Com)",
            "specialization": "Accounting & Finance",
            "percentage": 72.5,
            "passing_year": 2020,
            "university": "Delhi University",
            "total_experience_years": 2.0,
            "current_organization": "Private Ltd.",
            "is_pwd": 0,
            "is_ex_serviceman": 0,
            "state": "Delhi",
            "city": "New Delhi",
            "aadhar_number": "1234-5678-9012",
            "pan_number": "ABCDE1234F"
        }
    },
    {
        # User 2: OBC Candidate - Just within age limit
        "email": "priya.sharma@example.com",
        "password": "Pass@123",
        "full_name": "Priya Sharma",
        "phone_number": "+91-9876543211",
        "profile": {
            "date_of_birth": "1992-08-20",  # Age: 34 (OBC limit 35)
            "gender": "female",
            "category": "obc",
            "highest_qualification": "post_graduate",
            "degree_name": "Master of Arts (M.A.)",
            "specialization": "Political Science",
            "percentage": 68.3,
            "passing_year": 2015,
            "university": "Jawaharlal Nehru University",
            "total_experience_years": 5.5,
            "current_organization": "NGO",
            "is_pwd": 0,
            "is_ex_serviceman": 0,
            "state": "Uttar Pradesh",
            "city": "Lucknow",
            "aadhar_number": "2345-6789-0123",
            "pan_number": "BCDEF2345G"
        }
    },
    {
        # User 3: SC Candidate - Eligible with relaxation
        "email": "amit.verma@example.com",
        "password": "Pass@123",
        "full_name": "Amit Verma",
        "phone_number": "+91-9876543212",
        "profile": {
            "date_of_birth": "1990-03-10",  # Age: 36 (SC limit 37)
            "gender": "male",
            "category": "sc",
            "highest_qualification": "graduate",
            "degree_name": "Bachelor of Engineering (B.E.)",
            "specialization": "Civil Engineering",
            "percentage": 65.8,
            "passing_year": 2012,
            "university": "Anna University",
            "total_experience_years": 8.0,
            "current_organization": "State Govt. Contractor",
            "is_pwd": 0,
            "is_ex_serviceman": 0,
            "state": "Tamil Nadu",
            "city": "Chennai",
            "aadhar_number": "3456-7890-1234",
            "pan_number": "CDEFG3456H"
        }
    },
    {
        # User 4: High Scorer - Young & Qualified
        "email": "sneha.patel@example.com",
        "password": "Pass@123",
        "full_name": "Sneha Patel",
        "phone_number": "+91-9876543213",
        "profile": {
            "date_of_birth": "2000-11-25",  # Age: 26
            "gender": "female",
            "category": "general",
            "highest_qualification": "post_graduate",
            "degree_name": "Master of Computer Applications (MCA)",
            "specialization": "Software Engineering",
            "percentage": 85.6,
            "passing_year": 2022,
            "university": "National Institute of Technology",
            "total_experience_years": 1.5,
            "current_organization": "Tech Startup",
            "is_pwd": 0,
            "is_ex_serviceman": 0,
            "state": "Gujarat",
            "city": "Ahmedabad",
            "aadhar_number": "4567-8901-2345",
            "pan_number": "DEFGH4567I"
        }
    },
    {
        # User 5: PWD Candidate - Eligible with extra relaxation
        "email": "vikram.singh@example.com",
        "password": "Pass@123",
        "full_name": "Vikram Singh",
        "phone_number": "+91-9876543214",
        "profile": {
            "date_of_birth": "1985-07-18",  # Age: 41 (PWD can get up to 42)
            "gender": "male",
            "category": "general",
            "highest_qualification": "graduate",
            "degree_name": "Bachelor of Arts (B.A.)",
            "specialization": "History",
            "percentage": 58.4,
            "passing_year": 2008,
            "university": "University of Rajasthan",
            "total_experience_years": 10.0,
            "current_organization": "Self Employed",
            "is_pwd": 1,
            "disability_type": "locomotor",
            "disability_percentage": 45.0,
            "is_ex_serviceman": 0,
            "state": "Rajasthan",
            "city": "Jaipur",
            "aadhar_number": "5678-9012-3456",
            "pan_number": "EFGHI5678J"
        }
    },
    {
        # User 6: Ex-Serviceman - Special quota
        "email": "captain.mehta@example.com",
        "password": "Pass@123",
        "full_name": "Suresh Mehta",
        "phone_number": "+91-9876543215",
        "profile": {
            "date_of_birth": "1988-02-28",  # Age: 38
            "gender": "male",
            "category": "general",
            "highest_qualification": "graduate",
            "degree_name": "Bachelor of Science (B.Sc.)",
            "specialization": "Mathematics",
            "percentage": 62.7,
            "passing_year": 2010,
            "university": "Pune University",
            "total_experience_years": 12.0,
            "current_organization": "Ex-Indian Army",
            "is_pwd": 0,
            "is_ex_serviceman": 1,
            "service_years": 8.0,
            "state": "Maharashtra",
            "city": "Pune",
            "aadhar_number": "6789-0123-4567",
            "pan_number": "FGHIJ6789K"
        }
    },
    {
        # User 7: Just Graduated - Minimum age
        "email": "ananya.gupta@example.com",
        "password": "Pass@123",
        "full_name": "Ananya Gupta",
        "phone_number": "+91-9876543216",
        "profile": {
            "date_of_birth": "2004-09-05",  # Age: 22
            "gender": "female",
            "category": "ews",
            "highest_qualification": "graduate",
            "degree_name": "Bachelor of Business Administration (BBA)",
            "specialization": "Marketing",
            "percentage": 70.2,
            "passing_year": 2024,
            "university": "Symbiosis University",
            "total_experience_years": 0.5,
            "current_organization": "Intern",
            "is_pwd": 0,
            "is_ex_serviceman": 0,
            "state": "Maharashtra",
            "city": "Mumbai",
            "aadhar_number": "7890-1234-5678",
            "pan_number": "GHIJK7890L"
        }
    },
    {
        # User 8: Over Age for General but eligible for OBC
        "email": "rahul.yadav@example.com",
        "password": "Pass@123",
        "full_name": "Rahul Yadav",
        "phone_number": "+91-9876543217",
        "profile": {
            "date_of_birth": "1991-12-30",  # Age: 35 (General limit 32, OBC 35)
            "gender": "male",
            "category": "obc",
            "highest_qualification": "graduate",
            "degree_name": "Bachelor of Commerce (B.Com)",
            "specialization": "Banking & Finance",
            "percentage": 67.9,
            "passing_year": 2013,
            "university": "University of Mumbai",
            "total_experience_years": 9.0,
            "current_organization": "Private Bank",
            "is_pwd": 0,
            "is_ex_serviceman": 0,
            "state": "Bihar",
            "city": "Patna",
            "aadhar_number": "8901-2345-6789",
            "pan_number": "HIJKL8901M"
        }
    },
    {
        # User 9: High qualification but over age
        "email": "dr.meena@example.com",
        "password": "Pass@123",
        "full_name": "Dr. Meena Iyer",
        "phone_number": "+91-9876543218",
        "profile": {
            "date_of_birth": "1985-04-15",  # Age: 41 (Too old for most general posts)
            "gender": "female",
            "category": "general",
            "highest_qualification": "doctorate",
            "degree_name": "PhD in Biotechnology",
            "specialization": "Molecular Biology",
            "percentage": 88.5,
            "passing_year": 2015,
            "university": "Indian Institute of Science",
            "total_experience_years": 15.0,
            "current_organization": "Research Institute",
            "is_pwd": 0,
            "is_ex_serviceman": 0,
            "state": "Karnataka",
            "city": "Bangalore",
            "aadhar_number": "9012-3456-7890",
            "pan_number": "IJKLM9012N"
        }
    },
    {
        # User 10: Low qualification - Only 12th pass
        "email": "deepak.chauhan@example.com",
        "password": "Pass@123",
        "full_name": "Deepak Chauhan",
        "phone_number": "+91-9876543219",
        "profile": {
            "date_of_birth": "1999-06-20",  # Age: 27
            "gender": "male",
            "category": "st",
            "highest_qualification": "intermediate",
            "degree_name": "12th Standard",
            "specialization": "Science",
            "percentage": 55.6,
            "passing_year": 2017,
            "university": "State Board",
            "total_experience_years": 4.0,
            "current_organization": "Local Shop",
            "is_pwd": 0,
            "is_ex_serviceman": 0,
            "state": "Madhya Pradesh",
            "city": "Bhopal",
            "aadhar_number": "0123-4567-8901",
            "pan_number": "JKLMN0123O"
        }
    }
]

# =============================================================================
# SEED FUNCTIONS
# =============================================================================

def seed_dummy_users():
    """Seed database with dummy users."""
    
    print("\n" + "="*70)
    print("🌱 SEEDING DUMMY USERS FOR BHARATGOV AI")
    print("="*70 + "\n")
    
    # Connect to database
    db_path = Path(__file__).parent / "data" / "bharatgov_ai.db"
    
    if not db_path.exists():
        print(f"❌ Database not found at: {db_path}")
        print("Please run migrations first: alembic upgrade head")
        return
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    try:
        # Check existing users
        cursor.execute("SELECT COUNT(*) FROM users")
        existing_count = cursor.fetchone()[0]
        
        if existing_count > 0:
            print(f"⚠️  Found {existing_count} existing users in database.")
            print("🔄 Auto-deleting and reseeding...")
            
            print("\n🗑️  Deleting existing users...")
            cursor.execute("DELETE FROM user_profiles")
            cursor.execute("DELETE FROM user_documents")
            cursor.execute("DELETE FROM saved_jobs")
            cursor.execute("DELETE FROM users")
            conn.commit()
            print("✅ Deleted all existing users.\n")
        
        # Create dummy users
        print("👥 Creating 10 dummy users...\n")
        
        for i, user_data in enumerate(DUMMY_USERS, 1):
            # Insert user
            cursor.execute("""
                INSERT INTO users (email, hashed_password, full_name, phone_number, is_active, is_verified, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                user_data["email"],
                hash_password(user_data["password"]),
                user_data["full_name"],
                user_data["phone_number"],
                1,
                1,
                datetime.now().isoformat()
            ))
            
            user_id = cursor.lastrowid
            profile = user_data["profile"]
            
            # Insert profile
            cursor.execute("""
                INSERT INTO user_profiles (
                    user_id, date_of_birth, gender, category,
                    highest_qualification, degree_name, specialization, percentage, passing_year, university,
                    total_experience_years, current_organization,
                    is_pwd, disability_type, disability_percentage,
                    is_ex_serviceman, service_years,
                    state, city, aadhar_number, pan_number, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                profile["date_of_birth"],
                profile["gender"],
                profile["category"],
                profile["highest_qualification"],
                profile["degree_name"],
                profile["specialization"],
                profile["percentage"],
                profile["passing_year"],
                profile["university"],
                profile["total_experience_years"],
                profile["current_organization"],
                profile["is_pwd"],
                profile.get("disability_type"),
                profile.get("disability_percentage"),
                profile["is_ex_serviceman"],
                profile.get("service_years"),
                profile["state"],
                profile["city"],
                profile["aadhar_number"],
                profile["pan_number"],
                datetime.now().isoformat()
            ))
            
            age = calculate_age(profile["date_of_birth"])
            
            print(f"{i}. ✅ {user_data['full_name']}")
            print(f"   📧 Email: {user_data['email']}")
            print(f"   🔑 Password: {user_data['password']}")
            print(f"   👤 Age: {age} | Category: {profile['category'].upper()}")
            print(f"   🎓 Qualification: {profile['highest_qualification'].replace('_', ' ').title()}")
            print(f"   📊 Marks: {profile['percentage']}%")
            if profile["is_pwd"]:
                print(f"   ♿ PWD: Yes ({profile.get('disability_percentage')}%)")
            if profile["is_ex_serviceman"]:
                print(f"   🪖 Ex-Serviceman: Yes ({profile.get('service_years')} years)")
            print()
        
        conn.commit()
        
        print("="*70)
        print(f"✅ Successfully created {len(DUMMY_USERS)} dummy users!")
        print("="*70 + "\n")
        
        # Print login credentials summary
        print("📋 LOGIN CREDENTIALS SUMMARY:")
        print("-"*70)
        for user_data in DUMMY_USERS:
            print(f"Email: {user_data['email']:40} | Password: {user_data['password']}")
        print("-"*70 + "\n")
        
        # Print eligibility test scenarios
        print("\n" + "="*70)
        print("🎯 ELIGIBILITY TEST SCENARIOS")
        print("="*70 + "\n")
        
        print("SSC CGL 2024 (Age: 18-32 General, 35 OBC, 37 SC/ST, Graduate):")
        print("-"*70)
        print("✅ Should be ELIGIBLE:")
        print("   1. Rajesh Kumar (28, General, Graduate, 72.5%)")
        print("   2. Priya Sharma (34, OBC, Post-Graduate, 68.3%)")
        print("   3. Amit Verma (36, SC, Graduate, 65.8%)")
        print("   4. Sneha Patel (26, General, Post-Graduate, 85.6%)")
        print("   7. Ananya Gupta (22, EWS, Graduate, 70.2%)")
        print("   8. Rahul Yadav (35, OBC, Graduate, 67.9%)")
        print("\n❌ Should be INELIGIBLE:")
        print("   9. Dr. Meena Iyer (41, General, PhD - Over age)")
        print("   10. Deepak Chauhan (27, ST, 12th - Under-qualified)")
        print("\n⚠️  SPECIAL CASES:")
        print("   5. Vikram Singh (41, General, Graduate, PWD - May need special criteria)")
        print("   6. Suresh Mehta (38, General, Graduate, Ex-Serviceman - Special quota)")
        print("-"*70 + "\n")
        
        # Test eligibility
        test_eligibility(cursor)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def test_eligibility(cursor):
    """Test eligibility checking for dummy users."""
    
    print("\n" + "="*70)
    print("🧪 TESTING ELIGIBILITY CHECKER")
    print("="*70 + "\n")
    
    # Sample SSC CGL criteria
    ssc_cgl_criteria = {
        "title": "SSC CGL 2024",
        "min_age": 18,
        "max_age": 32,
        "age_relaxation": {
            "obc": 3,
            "sc": 5,
            "st": 5,
            "ews": 0,
            "pwd": 10
        },
        "min_qualification": "graduate",
        "qualification_hierarchy": ["doctorate", "post_graduate", "graduate", "intermediate", "high_school"],
        "min_percentage": 50.0
    }
    
    # Fetch all users with profiles
    cursor.execute("""
        SELECT u.full_name, p.date_of_birth, p.category, p.highest_qualification, 
               p.percentage, p.is_pwd, p.is_ex_serviceman
        FROM users u
        JOIN user_profiles p ON u.id = p.user_id
    """)
    
    users = cursor.fetchall()
    
    print(f"Testing {len(users)} users against SSC CGL criteria:\n")
    
    for name, dob, category, qualification, percentage, is_pwd, is_ex_serviceman in users:
        age = calculate_age(dob)
        
        # Calculate age limit with relaxation
        age_limit = ssc_cgl_criteria["max_age"]
        if category in ssc_cgl_criteria["age_relaxation"]:
            age_limit += ssc_cgl_criteria["age_relaxation"][category]
        if is_pwd:
            age_limit += ssc_cgl_criteria["age_relaxation"]["pwd"]
        
        # Check qualification
        qual_index = ssc_cgl_criteria["qualification_hierarchy"].index(
            ssc_cgl_criteria["min_qualification"]
        )
        user_qual_index = ssc_cgl_criteria["qualification_hierarchy"].index(
            qualification
        ) if qualification in ssc_cgl_criteria["qualification_hierarchy"] else 999
        
        qual_met = user_qual_index <= qual_index
        
        # Check eligibility
        age_check = ssc_cgl_criteria["min_age"] <= age <= age_limit
        percentage_check = percentage >= ssc_cgl_criteria["min_percentage"]
        
        eligible = age_check and qual_met and percentage_check
        
        # Print result
        status = "✅ ELIGIBLE" if eligible else "❌ INELIGIBLE"
        print(f"{status} | {name}")
        print(f"          Age: {age}/{age_limit} {'✓' if age_check else '❌'}")
        print(f"          Qualification: {qualification.replace('_', ' ').title()} {'✓' if qual_met else '❌'}")
        print(f"          Marks: {percentage}% {'✓' if percentage_check else '❌'}")
        print(f"          Category: {category.upper()}")
        if is_pwd:
            print(f"          PWD: Yes (Extra 10 years relaxation)")
        if is_ex_serviceman:
            print(f"          Ex-Serviceman: Yes")
        print()
    
    print("="*70 + "\n")


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    seed_dummy_users()
    
    print("\n✅ Done! You can now login with any of the above credentials.")
    print("🚀 Start the backend server and test eligibility checking!")
    print("\nExample login:")
    print("  Email: rajesh.kumar@example.com")
    print("  Password: Pass@123\n")
