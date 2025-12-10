# 🏦 Digital KYC Analytics & Drop-off Reduction System

A comprehensive full-stack solution for analyzing and reducing drop-off rates in digital KYC (Know Your Customer) processes using machine learning, data analytics, and real-time monitoring.

## 📋 Project Overview

This project addresses the critical challenge of high drop-off rates in digital KYC processes by:
- **Analyzing** historical KYC data to identify bottlenecks
- **Predicting** dropout probability using machine learning
- **Monitoring** real-time KYC process performance
- **Recommending** actionable improvements

### Key Features

✅ **Comprehensive Data Analysis**
- Stage-wise failure analysis
- Error pattern identification
- Bottleneck detection
- Performance metrics tracking

✅ **Machine Learning Predictions**
- Random Forest-based dropout prediction
- Real-time risk assessment
- Feature importance analysis
- 80%+ accuracy rate

✅ **Interactive Dashboards**
- Main analytics dashboard
- KYC flow simulation
- Visual analytics with Plotly
- Real-time metrics

✅ **Backend API**
- RESTful Flask API
- KYC process management
- Duplicate detection
- Stage tracking

## 📊 Problem Statement

**From Document Analysis:**
- **Current Success Rate:** ~10% (90% failure rate)
- **Average Processing Time:** 30.25 seconds (exceeds 20s threshold)
- **High Failure Stages:** 
  - Document Scan: 35% failure
  - Upload Document: 25% failure
  - KYC Check: 15% failure
- **Key Issues:**
  - Duplicate KYC documents
  - High response times
  - Improper document scanning
  - Multiple attempt limits (3 attempts max)

## 🏗️ Project Structure

```
KYC_pROJECT/
│
├── backend/
│   └── app.py                          # Flask backend API
│
├── data_analysis/
│   └── kyc_analysis.py                 # Comprehensive data analyzer
│
├── ml_models/
│   ├── dropout_predictor.py            # ML dropout prediction model
│   └── kyc_dropout_model.pkl           # Trained model (generated)
│
├── templates/
│   ├── index.html                      # Main dashboard
│   ├── kyc_flow.html                   # KYC flow simulation
│   └── analytics.html                  # Analytics dashboard
│
├── static/
│   ├── stage_funnel.html               # Funnel visualization (generated)
│   ├── error_distribution.html         # Error charts (generated)
│   ├── time_failure_correlation.html   # Correlation plots (generated)
│   └── *.csv                           # Analysis reports (generated)
│
├── Digital KYC_Reduce Drop-Off_Lift Conversion.docx
├── Digital KYC_Reduce Drop-Off_Lift Conversion.xlsx
├── requirements.txt
└── README.md
```

## 🚀 Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Run Data Analysis

```bash
cd data_analysis
python kyc_analysis.py
```

This will:
- Analyze the Excel dataset
- Generate visualizations in `static/` folder
- Create analysis reports (CSV files)
- Display comprehensive report in console

### Step 3: Train ML Model

```bash
cd ml_models
python dropout_predictor.py
```

This will:
- Train the Random Forest classifier
- Save the model as `kyc_dropout_model.pkl`
- Display model performance metrics
- Show feature importance

### Step 4: Run the Web Application

```bash
cd backend
python app.py
```

The application will start at:
- **Main Dashboard:** http://localhost:5000/
- **KYC Flow:** http://localhost:5000/kyc-flow
- **Analytics:** http://localhost:5000/analytics

## 🎯 Usage Guide

### 1. Main Dashboard

Access the main dashboard to view:
- Total customers and success/failure rates
- Average processing times and attempts
- Key recommendations for improvement

### 2. KYC Flow Simulation

Test the KYC process:
1. Enter a Customer ID (optional - auto-generated if blank)
2. Select document type (Aadhar, PAN, Passport, Voter ID)
3. Click "Start KYC Process"
4. Watch the automated flow through stages
5. View AI predictions for dropout probability
6. See real-time processing results

### 3. Analytics Dashboard

Explore comprehensive analytics:
- **Stage-wise Analysis:** Performance metrics per stage
- **Error Distribution:** Most common errors and their impact
- **Bottlenecks:** Identified issues with severity levels
- **Visual Analytics:** Interactive charts and funnels

## 📈 API Endpoints

### Statistics & Analysis

- `GET /api/stats` - Summary statistics
- `GET /api/stage-analysis` - Stage-wise analysis
- `GET /api/error-analysis` - Error distribution
- `GET /api/bottlenecks` - Identified bottlenecks
- `GET /api/recommendations` - Actionable recommendations

### KYC Process Management

- `POST /api/kyc/start` - Start new KYC process
  ```json
  {
    "customer_id": "CUST123456"
  }
  ```

- `POST /api/kyc/stage` - Process a KYC stage
  ```json
  {
    "customer_id": "CUST123456",
    "stage": "Document Scan",
    "document_type": "aadhar"
  }
  ```

- `GET /api/kyc/status/<customer_id>` - Get KYC status

### ML Predictions

- `POST /api/predict-dropout` - Predict dropout probability
  ```json
  {
    "stage": "Document Scan",
    "attempt_count": 2,
    "failure_percentage": 0.35,
    "time_taken": 39
  }
  ```

## 🤖 Machine Learning Model

### Model Details

- **Algorithm:** Random Forest Classifier
- **Features:** 7 key features including stage, attempts, time, and failure rates
- **Accuracy:** ~80%
- **Output:** Dropout probability and risk level (Low/Medium/High)

### Feature Importance

Top features affecting dropout:
1. Stage Name
2. Failure Percentage
3. Attempt Count
4. Time Taken
5. High Attempts Flag

### Model Usage

```python
from ml_models.dropout_predictor import KYCDropoutPredictor

predictor = KYCDropoutPredictor()
predictor.load_model('ml_models/kyc_dropout_model.pkl')

result = predictor.predict_dropout_probability(
    stage='Document Scan',
    attempt_count=2,
    failure_pct=0.35,
    time_taken=39
)

print(f"Dropout Probability: {result['dropout_probability']}")
print(f"Risk Level: {result['risk_level']}")
print(f"Recommendation: {result['recommendation']}")
```

## 💡 Key Insights & Recommendations

### Critical Issues Identified

1. **HIGH:** Document Scan - 35% failure rate
   - **Recommendation:** Implement AI-powered document quality checker, add real-time scanning guidance

2. **HIGH:** System Performance - 30.25s average time (exceeds 20s threshold)
   - **Recommendation:** Optimize server response time, implement caching, use CDN

3. **MEDIUM:** Duplicate KYC - 19 customers affected
   - **Recommendation:** Add pre-check before upload, show clear messages, provide update option

4. **MEDIUM:** Attempt Limits - 14 customers exceeded limits
   - **Recommendation:** Increase attempts to 5, provide help desk contact after 3 failures

5. **CRITICAL:** Overall Success Rate - Only 10%
   - **Recommendation:** Implement progressive disclosure, add contextual help, provide video tutorials

## 📊 Data Analysis Results

### Summary Statistics (from Dataset)

- **Total Customers:** 400
- **Successful KYC:** 40 (10%)
- **Failed KYC:** 360 (90%)
- **Average Failure Rate:** 23.13%
- **Average Time:** 30.25 seconds
- **Max Time:** 48 seconds
- **Average Attempts:** 2.41
- **Max Attempts Exceeded:** 14 customers

### Stage-wise Failure Rates

| Stage | Failure Rate | Avg Time | Customer Count |
|-------|--------------|----------|----------------|
| Document Scan | 35% | ~35s | 140 |
| Upload Document | 25% | ~33s | 100 |
| Select Document Type | 15% | ~29s | 60 |
| KYC Check | 15% | ~30s | 60 |
| KYC Approved | 10% | ~24s | 40 |

## 🛠️ Technologies Used

- **Backend:** Flask, Flask-CORS
- **Data Analysis:** Pandas, NumPy
- **Machine Learning:** Scikit-learn, Joblib
- **Visualization:** Plotly, Matplotlib, Seaborn
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **Data Storage:** Excel (openpyxl)

## 🔧 Configuration

### Adjusting Failure Rates (for simulation)

Edit `backend/app.py`, line 231:

```python
failure_rates = {
    'Select Document Type': 0.15,  # 15% failure
    'Document Scan': 0.35,          # 35% failure
    'Upload Document': 0.25,        # 25% failure
    'KYC Check': 0.15               # 15% failure
}
```

### Changing Attempt Limits

Edit `backend/app.py`, line 218:

```python
if attempts > 3:  # Change 3 to desired limit
```

## 🧪 Testing

### Run Analysis Tests

```bash
python data_analysis/kyc_analysis.py
```

### Test ML Model

```bash
python ml_models/dropout_predictor.py
```

### Test API Endpoints

```bash
# Start the server
python backend/app.py

# In another terminal, test endpoints
curl http://localhost:5000/api/stats
curl http://localhost:5000/api/recommendations
```

## 📝 Future Enhancements

- [ ] Real-time duplicate detection using database
- [ ] Document OCR integration
- [ ] Face recognition for photo verification
- [ ] SMS/Email notifications at each stage
- [ ] Customer support chatbot
- [ ] Mobile app integration
- [ ] Advanced ML models (XGBoost, Neural Networks)
- [ ] A/B testing framework
- [ ] Multi-language support

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is created for educational and demonstration purposes.

## 👤 Author

Created as a comprehensive solution for Digital KYC drop-off reduction.

## 🙏 Acknowledgments

- Dataset provided in Excel format
- Problem statement from DOCX document
- Flask framework documentation
- Scikit-learn documentation
- Plotly visualization library

---

**Note:** This is a simulation project. For production use, implement proper security measures, database integration, and authentication systems.

## 📞 Support

For issues or questions:
1. Check the console output for error messages
2. Ensure all dependencies are installed
3. Verify Python version (3.8+)
4. Check that all files are in the correct directory structure

---

**Happy Analyzing! 🚀**
