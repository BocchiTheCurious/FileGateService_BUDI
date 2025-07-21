# File Gateway Service Configuration

# Service Configuration
HOST = "0.0.0.0"
PORT = 5000
DEBUG = True

# Authentication Settings
# You can use any of these authentication methods
BEARER_TOKEN = "test123token"
API_KEY = "test-api-key-123"

# Security Settings
ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.pdf', '.doc', '.docx', '.txt'}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

# Logging Settings
LOG_LEVEL = "INFO" 