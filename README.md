# File Gateway Service

A Flask microservice that acts as a secure file gateway service.

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd FGS_Budi
   ```

2. **Create and activate virtual environment:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure authentication:**
   Edit `config.py` to set your authentication credentials:
   ```python
   BEARER_TOKEN = "your-bearer-token-here"
   API_KEY = "your-api-key-here"
   ```

5. **Run the service:**
   ```bash
   python app.py
   ```
## Testing

### Option 1: Automated Testing (Recommended)

# Run all tests
pytest test_auth.py -v

### Option 2: Manual Testing with curl

If you prefer manual testing, use these curl commands (Required 2 terminals) :

```bash
# Test 1: No authentication (should fail)
curl http://localhost:5000/prod-budi-app-assets/app_5b0e47f19e4e48aeaabf3736f2fd077a/attachments/82c5f8cd-6c24-4eef-8075-403753d731ba.png

# Test 2: Valid Bearer token (should succeed)
curl -H "Authorization: Bearer test123token" \
     http://localhost:5000/prod-budi-app-assets/app_5b0e47f19e4e48aeaabf3736f2fd077a/attachments/82c5f8cd-6c24-4eef-8075-403753d731ba.png

# Test 3: Valid API key (should succeed)
curl -H "X-API-Key: test-api-key-123" \
     http://localhost:5000/prod-budi-app-assets/app_5b0e47f19e4e48aeaabf3736f2fd077a/attachments/82c5f8cd-6c24-4eef-8075-403753d731ba.png

# Test 4: Invalid Bearer token (should fail)
curl -H "Authorization: Bearer invalid-token" \
     http://localhost:5000/prod-budi-app-assets/app_5b0e47f19e4e48aeaabf3736f2fd077a/attachments/82c5f8cd-6c24-4eef-8075-403753d731ba.png

# Test 5: Invalid API key (should fail)
curl -H "X-API-Key: invalid-api-key" \
     http://localhost:5000/prod-budi-app-assets/app_5b0e47f19e4e48aeaabf3736f2fd077a/attachments/82c5f8cd-6c24-4eef-8075-403753d731ba.png

# Test 6: Wrong API key format (should fail)
curl -H "X-API-Key: wrong-key-format" \
     http://localhost:5000/prod-budi-app-assets/app_5b0e47f19e4e48aeaabf3736f2fd077a/attachments/82c5f8cd-6c24-4eef-8075-403753d731ba.png

# Test 7: Empty API key (should fail)
curl -H "X-API-Key: " \
     http://localhost:5000/prod-budi-app-assets/app_5b0e47f19e4e48aeaabf3736f2fd077a/attachments/82c5f8cd-6c24-4eef-8075-403753d731ba.png
```
