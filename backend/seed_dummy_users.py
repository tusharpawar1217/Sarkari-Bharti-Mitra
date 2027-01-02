"""
Seed Dummy Users for BharatGov AI

Creates 10 realistic user accounts with complete profile data
to test eligibility checking functionality.

Run: python seed_dummy_users.py
"""

import asyncio
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import async_session, User, UserProfile, JobNotification
from app.core.auth import get_password_hash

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
            "is_pwd": False,
            "is_ex_serviceman": False,
            "state": "Delhi",
            "city": "New Delhi",
            "preferred_locations": ["Delhi", "NCR", "Mumbai"],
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
            "is_pwd": False,
            "is_ex_serviceman": False,
            "state": "Uttar Pradesh",
            "city": "Lucknow",
            "preferred_locations": ["Lucknow", "Delhi", "Noida"],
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
            "is_pwd": False,
            "is_ex_serviceman": False,
            "state": "Tamil Nadu",
            "city": "Chennai",
            "preferred_locations": ["Chennai", "Bangalore", "Hyderabad"],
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
            "is_pwd": False,
            "is_ex_serviceman": False,
            "state": "Gujarat",
            "city": "Ahmedabad",
            "preferred_locations": ["Ahmedabad", "Pune", "Bangalore"],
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
            "is_pwd": True,
            "disability_type": "locomotor",
            "disability_percentage": 45.0,
            "is_ex_serviceman": False,
            "state": "Rajasthan",
            "city": "Jaipur",
            "preferred_locations": ["Jaipur", "Jodhpur"],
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
            "is_pwd": False,
            "is_ex_serviceman": True,
            "service_years": 8.0,
            "state": "Maharashtra",
            "city": "Pune",
            "preferred_locations": ["Pune", "Mumbai", "Nagpur"],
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
            "is_pwd": False,
            "is_ex_serviceman": False,
            "state": "Maharashtra",
            "city": "Mumbai",
            "preferred_locations": ["Mumbai", "Pune", "Thane"],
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
            "is_pwd": False,
            "is_ex_serviceman": False,
            "state": "Bihar",
            "city": "Patna",
            "preferred_locations": ["Patna", "Delhi", "Mumbai"],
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
            "is_pwd": False,
            "is_ex_serviceman": False,
            "state": "Karnataka",
            "city": "Bangalore",
            "preferred_locations": ["Bangalore", "Hyderabad", "Delhi"],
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
            "is_pwd": False,
            "is_ex_serviceman": False,
            "state": "Madhya Pradesh",
            "city": "Bhopal",
            "preferred_locations": ["Bhopal", "Indore"],
            "aadhar_number": "0123-4567-8901",
            "pan_number": "JKLMN0123O"
        }
    }
]

# =============================================================================
# SEED FUNCTIONS
# =============================================================================

async def create_user_with_profile(session: AsyncSession, user_data: dict) -> User:
    """Create a user with profile."""
    
    # Create user
    user = User(
        email=user_data["email"],
        hashed_password=get_password_hash(user_data["password"]),
        full_name=user_data["full_name"],
        phone_number=user_data["phone_number"],
        is_active=True,
        is_verified=True
    )
    session.add(user)
    await session.flush()  # Get user.id
    
    # Create profile
    profile_data = user_data["profile"]
    profile = UserProfile(
        user_id=user.id,
        **profile_data
    )
    session.add(profile)
    
    return user


async def seed_dummy_users():
    """Seed database with dummy users."""
    
    print("\n" + "="*70)
    print("🌱 SEEDING DUMMY USERS FOR BHARATGOV AI")
    print("="*70 + "\n")
    
    async with async_session() as session:
        try:
            # Check if users already exist
            result = await session.execute(select(User))
            existing_users = result.scalars().all()
            
            if existing_users:
                print(f"⚠️  Found {len(existing_users)} existing users in database.")
                response = input("Do you want to DELETE all users and reseed? (yes/no): ")
                
                if response.lower() == 'yes':
                    print("\n🗑️  Deleting existing users...")
                    for user in existing_users:
                        await session.delete(user)
                    await session.commit()
                    print("✅ Deleted all existing users.\n")
                else:
                    print("❌ Cancelled. Exiting without changes.\n")
                    return
            
            # Create dummy users
            print("👥 Creating 10 dummy users...\n")
            
            created_users = []
            for i, user_data in enumerate(DUMMY_USERS, 1):
                user = await create_user_with_profile(session, user_data)
                created_users.append(user)
                
                profile = user_data["profile"]
                age = datetime.now().year - int(profile["date_of_birth"].split("-")[0])
                
                print(f"{i}. ✅ {user_data['full_name']}")
                print(f"   📧 Email: {user_data['email']}")
                print(f"   🔑 Password: {user_data['password']}")
                print(f"   👤 Age: {age} | Category: {profile['category'].upper()}")
                print(f"   🎓 Qualification: {profile['highest_qualification'].replace('_', ' ').title()}")
                print(f"   📊 Marks: {profile['percentage']}%")
                if profile.get("is_pwd"):
                    print(f"   ♿ PWD: Yes ({profile.get('disability_percentage')}%)")
                if profile.get("is_ex_serviceman"):
                    print(f"   🪖 Ex-Serviceman: Yes ({profile.get('service_years')} years)")
                print()
            
            await session.commit()
            
            print("="*70)
            print(f"✅ Successfully created {len(created_users)} dummy users!")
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
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            await session.rollback()
            raise


async def test_eligibility_check():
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
    
    async with async_session() as session:
        result = await session.execute(
            select(User, UserProfile)
            .join(UserProfile, User.id == UserProfile.user_id)
        )
        users_with_profiles = result.all()
        
        print(f"Testing {len(users_with_profiles)} users against SSC CGL criteria:\n")
        
        for user, profile in users_with_profiles:
            # Calculate age
            dob_year = int(profile.date_of_birth.split("-")[0])
            age = datetime.now().year - dob_year
            
            # Calculate age limit with relaxation
            age_limit = ssc_cgl_criteria["max_age"]
            if profile.category in ssc_cgl_criteria["age_relaxation"]:
                age_limit += ssc_cgl_criteria["age_relaxation"][profile.category]
            if profile.is_pwd:
                age_limit += ssc_cgl_criteria["age_relaxation"]["pwd"]
            
            # Check qualification
            qual_index = ssc_cgl_criteria["qualification_hierarchy"].index(
                ssc_cgl_criteria["min_qualification"]
            )
            user_qual_index = ssc_cgl_criteria["qualification_hierarchy"].index(
                profile.highest_qualification
            ) if profile.highest_qualification in ssc_cgl_criteria["qualification_hierarchy"] else 999
            
            qual_met = user_qual_index <= qual_index
            
            # Check eligibility
            age_check = ssc_cgl_criteria["min_age"] <= age <= age_limit
            percentage_check = profile.percentage >= ssc_cgl_criteria["min_percentage"]
            
            eligible = age_check and qual_met and percentage_check
            
            # Print result
            status = "✅ ELIGIBLE" if eligible else "❌ INELIGIBLE"
            print(f"{status} | {user.full_name}")
            print(f"          Age: {age}/{age_limit} {'' if age_check else '❌'}")
            print(f"          Qualification: {profile.highest_qualification.replace('_', ' ').title()} {'' if qual_met else '❌'}")
            print(f"          Marks: {profile.percentage}% {'' if percentage_check else '❌'}")
            print(f"          Category: {profile.category.upper()}")
            if profile.is_pwd:
                print(f"          PWD: Yes (Extra 10 years relaxation)")
            if profile.is_ex_serviceman:
                print(f"          Ex-Serviceman: Yes")
            print()
        
        print("="*70 + "\n")


# =============================================================================
# MAIN
# =============================================================================

async def main():
    """Main function."""
    await seed_dummy_users()
    await test_eligibility_check()
    
    print("\n✅ Done! You can now login with any of the above credentials.")
    print("🚀 Start the backend server and test eligibility checking!")
    print("\nExample login:")
    print("  Email: rajesh.kumar@example.com")
    print("  Password: Pass@123\n")


if __name__ == "__main__":
    asyncio.run(main())
