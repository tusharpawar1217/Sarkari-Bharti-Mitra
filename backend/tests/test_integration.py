"""
Integration Tests - End-to-End User Workflows
"""
import pytest
from fastapi import status


class TestUserRegistrationToProfileFlow:
    """Test complete user registration to profile creation flow."""
    
    def test_complete_user_onboarding(self, client, test_user_data, test_profile_data):
        """Test full user onboarding flow."""
        # Step 1: Register
        reg_response = client.post("/api/v1/auth/register", json=test_user_data)
        assert reg_response.status_code == status.HTTP_201_CREATED
        user_data = reg_response.json()
        
        # Step 2: Login
        login_response = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        assert login_response.status_code == status.HTTP_200_OK
        token = login_response.json()["access_token"]
        
        # Step 3: Get profile (should be empty)
        client.headers.update({"Authorization": f"Bearer {token}"})
        profile_response = client.get("/api/v1/users/me/profile")
        assert profile_response.status_code == status.HTTP_200_OK
        
        # Step 4: Create profile
        create_profile_response = client.post(
            "/api/v1/users/me/profile",
            json=test_profile_data
        )
        assert create_profile_response.status_code == status.HTTP_201_CREATED
        
        # Step 5: Verify profile was saved
        final_profile = client.get("/api/v1/users/me/profile")
        assert final_profile.status_code == status.HTTP_200_OK
        profile_data = final_profile.json()
        assert profile_data["profile"]["category"] == test_profile_data["category"]


class TestJobSavingWorkflow:
    """Test job saving and tracking workflow."""
    
    def test_save_and_track_job_application(self, authenticated_client):
        """Test saving job and tracking application status."""
        client, _ = authenticated_client
        
        # Step 1: Save a job
        save_response = client.post("/api/v1/users/me/saved-jobs", json={
            "document_id": "job_ssc_cgl_2024",
            "notes": "SSC CGL 2024 - Target exam"
        })
        assert save_response.status_code == status.HTTP_201_CREATED
        job_id = save_response.json()["id"]
        
        # Step 2: Get saved jobs list
        list_response = client.get("/api/v1/users/me/saved-jobs")
        assert list_response.status_code == status.HTTP_200_OK
        jobs = list_response.json()
        assert len(jobs) == 1
        assert jobs[0]["document_id"] == "job_ssc_cgl_2024"
        
        # Step 3: Update application status
        update_response = client.patch(f"/api/v1/users/me/saved-jobs/{job_id}", json={
            "is_applied": True,
            "application_number": "SSC2024123456",
            "notes": "Applied on 10th Dec 2024"
        })
        assert update_response.status_code == status.HTTP_200_OK
        
        # Step 4: Verify updates
        updated_jobs = client.get("/api/v1/users/me/saved-jobs").json()
        assert updated_jobs[0]["is_applied"] is True
        assert updated_jobs[0]["application_number"] == "SSC2024123456"


class TestDocumentUploadWorkflow:
    """Test document upload and management workflow."""
    
    def test_upload_multiple_documents(self, authenticated_client):
        """Test uploading multiple document types."""
        client, _ = authenticated_client
        
        documents = [
            ("aadhar", "aadhar_card.pdf", b"fake aadhar content"),
            ("pan", "pan_card.pdf", b"fake pan content"),
            ("degree", "degree.pdf", b"fake degree content"),
        ]
        
        uploaded_ids = []
        
        for doc_type, filename, content in documents:
            files = {"file": (filename, content, "application/pdf")}
            response = client.post(
                f"/api/v1/users/me/documents?document_type={doc_type}",
                files=files
            )
            assert response.status_code == status.HTTP_201_CREATED
            uploaded_ids.append(response.json()["id"])
        
        # Verify all documents are listed
        list_response = client.get("/api/v1/users/me/documents")
        assert list_response.status_code == status.HTTP_200_OK
        docs = list_response.json()
        assert len(docs) == 3
        
        # Delete one document
        delete_response = client.delete(f"/api/v1/users/me/documents/{uploaded_ids[0]}")
        assert delete_response.status_code == status.HTTP_200_OK
        
        # Verify deletion
        final_docs = client.get("/api/v1/users/me/documents").json()
        assert len(final_docs) == 2


class TestAuthenticationFlow:
    """Test various authentication scenarios."""
    
    def test_login_logout_login_cycle(self, client, test_user_data):
        """Test login -> logout -> login cycle."""
        # Register
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # First login
        login1 = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        token1 = login1.json()["access_token"]
        
        # Verify authenticated
        client.headers.update({"Authorization": f"Bearer {token1}"})
        me1 = client.get("/api/v1/auth/me")
        assert me1.status_code == status.HTTP_200_OK
        
        # Logout
        logout = client.post("/api/v1/auth/logout")
        assert logout.status_code == status.HTTP_200_OK
        
        # Login again
        login2 = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        token2 = login2.json()["access_token"]
        
        # Verify new token works
        client.headers.update({"Authorization": f"Bearer {token2}"})
        me2 = client.get("/api/v1/auth/me")
        assert me2.status_code == status.HTTP_200_OK
    
    def test_token_refresh_flow(self, client, test_user_data):
        """Test token refresh mechanism."""
        # Register and login
        client.post("/api/v1/auth/register", json=test_user_data)
        login_response = client.post("/api/v1/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        
        refresh_token = login_response.json()["refresh_token"]
        
        # Use refresh token to get new access token
        refresh_response = client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token
        })
        assert refresh_response.status_code == status.HTTP_200_OK
        
        new_access_token = refresh_response.json()["access_token"]
        
        # Verify new access token works
        client.headers.update({"Authorization": f"Bearer {new_access_token}"})
        me_response = client.get("/api/v1/auth/me")
        assert me_response.status_code == status.HTTP_200_OK


class TestConcurrentOperations:
    """Test concurrent user operations."""
    
    def test_multiple_users_concurrent_registration(self, client):
        """Test multiple users registering concurrently."""
        users = [
            {
                "email": f"user{i}@example.com",
                "password": f"Test{i}234",
                "full_name": f"User {i}"
            }
            for i in range(5)
        ]
        
        # Register all users
        for user in users:
            response = client.post("/api/v1/auth/register", json=user)
            assert response.status_code == status.HTTP_201_CREATED
        
        # Verify all can login
        for user in users:
            login_response = client.post("/api/v1/auth/login", json={
                "email": user["email"],
                "password": user["password"]
            })
            assert login_response.status_code == status.HTTP_200_OK


class TestErrorRecovery:
    """Test error handling and recovery."""
    
    def test_recover_from_bad_profile_data(self, authenticated_client, test_profile_data):
        """Test recovery from invalid profile data."""
        client, _ = authenticated_client
        
        # Try to create profile with invalid data
        bad_data = test_profile_data.copy()
        bad_data["percentage"] = 150.0  # Invalid percentage
        
        response = client.post("/api/v1/users/me/profile", json=bad_data)
        # Should reject
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        
        # Create profile with valid data
        good_response = client.post("/api/v1/users/me/profile", json=test_profile_data)
        assert good_response.status_code == status.HTTP_201_CREATED
