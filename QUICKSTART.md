# 🚀 Quick Start Guide - Updated Version

## Prerequisites
- Python 3.8+ installed
- pip package manager

## Installation Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Verify Installation
```bash
# Check health after starting server
curl http://localhost:5000/health
```

### 3. Run the Application

#### Option A: Using Python directly
```bash
cd backend
python app.py
```

#### Option B: Using batch file (Windows)
```bash
start_server.bat
```

### 4. Access the Application
Open your browser and navigate to:
- **Main Dashboard**: http://localhost:5000/
- **KYC Flow Simulator**: http://localhost:5000/kyc-flow
- **Analytics Dashboard**: http://localhost:5000/analytics
- **Health Check**: http://localhost:5000/health

## First-Time Setup

### Generate Analysis Reports (Optional)
```bash
cd data_analysis
python kyc_analysis.py
```
This will generate:
- Visualizations in `static/` directory
- CSV reports with analysis results

### Train ML Model (Optional)
The model will be auto-trained on first run, but you can manually train it:
```bash
cd ml_models
python dropout_predictor.py
```

## Testing the Application

### Test Health Check
```bash
curl http://localhost:5000/health
```

Expected response:
```json
{
  "status": "healthy",
  "analyzer_initialized": true,
  "predictor_initialized": true,
  "kyc_records": 0
}
```

### Test KYC Flow
1. Go to http://localhost:5000/kyc-flow
2. Select a document type
3. Click "Start KYC Process"
4. Watch the automated flow

### Test API Endpoints

#### Get Statistics
```bash
curl http://localhost:5000/api/stats
```

#### Start KYC Process
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{"customer_id": "TEST123"}' \
  http://localhost:5000/api/kyc/start
```

#### Predict Dropout
```bash
curl -X POST -H "Content-Type: application/json" \
  -d '{
    "stage": "Document Scan",
    "attempt_count": 2,
    "failure_percentage": 0.35,
    "time_taken": 39
  }' \
  http://localhost:5000/api/predict-dropout
```

## Troubleshooting

### Issue: "Excel file not found"
**Solution**: Make sure you're running from the project root directory or the Excel file path is correct.

### Issue: "Analyzer not initialized"
**Solution**: Check that the Excel file exists and is readable. Check server logs for detailed errors.

### Issue: "Model not loading"
**Solution**: Delete `ml_models/kyc_dropout_model.pkl` and restart. The model will be retrained automatically.

### Issue: Port 5000 already in use
**Solution**: Change the port in `backend/app.py` line 527:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change to different port
```

## Logs and Debugging

The application now has comprehensive logging:
- Check console output for structured logs
- Log format: `timestamp - name - level - message`
- Error logs include stack traces

## What's New in This Version

✅ **Better Error Handling** - All endpoints have comprehensive error handling
✅ **Logging System** - Structured logging throughout the application
✅ **Input Validation** - API requests are validated before processing
✅ **Health Check** - Monitor system status via /health endpoint
✅ **Path Resolution** - Works from any directory
✅ **Better Error Messages** - Clear, actionable error messages

## Next Steps

1. ✅ Application is running
2. ✅ Test all endpoints
3. ✅ Review analytics dashboard
4. ✅ Test KYC flow simulation
5. ✅ Check logs for any warnings
6. 📖 Read BUGFIXES_AND_IMPROVEMENTS.md for detailed changes

## Need Help?

Check the following files:
- `README.md` - Complete project documentation
- `BUGFIXES_AND_IMPROVEMENTS.md` - All fixes and improvements
- Console logs - Detailed error messages and debugging info

Happy analyzing! 🎉
