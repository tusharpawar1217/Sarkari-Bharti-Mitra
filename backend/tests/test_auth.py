"""
Unit Tests - Authentication Module
"""
import pytest
from fastapi import status


class TestUserRegistration:
    """Test user registration endpoint."""
    
    def test_register_success(self, client, test_user_data):
        """Test successful user registration."""
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["full_name"] == test_user_data["full_name"]
        assert "hashed_password" not in data
        assert data["is_active"] is True
        assert data["is_verified"] is False
    
    def test_register_duplicate_email(self, client, test_user_data):
        """Test registration with duplicate email."""
        # First registration
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # Duplicate registration
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "already registered" in response.json()["detail"].lower()
    
    def test_register_weak_password(self, client, test_user_data):
        """Test registration with weak password."""
        test_user_data["password"] = "weak"
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_register_no_uppercase(self, client, test_user_data):
        """Test registration with password missing uppercase."""
        test_user_data["password"] = "test1234"
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_register_no_digit(self, client, test_user_data):
        """Test registration with password missing digit."""
        test_user_data["password"] = "TestTest"
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_register_invalid_email(self, client, test_user_data):
        """Test registration with invalid email."""
        test_user_data["email"] = "invalid-email"
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestUserLogin:
    """Test user login endpoint."""
    
    def test_login_success(self, client, test_user_data):
        """Test successful login."""
        # Register first
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # Login
        response = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
        assert data["expires_in"] == 1800
    
    def test_login_wrong_password(self, client, test_user_data):
        """Test login with wrong password."""
        # Register first
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # Login with wrong password
        response = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": "WrongPassword123"
        })
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_login_nonexistent_user(self, client):
        """Test login with non-existent user."""
        response = client.post("/api/v1/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "Test1234"
        })
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestTokenRefresh:
    """Test token refresh endpoint."""
    
    def test_refresh_token_success(self, client, test_user_data):
        """Test successful token refresh."""
        # Register and login
        client.post("/api/v1/auth/register", json=test_user_data)
        login_response = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        
        refresh_token = login_response.json()["refresh_token"]
        
        # Refresh
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token
        })
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
    
    def test_refresh_invalid_token(self, client):
        """Test refresh with invalid token."""
        response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": "invalid_token_xyz"
        })
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestAuthenticatedEndpoints:
    """Test endpoints requiring authentication."""
    
    def test_get_current_user(self, authenticated_client, test_user_data):
        """Test getting current user info."""
        client, _ = authenticated_client
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["full_name"] == test_user_data["full_name"]
    
    def test_get_current_user_no_auth(self, client):
        """Test accessing protected endpoint without auth."""
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_logout(self, authenticated_client):
        """Test logout endpoint."""
        client, _ = authenticated_client
        response = client.post("/api/v1/auth/logout")
        
        assert response.status_code == status.HTTP_200_OK
        assert "logged out" in response.json()["message"].lower()
    
    def test_change_password(self, authenticated_client, test_user_data):
        """Test password change."""
        client, _ = authenticated_client
        response = client.post("/api/v1/auth/change-password", json={
            "old_password": test_user_data["password"],
            "new_password": "NewPassword123"
        })
        
        assert response.status_code == status.HTTP_200_OK
    
    def test_change_password_wrong_old(self, authenticated_client):
        """Test password change with wrong old password."""
        client, _ = authenticated_client
        response = client.post("/api/v1/auth/change-password", json={
            "old_password": "WrongOldPassword123",
            "new_password": "NewPassword123"
        })
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST
