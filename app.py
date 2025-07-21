from flask import Flask, request, jsonify, send_file
import requests
import logging
from functools import wraps
from config import BEARER_TOKEN, API_KEY, ALLOWED_EXTENSIONS
import os
import tempfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

def authenticate_user(auth_header):
    """
    Simple authentication - just check if Authorization header exists
    This is dummy code - replace with your actual authentication logic
    """
    if auth_header:
        logger.info("Valid authentication header provided")
        return True
    else:
        logger.warning("No authentication header provided")
        return False

def require_auth(f):
    """Decorator to require authentication for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Use the validate_any_auth_method function to check all auth methods
        is_valid, auth_method_used, error_message = validate_any_auth_method(request.headers)
        
        if not is_valid:
            logger.warning(f"Unauthorized access attempt from {request.remote_addr}: {error_message}")
            return jsonify({
                'error': 'Unauthorized',
                'message': error_message,
                'available_methods': ['Bearer token', 'API key'],
                'status_code': 401
            }), 401
        
        return f(*args, **kwargs)
    return decorated_function

def get_file_extension(filename):
    """Get file extension from filename"""
    return os.path.splitext(filename)[1].lower()

def is_safe_path(requested_path):
    """Check if the requested path is safe"""
    # Basic path validation - ensure no directory traversal
    if '..' in requested_path or requested_path.startswith('/'):
        return False
    return True

def validate_any_auth_method(request_headers):
    """
    Validate that AT LEAST ONE authentication method is present and valid
    Returns (is_valid, auth_method_used, error_message)
    """
    # Check Bearer Token
    auth_header = request_headers.get('Authorization', '')
    if auth_header and auth_header.startswith('Bearer '):
        token_value = auth_header[7:]  # Remove 'Bearer ' prefix
        if token_value == BEARER_TOKEN:
            return True, 'Bearer token', None
    
    # Check API Key
    api_key = request_headers.get('X-API-Key', '')
    if api_key and api_key == API_KEY:
        return True, 'API key', None
    
    # If we get here, no valid authentication method was found
    provided_methods = []
    if auth_header:
        provided_methods.append('Bearer token (invalid)')
    if api_key:
        provided_methods.append('API key (invalid)')
    
    if provided_methods:
        error_msg = f"Invalid authentication methods provided: {', '.join(provided_methods)}"
    else:
        error_msg = "No authentication method provided. Please provide at least one of: Bearer token or API key"
    
    return False, None, error_msg

def get_auth_headers():
    """
    Get authentication headers based on config - use any available method
    """
    headers = {}
    
    # Use any available authentication method
    if BEARER_TOKEN and BEARER_TOKEN != "your-bearer-token-here":
        headers['Authorization'] = f"Bearer {BEARER_TOKEN}"
    elif API_KEY and API_KEY != "your-api-key-here":
        headers['X-API-Key'] = API_KEY
    
    return headers

@app.route('/<path:file_path>')
@require_auth
def serve_file(file_path):
    """
    Serve files with authentication - any ONE auth method is sufficient
    
    Expected URL format: /prod-budi-app-assets/app_b60f866a813a4e1789279a2f0e8e27fb/attachments/32e2bab4-05ee-4c38-a704-b1b8981b4e22.jpg
    """
    try:
        # Validate file path
        if not file_path:
            logger.error("Empty file path provided")
            return jsonify({
                'error': 'Bad Request',
                'message': 'File path is required',
                'status_code': 400
            }), 400
        
        # Security check - ensure the file path is safe
        if not is_safe_path(file_path):
            logger.warning(f"Attempted path traversal attack: {file_path}")
            return jsonify({
                'error': 'Forbidden',
                'message': 'Invalid file path',
                'status_code': 403
            }), 403
        
        # Check if file extension is allowed
        file_extension = get_file_extension(file_path)
        if file_extension not in ALLOWED_EXTENSIONS:
            logger.warning(f"Attempted access to disallowed file type: {file_extension}")
            return jsonify({
                'error': 'Forbidden',
                'message': f'File type {file_extension} is not allowed',
                'status_code': 403
            }), 403
        
        # Authentication is already checked by @require_auth decorator
        # Get the auth method that was used (we'll determine this again for the response)
        is_valid, auth_method_used, _ = validate_any_auth_method(request.headers)
        
        # Get authentication headers for external request
        auth_headers = get_auth_headers()
        
        if not auth_headers:
            logger.error("No authentication credentials configured")
            return jsonify({
                'error': 'Configuration Error',
                'message': 'No authentication credentials configured in config.py',
                'status_code': 500
            }), 500
        
        # Construct the full URL
        if file_path.startswith('http'):
            # If it's already a full URL
            file_url = file_path
        else:
            # If it's just a path, prepend the base URL
            base_url = "https://forms.utns.staging.digiheritage.com.my"
            file_url = f"{base_url}/{file_path}"
        
        logger.info(f"Attempting to fetch file: {file_url} using {auth_method_used}")
        
        # Fetch file with authentication headers
        response = requests.get(file_url, headers=auth_headers, stream=True, timeout=30)
        
        # Authentication check - return simple yes/no response
        if response.status_code == 200:
            logger.info(f"Authentication successful for file: {file_path} using {auth_method_used}")
            return jsonify({
                'status': 'yes',
                'message': f'Authentication successful using {auth_method_used}',
                'file_path': file_path,
                'auth_method_used': auth_method_used,
                'status_code': 200
            }), 200
        elif response.status_code == 401:
            logger.warning(f"Authentication failed for file: {file_path}")
            return jsonify({
                'status': 'no',
                'message': 'Authentication failed - invalid credentials for external service',
                'file_path': file_path,
                'status_code': 401
            }), 401
        elif response.status_code == 403:
            logger.warning(f"Access denied for file: {file_path}")
            return jsonify({
                'status': 'no',
                'message': 'Access denied to this file by external service',
                'file_path': file_path,
                'status_code': 403
            }), 403
        elif response.status_code == 404:
            logger.warning(f"File not found: {file_path}")
            return jsonify({
                'status': 'no',
                'message': 'File not found',
                'file_path': file_path,
                'status_code': 404
            }), 404
        else:
            logger.error(f"HTTP error: {response.status_code}")
            return jsonify({
                'status': 'no',
                'message': f'Failed to fetch file: {response.status_code}',
                'file_path': file_path,
                'status_code': response.status_code
            }), response.status_code
            
    except requests.exceptions.ConnectionError:
        logger.error(f"Connection error for file: {file_path}")
        return jsonify({
            'status': 'no',
            'message': 'Cannot connect to file server',
            'file_path': file_path,
            'status_code': 503
        }), 503
    except requests.exceptions.Timeout:
        logger.error(f"Timeout error for file: {file_path}")
        return jsonify({
            'status': 'no',
            'message': 'Request timed out',
            'file_path': file_path,
            'status_code': 504
        }), 504
    except Exception as e:
        logger.error(f"Error serving file {file_path}: {str(e)}")
        return jsonify({
            'status': 'no',
            'message': 'An error occurred while processing the request',
            'file_path': file_path,
            'status_code': 500
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'error': 'Not Found',
        'message': 'The requested resource was not found',
        'status_code': 404
    }), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        'error': 'Internal Server Error',
        'message': 'An internal server error occurred',
        'status_code': 500
    }), 500

if __name__ == '__main__':
    # For development - use a more secure setup in production
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    ) 