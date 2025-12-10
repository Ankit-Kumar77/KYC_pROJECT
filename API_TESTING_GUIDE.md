# 🧪 API Testing Guide

This guide provides comprehensive examples for testing all API endpoints in the KYC system.

## Prerequisites
- Server running at `http://localhost:5000`
- `curl` installed (or use Postman/any API client)

---

## Health & Status Endpoints

### Health Check ✅ NEW
```bash
curl -X GET http://localhost:5000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "analyzer_initialized": true,
  "predictor_initialized": true,
  "kyc_records": 0
}
```

---

## Analytics Endpoints

### Get Summary Statistics
```bash
curl -X GET http://localhost:5000/api/stats
```

**Expected Response:**
```json
{
  "total_customers": 400,
  "successful_kyc": 40,
  "failed_kyc": 360,
  "success_rate": 10.0,
  "failure_rate": 90.0,
  "avg_failure_rate": 0.2313,
  "avg_time_taken": 30.25,
  "max_time_taken": 48,
  "avg_attempts": 2.41,
  "max_attempts_exceeded": 14
}
```

### Get Stage Analysis
```bash
curl -X GET http://localhost:5000/api/stage-analysis
```

### Get Error Analysis
```bash
curl -X GET http://localhost:5000/api/error-analysis
```

### Get Bottlenecks
```bash
curl -X GET http://localhost:5000/api/bottlenecks
```

### Get Recommendations
```bash
curl -X GET http://localhost:5000/api/recommendations
```

---

## KYC Process Endpoints

### 1. Start KYC Process

**With Customer ID:**
```bash
curl -X POST http://localhost:5000/api/kyc/start \
  -H "Content-Type: application/json" \
  -d '{"customer_id": "CUST1234567"}'
```

**Auto-generate Customer ID:**
```bash
curl -X POST http://localhost:5000/api/kyc/start \
  -H "Content-Type: application/json" \
  -d '{}'
```

**Expected Response:**
```json
{
  "customer_id": "CUST1234567",
  "status": "success",
  "message": "KYC process started",
  "current_stage": "Select Document Type"
}
```

### 2. Check Duplicate
```bash
curl -X POST http://localhost:5000/api/kyc/check-duplicate \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST1234567",
    "document_id": "AADHAAR123456"
  }'
```

**Expected Response (No Duplicate):**
```json
{
  "is_duplicate": false,
  "message": "Document is unique",
  "action": "proceed"
}
```

**Expected Response (Duplicate Found):**
```json
{
  "is_duplicate": true,
  "message": "KYC document already exists in database",
  "action": "retry_with_different_document"
}
```

### 3. Process KYC Stage
```bash
curl -X POST http://localhost:5000/api/kyc/stage \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST1234567",
    "stage": "Document Scan",
    "document_type": "aadhar"
  }'
```

**Expected Response (Success):**
```json
{
  "status": "success",
  "stage": "Document Scan",
  "next_stage": "Upload Document",
  "processing_time": 32,
  "attempts": 1,
  "prediction": {
    "dropout_probability": 0.45,
    "risk_level": "Medium",
    "recommendation": "Show scanning tips and guidelines"
  },
  "message": "Stage Document Scan completed successfully"
}
```

**Expected Response (Failure):**
```json
{
  "status": "failed",
  "stage": "Document Scan",
  "error": "Please scan the correct document",
  "attempts": 1,
  "remaining_attempts": 2,
  "processing_time": 28,
  "prediction": {...},
  "next_action": "retry"
}
```

### 4. Get KYC Status
```bash
curl -X GET http://localhost:5000/api/kyc/status/CUST1234567
```

**Expected Response:**
```json
{
  "customer_id": "CUST1234567",
  "status": "in_progress",
  "current_stage": "Upload Document",
  "stage_attempts": {
    "Select Document Type": 1,
    "Document Scan": 2,
    "Upload Document": 0,
    "KYC Check": 0
  },
  "stages_completed": ["Select Document Type", "Document Scan"],
  "start_time": "2025-12-10T20:30:00",
  "stage_times": {
    "Select Document Type": 18,
    "Document Scan": 32
  },
  "documents": {}
}
```

---

## ML Prediction Endpoint

### Predict Dropout Probability

**Valid Request:**
```bash
curl -X POST http://localhost:5000/api/predict-dropout \
  -H "Content-Type: application/json" \
  -d '{
    "stage": "Document Scan",
    "attempt_count": 2,
    "failure_percentage": 0.35,
    "time_taken": 39
  }'
```

**Expected Response:**
```json
{
  "dropout_probability": 0.72,
  "risk_level": "High",
  "recommendation": "⚠️ HIGH RISK: Immediate intervention needed | Show scanning tips and guidelines"
}
```

---

## Error Testing (NEW - Improved Error Handling)

### Test Invalid JSON
```bash
curl -X POST http://localhost:5000/api/kyc/start \
  -H "Content-Type: text/plain" \
  -d 'not json'
```

**Expected Response:**
```json
{
  "error": "Request must be JSON"
}
```

### Test Missing Required Field
```bash
curl -X POST http://localhost:5000/api/kyc/stage \
  -H "Content-Type: application/json" \
  -d '{"customer_id": "TEST123"}'
```

**Expected Response:**
```json
{
  "error": "stage is required"
}
```

### Test Invalid Stage Name
```bash
curl -X POST http://localhost:5000/api/kyc/stage \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST123",
    "stage": "Invalid Stage Name"
  }'
```

**Expected Response:**
```json
{
  "error": "Invalid stage. Must be one of: Select Document Type, Document Scan, Upload Document, KYC Check"
}
```

### Test Invalid Data Range
```bash
curl -X POST http://localhost:5000/api/predict-dropout \
  -H "Content-Type: application/json" \
  -d '{
    "stage": "Document Scan",
    "attempt_count": 100,
    "failure_percentage": 0.35,
    "time_taken": 39
  }'
```

**Expected Response:**
```json
{
  "error": "attempt_count must be between 1 and 10"
}
```

### Test Customer Not Found
```bash
curl -X GET http://localhost:5000/api/kyc/status/NONEXISTENT
```

**Expected Response:**
```json
{
  "error": "Customer ID not found"
}
```

---

## Complete KYC Flow Example

Here's a complete flow from start to finish:

```bash
# 1. Start KYC
CUSTOMER_ID=$(curl -s -X POST http://localhost:5000/api/kyc/start \
  -H "Content-Type: application/json" \
  -d '{}' | jq -r '.customer_id')

echo "Started KYC for: $CUSTOMER_ID"

# 2. Process Stage 1
curl -X POST http://localhost:5000/api/kyc/stage \
  -H "Content-Type: application/json" \
  -d "{
    \"customer_id\": \"$CUSTOMER_ID\",
    \"stage\": \"Select Document Type\",
    \"document_type\": \"aadhar\"
  }"

# 3. Process Stage 2
curl -X POST http://localhost:5000/api/kyc/stage \
  -H "Content-Type: application/json" \
  -d "{
    \"customer_id\": \"$CUSTOMER_ID\",
    \"stage\": \"Document Scan\",
    \"document_type\": \"aadhar\"
  }"

# 4. Process Stage 3
curl -X POST http://localhost:5000/api/kyc/stage \
  -H "Content-Type: application/json" \
  -d "{
    \"customer_id\": \"$CUSTOMER_ID\",
    \"stage\": \"Upload Document\",
    \"document_type\": \"aadhar\"
  }"

# 5. Process Stage 4
curl -X POST http://localhost:5000/api/kyc/stage \
  -H "Content-Type: application/json" \
  -d "{
    \"customer_id\": \"$CUSTOMER_ID\",
    \"stage\": \"KYC Check\",
    \"document_type\": \"aadhar\"
  }"

# 6. Check final status
curl -X GET http://localhost:5000/api/kyc/status/$CUSTOMER_ID
```

---

## Postman Collection

You can import these as Postman requests:

1. **Health Check** - GET http://localhost:5000/health
2. **Stats** - GET http://localhost:5000/api/stats
3. **Start KYC** - POST http://localhost:5000/api/kyc/start
4. **Process Stage** - POST http://localhost:5000/api/kyc/stage
5. **Predict Dropout** - POST http://localhost:5000/api/predict-dropout

---

## Testing Checklist

- [ ] Health endpoint returns 200
- [ ] Stats endpoint returns valid data
- [ ] Can start KYC with auto-generated ID
- [ ] Can start KYC with custom ID
- [ ] Invalid JSON returns 400
- [ ] Missing fields return clear errors
- [ ] Invalid values return validation errors
- [ ] Stage processing works
- [ ] Dropout prediction works
- [ ] Status retrieval works
- [ ] Error messages are clear
- [ ] Logs show in console

---

## Expected HTTP Status Codes

| Code | Meaning | When |
|------|---------|------|
| 200 | OK | Successful GET/operation |
| 400 | Bad Request | Invalid JSON or validation error |
| 404 | Not Found | Customer ID not found |
| 409 | Conflict | Duplicate KYC attempt |
| 500 | Server Error | Internal server error |

---

## Notes

✅ All endpoints now have comprehensive error handling
✅ All POST endpoints validate input
✅ Error messages are descriptive
✅ HTTP status codes are appropriate
✅ Logs appear in console for debugging

Happy Testing! 🧪
