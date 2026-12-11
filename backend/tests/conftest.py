"""
Test Configuration & Fixtures
"""
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.core.database import Base, get_db_session

# Test database
TEST_DATABASE_URL = "sqlite:///./test_bharatgov_ai.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db_session] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data():
    """Sample user data for testing."""
    return {
        "email": "test@example.com",
        "password": "Test1234",
        "full_name": "Test User",
        "phone_number": "+919876543210"
    }


@pytest.fixture
def test_profile_data():
    """Sample profile data for testing."""
    return {
        "date_of_birth": "2000-06-15",
        "gender": "male",
        "category": "obc",
        "highest_qualification": "bachelors",
        "degree_name": "B.Tech",
        "specialization": "Computer Science",
        "percentage": 75.5,
        "passing_year": 2022,
        "university": "Mumbai University",
        "total_experience_years": 2.0,
        "is_pwd": False,
        "is_ex_serviceman": False,
        "state": "Maharashtra",
        "city": "Mumbai"
    }


@pytest.fixture
def authenticated_client(client, test_user_data):
    """Create an authenticated test client."""
    # Register user
    client.post("/api/v1/auth/register", json=test_user_data)
    
    # Login
    response = client.post("/api/v1/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    
    token = response.json()["access_token"]
    client.headers.update({"Authorization": f"Bearer {token}"})
    
    return client, token


def cleanup_test_db():
    """Clean up test database."""
    if os.path.exists("test_bharatgov_ai.db"):
        os.remove("test_bharatgov_ai.db")
