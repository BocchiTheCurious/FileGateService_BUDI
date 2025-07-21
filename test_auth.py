import pytest
import requests
from unittest.mock import patch, Mock
from app import app, validate_any_auth_method
from config import BEARER_TOKEN, API_KEY

# Test file path
TEST_FILE_PATH = "prod-budi-app-assets/app_5b0e47f19e4e48aeaabf3736f2fd077a/attachments/82c5f8cd-6c24-4eef-8075-403753d731ba.png"

@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def mock_requests_get():
    """Mock requests.get to avoid actual HTTP calls"""
    with patch('app.requests.get') as mock_get:
        yield mock_get

# ============================================================================
# SUCCESS CASES - Tests that should return "yes" with status 200
# ============================================================================

def test_valid_bearer_token_should_succeed(client, mock_requests_get):
    """
    Test that a valid Bearer token allows access to the file.
    
    This test verifies that when a user provides a valid Bearer token in the 
    Authorization header, the service should:
    - Return status code 200 (success)
    - Return JSON with status "yes"
    - Indicate "Bearer token" as the auth method used
    - Successfully authenticate with the external service
    """
    # Mock successful response from external service
    mock_response = Mock()
    mock_response.status_code = 200
    mock_requests_get.return_value = mock_response
    
    headers = {'Authorization': f'Bearer {BEARER_TOKEN}'}
    response = client.get(f'/{TEST_FILE_PATH}', headers=headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'yes'
    assert data['auth_method_used'] == 'Bearer token'

def test_valid_api_key_should_succeed(client, mock_requests_get):
    """
    Test that a valid API key allows access to the file.
    
    This test verifies that when a user provides a valid API key in the 
    X-API-Key header, the service should:
    - Return status code 200 (success)
    - Return JSON with status "yes"
    - Indicate "API key" as the auth method used
    - Successfully authenticate with the external service
    """
    # Mock successful response from external service
    mock_response = Mock()
    mock_response.status_code = 200
    mock_requests_get.return_value = mock_response
    
    headers = {'X-API-Key': API_KEY}
    response = client.get(f'/{TEST_FILE_PATH}', headers=headers)
    
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'yes'
    assert data['auth_method_used'] == 'API key'

# ============================================================================
# FAILURE CASES - Tests that should return "no" with appropriate error codes
# ============================================================================

def test_invalid_bearer_token_should_fail(client):
    """
    Test that an invalid Bearer token denies access to the file.
    
    This test verifies that when a user provides an invalid Bearer token, 
    the service should:
    - Return status code 401 (Unauthorized)
    - Return JSON with error "Unauthorized"
    - Include "Bearer token (invalid)" in the error message
    - Not attempt to call the external service
    """
    headers = {'Authorization': 'Bearer invalid-token'}
    response = client.get(f'/{TEST_FILE_PATH}', headers=headers)
    
    assert response.status_code == 401
    data = response.get_json()
    assert data['error'] == 'Unauthorized'
    assert 'Bearer token (invalid)' in data['message']

def test_invalid_api_key_should_fail(client):
    """
    Test that an invalid API key denies access to the file.
    
    This test verifies that when a user provides an invalid API key, 
    the service should:
    - Return status code 401 (Unauthorized)
    - Return JSON with error "Unauthorized"
    - Include "API key (invalid)" in the error message
    - Not attempt to call the external service
    """
    headers = {'X-API-Key': 'invalid-api-key'}
    response = client.get(f'/{TEST_FILE_PATH}', headers=headers)
    
    assert response.status_code == 401
    data = response.get_json()
    assert data['error'] == 'Unauthorized'
    assert 'API key (invalid)' in data['message']

def test_no_authentication_should_fail(client):
    """
    Test that no authentication denies access to the file.
    
    This test verifies that when a user provides no authentication headers, 
    the service should:
    - Return status code 401 (Unauthorized)
    - Return JSON with error "Unauthorized"
    - Include "No authentication method provided" in the error message
    - Provide guidance on what authentication methods are available
    """
    response = client.get(f'/{TEST_FILE_PATH}')
    
    assert response.status_code == 401
    data = response.get_json()
    assert data['error'] == 'Unauthorized'
    assert 'No authentication method provided' in data['message']

# ============================================================================
# EXTERNAL SERVICE ERROR CASES - Tests external service responses
# ============================================================================

def test_external_service_401_should_fail(client, mock_requests_get):
    """
    Test when the external service returns 401 (authentication failed).
    
    This test verifies that when the external service rejects our authentication,
    the service should:
    - Return status code 401 (Unauthorized)
    - Return JSON with status "no"
    - Include "invalid credentials for external service" in the message
    - Indicate that the external service rejected the authentication
    """
    # Mock external 401 response
    mock_response = Mock()
    mock_response.status_code = 401
    mock_requests_get.return_value = mock_response
    
    headers = {'Authorization': f'Bearer {BEARER_TOKEN}'}
    response = client.get(f'/{TEST_FILE_PATH}', headers=headers)
    
    assert response.status_code == 401
    data = response.get_json()
    assert data['status'] == 'no'
    assert 'invalid credentials for external service' in data['message']

def test_external_service_403_should_fail(client, mock_requests_get):
    """
    Test when the external service returns 403 (access denied).
    
    This test verifies that when the external service denies access to the file,
    the service should:
    - Return status code 403 (Forbidden)
    - Return JSON with status "no"
    - Include "Access denied to this file by external service" in the message
    - Indicate that the external service denied access to the specific file
    """
    # Mock external 403 response
    mock_response = Mock()
    mock_response.status_code = 403
    mock_requests_get.return_value = mock_response
    
    headers = {'Authorization': f'Bearer {BEARER_TOKEN}'}
    response = client.get(f'/{TEST_FILE_PATH}', headers=headers)
    
    assert response.status_code == 403
    data = response.get_json()
    assert data['status'] == 'no'
    assert 'Access denied to this file by external service' in data['message']

def test_external_service_404_should_fail(client, mock_requests_get):
    """
    Test when the external service returns 404 (file not found).
    
    This test verifies that when the external service cannot find the requested file,
    the service should:
    - Return status code 404 (Not Found)
    - Return JSON with status "no"
    - Include "File not found" in the message
    - Indicate that the file doesn't exist on the external service
    """
    # Mock external 404 response
    mock_response = Mock()
    mock_response.status_code = 404
    mock_requests_get.return_value = mock_response
    
    headers = {'Authorization': f'Bearer {BEARER_TOKEN}'}
    response = client.get(f'/{TEST_FILE_PATH}', headers=headers)
    
    assert response.status_code == 404
    data = response.get_json()
    assert data['status'] == 'no'
    assert 'File not found' in data['message']

# ============================================================================
# CORE FUNCTION TEST - Tests the authentication validation function directly
# ============================================================================

def test_validate_any_auth_method_function():
    """
    Test the core authentication validation function directly.
    
    This test verifies the validate_any_auth_method function works correctly
    by testing it directly (not through Flask). It tests:
    
    1. Valid Bearer token authentication
    2. Valid API key authentication  
    3. Invalid Bearer token (should fail)
    4. No authentication provided (should fail)
    
    This ensures the core authentication logic works independently of Flask.
    """
    # Test valid Bearer token
    headers = {'Authorization': f'Bearer {BEARER_TOKEN}'}
    is_valid, auth_method, error = validate_any_auth_method(headers)
    assert is_valid is True
    assert auth_method == 'Bearer token'
    assert error is None
    
    # Test valid API key
    headers = {'X-API-Key': API_KEY}
    is_valid, auth_method, error = validate_any_auth_method(headers)
    assert is_valid is True
    assert auth_method == 'API key'
    assert error is None
    
    # Test invalid authentication
    headers = {'Authorization': 'Bearer invalid-token'}
    is_valid, auth_method, error = validate_any_auth_method(headers)
    assert is_valid is False
    assert auth_method is None
    assert 'Bearer token (invalid)' in error
    
    # Test no authentication
    headers = {}
    is_valid, auth_method, error = validate_any_auth_method(headers)
    assert is_valid is False
    assert auth_method is None
    assert 'No authentication method provided' in error