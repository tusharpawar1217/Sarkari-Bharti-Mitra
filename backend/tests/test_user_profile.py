"""
Unit Tests - User Profile Module
"""
import pytest
from fastapi import status


class TestUserProfile:
    """Test user profile management."""
    
    def test_create_profile(self, authenticated_client, test_profile_data):
        """Test creating user profile."""
        client, _ = authenticated_client
        response = client.post("/api/v1/users/me/profile", json=test_profile_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["date_of_birth"] == test_profile_data["date_of_birth"]
        assert data["category"] == test_profile_data["category"]
        assert data["highest_qualification"] == test_profile_data["highest_qualification"]
    
    def test_get_profile(self, authenticated_client, test_profile_data):
        """Test retrieving user profile."""
        client, _ = authenticated_client
        
        # Create profile first
        client.post("/api/v1/users/me/profile", json=test_profile_data)
        
        # Get profile
        response = client.get("/api/v1/users/me/profile")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] is not None
        assert "profile" in data
        if data["profile"]:
            assert data["profile"]["category"] == test_profile_data["category"]
    
    def test_update_profile(self, authenticated_client, test_profile_data):
        """Test updating user profile."""
        client, _ = authenticated_client
        
        # Create profile
        client.post("/api/v1/users/me/profile", json=test_profile_data)
        
        # Update profile
        updated_data = test_profile_data.copy()
        updated_data["city"] = "Pune"
        updated_data["percentage"] = 80.0
        
        response = client.post("/api/v1/users/me/profile", json=updated_data)
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["city"] == "Pune"
        assert data["percentage"] == 80.0
    
    def test_profile_without_auth(self, client, test_profile_data):
        """Test accessing profile without authentication."""
        response = client.post("/api/v1/users/me/profile", json=test_profile_data)
        
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestUserDocuments:
    """Test user document management."""
    
    def test_upload_document(self, authenticated_client):
        """Test document upload."""
        client, _ = authenticated_client
        
        # Create a test file
        files = {
            "file": ("test_aadhar.pdf", b"fake pdf content", "application/pdf")
        }
        
        response = client.post(
            "/api/v1/users/me/documents?document_type=aadhar",
            files=files
        )
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["document_type"] == "aadhar"
        assert data["document_name"] == "test_aadhar.pdf"
        assert data["is_verified"] is False
    
    def test_get_documents(self, authenticated_client):
        """Test retrieving user documents."""
        client, _ = authenticated_client
        
        response = client.get("/api/v1/users/me/documents")
        
        assert response.status_code == status.HTTP_200_OK
        assert isinstance(response.json(), list)
    
    def test_upload_invalid_document_type(self, authenticated_client):
        """Test uploading document with invalid type."""
        client, _ = authenticated_client
        
        files = {
            "file": ("test.pdf", b"fake content", "application/pdf")
        }
        
        response = client.post(
            "/api/v1/users/me/documents?document_type=invalid_type",
            files=files
        )
        
        assert response.status_code == status.HTTP_400_BAD_REQUEST


class TestSavedJobs:
    """Test saved jobs functionality."""
    
    def test_save_job(self, authenticated_client):
        """Test saving a job."""
        client, _ = authenticated_client
        
        response = client.post("/api/v1/users/me/saved-jobs", json={
            "document_id": "test_job_123",
            "notes": "Interesting position"
        })
        
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["document_id"] == "test_job_123"
        assert data["notes"] == "Interesting position"
        assert data["is_applied"] is False
    
    def test_get_saved_jobs(self, authenticated_client):
        """Test retrieving saved jobs."""
        client, _ = authenticated_client
        
        # Save a job first
        client.post("/api/v1/users/me/saved-jobs", json={
            "document_id": "test_job_456"
        })
        
        response = client.get("/api/v1/users/me/saved-jobs")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
    
    def test_update_saved_job(self, authenticated_client):
        """Test updating saved job status."""
        client, _ = authenticated_client
        
        # Save a job
        save_response = client.post("/api/v1/users/me/saved-jobs", json={
            "document_id": "test_job_789"
        })
        job_id = save_response.json()["id"]
        
        # Update status
        response = client.patch(f"/api/v1/users/me/saved-jobs/{job_id}", json={
            "is_applied": True,
            "application_number": "APP123456"
        })
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["is_applied"] is True
        assert data["application_number"] == "APP123456"
    
    def test_delete_saved_job(self, authenticated_client):
        """Test deleting a saved job."""
        client, _ = authenticated_client
        
        # Save a job
        save_response = client.post("/api/v1/users/me/saved-jobs", json={
            "document_id": "test_job_delete"
        })
        job_id = save_response.json()["id"]
        
        # Delete
        response = client.delete(f"/api/v1/users/me/saved-jobs/{job_id}")
        
        assert response.status_code == status.HTTP_200_OK
        assert "deleted" in response.json()["message"].lower()
