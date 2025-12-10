@echo off
echo ================================================================================
echo  Digital KYC Analytics & Drop-off Reduction System
echo ================================================================================
echo.
echo Starting Flask server...
echo.
echo Dashboard will be available at:
echo   - Main Dashboard: http://localhost:5000/
echo   - KYC Flow: http://localhost:5000/kyc-flow
echo   - Analytics: http://localhost:5000/analytics
echo.
echo Press Ctrl+C to stop the server
echo ================================================================================
echo.

cd backend
python app.py
