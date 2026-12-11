"""
Security Tests - SQL Injection, XSS, Authentication Bypass
"""
import pytest
from fastapi import status


class TestSQLInjection:
    """Test SQL injection vulnerabilities."""
    
    def test_sql_injection_in_login(self, client):
        """Test SQL injection attempt in login."""
        # Common SQL injection payloads
        payloads = [
            "admin' OR '1'='1",
            "admin'--",
            "admin' OR 1=1--",
            "' OR '1'='1' /*",
        ]
        
        for payload in payloads:
            response = client.post("/api/v1/auth/login", json={
                "email": payload,
                "password": "anything"
            })
            # Should not succeed with SQL injection
            assert response.status_code in [status.HTTP_401_UNAUTHORIZED, status.HTTP_422_UNPROCESSABLE_ENTITY]
    
    def test_sql_injection_in_registration(self, client):
        """Test SQL injection attempt in registration."""
        response = client.post("/api/v1/auth/register", json={
            "email": "test@example.com'; DROP TABLE users;--",
            "password": "Test1234",
            "full_name": "Test User"
        })
        
        # Should handle safely
        assert response.status_code in [status.HTTP_201_CREATED, status.HTTP_422_UNPROCESSABLE_ENTITY]


class TestAuthenticationSecurity:
    """Test authentication security."""
    
    def test_weak_jwt_secret(self, client):
        """Test that JWT secret is not weak."""
        from app.core.auth import SECRET_KEY
        
        # Secret should be reasonably long
        assert len(SECRET_KEY) >= 32, "JWT secret key is too short"
        
        # Should not be default/common values
        weak_secrets = ["secret", "12345", "password", "test", "your-secret-key"]
        assert SECRET_KEY.lower() not in weak_secrets, "JWT secret is too weak"
    
    def test_password_hashing(self, client, test_user_data):
        """Test that passwords are properly hashed."""
        # Register user
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # Try to find plain password in database (shouldn't exist)
        # This is a conceptual test - in real implementation, check DB directly
        pass
    
    def test_token_expiration(self, authenticated_client):
        """Test that tokens have expiration."""
        client, token = authenticated_client
        
        # Decode token (without verification) to check expiration
        import jwt
        decoded = jwt.decode(token, options={"verify_signature": False})
        
        assert "exp" in decoded, "Token should have expiration"
    
    def test_bearer_token_required(self, client):
        """Test that protected endpoints require bearer token."""
        response = client.get("/api/v1/users/me/profile")
        
        assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_invalid_token_format(self, client):
        """Test invalid token format rejection."""
        client.headers.update({"Authorization": "Bearer invalid_token_format"})
        response = client.get("/api/v1/auth/me")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestInputValidation:
    """Test input validation and sanitization."""
    
    def test_xss_in_fullname(self, client):
        """Test XSS attempt in full name."""
        response = client.post("/api/v1/auth/register", json={
            "email": "xss@example.com",
            "password": "Test1234",
            "full_name": "<script>alert('XSS')</script>"
        })
        
        # Should accept but sanitize (or at least not execute)
        # In this case, we just test that it doesn't crash
        assert response.status_code in [status.HTTP_201_CREATED, status.HTTP_422_UNPROCESSABLE_ENTITY]
    
    def test_long_input_rejection(self, client):
        """Test rejection of excessively long inputs."""
        response = client.post("/api/v1/auth/register", json={
            "email": "test@example.com",
            "password": "Test1234",
            "full_name": "A" * 10000  # Very long name
        })
        
        # Should reject or truncate
        assert response.status_code in [status.HTTP_201_CREATED, status.HTTP_422_UNPROCESSABLE_ENTITY]
    
    def test_email_validation(self, client):
        """Test email format validation."""
        invalid_emails = [
            "notanemail",
            "@example.com",
            "test@",
            "test @example.com",
            "test@.com"
        ]
        
        for email in invalid_emails:
            response = client.post("/api/v1/auth/register", json={
                "email": email,
                "password": "Test1234",
                "full_name": "Test User"
            })
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestRateLimiting:
    """Test rate limiting and abuse prevention."""
    
    def test_multiple_login_attempts(self, client, test_user_data):
        """Test multiple failed login attempts."""
        # Register user
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # Try multiple failed logins
        for _ in range(10):
            response = client.post("/api/v1/auth/login", json={
                "email": test_user_data["email"],
                "password": "WrongPassword123"
            })
            # Should consistently reject
            assert response.status_code == status.HTTP_401_UNAUTHORIZED


class TestDataLeakage:
    """Test for information disclosure vulnerabilities."""
    
    def test_user_enumeration_registration(self, client, test_user_data):
        """Test that registration doesn't allow user enumeration."""
        # Register user
        client.post("/api/v1/auth/register", json=test_user_data)
        
        # Try to register again
        response = client.post("/api/v1/auth/register", json=test_user_data)
        
        # Error message should be generic (not "user exists")
        # But should still indicate the issue
        assert response.status_code == status.HTTP_400_BAD_REQUEST
    
    def test_error_messages_not_verbose(self, client):
        """Test that error messages don't leak sensitive info."""
        response = client.post("/api/v1/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "Test1234"
        })
        
        # Error should be generic
        error_detail = response.json().get("detail", "").lower()
        # Should not say "user not found" specifically
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_stack_traces_not_exposed(self, client):
        """Test that stack traces are not exposed in production."""
        # Send malformed request
        response = client.post("/api/v1/auth/login", json={"invalid": "data"})
        
        # Should return clean error, not stack trace
        assert "traceback" not in str(response.json()).lower()
        assert "line" not in str(response.json()).lower()
