# 🏗️ System Architecture & Workflow Documentation

## 📊 Project Overview

The **Digital KYC Analytics & Drop-off Reduction System** is a full-stack application designed to analyze KYC (Know Your Customer) processes, predict dropout rates using machine learning, and provide actionable insights for improvement.

---

## 🏛️ System Architecture

### **Architecture Layers**

The system follows a **4-tier architecture**:

```
┌─────────────────────────────────────────────────────┐
│         PRESENTATION LAYER (Frontend)               │
├─────────────────────────────────────────────────────┤
│              API LAYER (Flask REST)                 │
├─────────────────────────────────────────────────────┤
│         BUSINESS LOGIC LAYER (Services)             │
├─────────────────────────────────────────────────────┤
│            DATA LAYER (Storage)                     │
└─────────────────────────────────────────────────────┘
```

---

### **Layer 1: Presentation Layer** 🎨

**Technology:** HTML5, CSS3, Vanilla JavaScript

#### Components:

1. **Main Dashboard** (`templates/index.html`)
   - Summary statistics display
   - Key recommendations
   - Navigation to other sections
   - Success/failure rate visualization

2. **KYC Flow Simulator** (`templates/kyc_flow.html`)
   - Interactive KYC process simulation
   - Real-time stage tracking
   - AI-powered dropout predictions
   - Document type selection
   - Progress indicators

3. **Analytics Dashboard** (`templates/analytics.html`)
   - Stage-wise performance analysis
   - Error distribution charts
   - Bottleneck identification
   - Interactive visualizations (Plotly)

#### Features:
- ✅ Responsive design
- ✅ Real-time updates via AJAX
- ✅ Visual feedback on actions
- ✅ Error message display

---

### **Layer 2: API Layer** 🔌

**Technology:** Flask, Flask-CORS

**Base URL:** `http://localhost:5000`

#### Endpoint Groups:

##### **1. Health & Status**
```
GET  /health                    - System health check
```

##### **2. Analytics APIs**
```
GET  /api/stats                 - Summary statistics
GET  /api/stage-analysis        - Stage-wise analysis
GET  /api/error-analysis        - Error distribution
GET  /api/bottlenecks           - Bottleneck identification
GET  /api/recommendations       - Improvement recommendations
```

##### **3. KYC Process APIs**
```
POST /api/kyc/start            - Start new KYC process
POST /api/kyc/stage            - Process a KYC stage
POST /api/kyc/check-duplicate  - Check for duplicate KYC
GET  /api/kyc/status/<id>      - Get KYC status
```

##### **4. Machine Learning API**
```
POST /api/predict-dropout      - Predict dropout probability
```

#### API Features:
- ✅ Comprehensive error handling
- ✅ Input validation on all POST endpoints
- ✅ Structured JSON responses
- ✅ Proper HTTP status codes
- ✅ CORS enabled for cross-origin requests
- ✅ Request logging

---

### **Layer 3: Business Logic Layer** 🧠

**Technology:** Python 3.8+

#### Components:

##### **1. KYC Analyzer** (`data_analysis/kyc_analysis.py`)

**Responsibilities:**
- Load and parse Excel data
- Perform statistical analysis
- Identify bottlenecks
- Generate recommendations
- Create visualizations

**Key Methods:**
```python
- get_summary_stats()          # Calculate overall statistics
- analyze_stages()             # Stage-wise performance
- analyze_errors()             # Error distribution
- identify_bottlenecks()       # Find problem areas
- generate_recommendations()   # Actionable insights
- visualize_stage_funnel()     # Create funnel chart
- visualize_error_distribution() # Error charts
```

**Outputs:**
- Summary statistics (JSON)
- Stage analysis dataframes
- HTML visualizations (Plotly)
- CSV reports

##### **2. Dropout Predictor** (`ml_models/dropout_predictor.py`)

**Responsibilities:**
- Train Random Forest classifier
- Predict dropout probability
- Assess risk levels
- Generate recommendations

**Key Methods:**
```python
- prepare_data()               # Data preprocessing
- train_model()                # Train ML model
- predict_dropout_probability() # Real-time predictions
- save_model() / load_model()  # Model persistence
```

**Features:**
- Random Forest with 100 estimators
- ~80% accuracy
- 7 key features
- Risk levels: Low, Medium, High
- Contextual recommendations

**Features Used:**
1. Stage Name (encoded)
2. Attempt Count
3. Failure Percentage
4. Time Taken (seconds)
5. Time Category (Fast/Medium/Slow)
6. Failure Category (Low/Medium/High)
7. High Attempts Flag

##### **3. KYC Process Manager** (`backend/app.py`)

**Responsibilities:**
- Manage KYC sessions
- Track stage progress
- Validate inputs
- Coordinate with analyzer and predictor
- Handle duplicate detection

**Key Functions:**
```python
- initialize_models()          # Load analyzer & predictor
- start_kyc()                  # Initialize KYC session
- process_stage()              # Process individual stages
- check_duplicate()            # Duplicate detection
- get_kyc_status()             # Status retrieval
```

**Session Management:**
- In-memory dictionary (for development)
- Customer ID generation
- Stage attempt tracking
- Timing measurements
- Status updates

---

### **Layer 4: Data Layer** 💾

#### Data Sources:

##### **1. Excel Data Source**
- **File:** `Digital KYC_Reduce Drop-Off_Lift Conversion.xlsx`
- **Format:** Excel with headers
- **Records:** 400 customer transactions
- **Columns:**
  - Customer ID
  - Stage Name
  - Error Message
  - Failure Percentage
  - Time Taken (seconds)
  - Attempt Count

##### **2. In-Memory Database**
- **Type:** Python dictionary (development)
- **Purpose:** Active KYC session storage
- **Structure:**
  ```python
  {
    "CUST123": {
      "customer_id": "CUST123",
      "status": "in_progress",
      "current_stage": "Document Scan",
      "stage_attempts": {...},
      "stages_completed": [...],
      "start_time": "ISO timestamp",
      "stage_times": {...}
    }
  }
  ```
- **Lifecycle:** Cleared on server restart

##### **3. ML Model Storage**
- **File:** `ml_models/kyc_dropout_model.pkl`
- **Format:** Joblib-serialized pickle
- **Content:** 
  - Trained Random Forest model
  - Label encoders
  - Feature names
- **Size:** ~150 KB

##### **4. Generated Reports**
- **Location:** `static/` directory
- **Types:**
  - HTML visualizations (Plotly)
  - CSV analysis reports
  - Stage funnel charts
  - Error distribution plots

---

## 🔄 System Workflow

### **Workflow 1: View Analytics**

```
User → Dashboard → /api/stats
                 ↓
          Flask API → KYC Analyzer
                 ↓
          Excel Data → Analysis
                 ↓
          Statistics ← JSON Response
                 ↓
          Display on Dashboard
```

**Steps:**
1. User navigates to main dashboard
2. Frontend calls `/api/stats`
3. Flask API invokes `analyzer.get_summary_stats()`
4. Analyzer loads Excel data
5. Calculates statistics (success rate, avg time, etc.)
6. Returns JSON response
7. Frontend displays formatted statistics

**Data Flow:**
- Excel file → pandas DataFrame → Analysis → JSON → Frontend

---

### **Workflow 2: KYC Process Simulation**

```
User Input → Start KYC → Generate Customer ID
                ↓
          Process Stage 1: Select Document Type
                ↓
          Process Stage 2: Document Scan
                ↓
          Process Stage 3: Upload Document
                ↓
          Process Stage 4: KYC Check
                ↓
          Success → KYC Approved
             OR
          Failure → Retry (max 3 attempts)
             OR
          Max Attempts → Contact Support
```

**Detailed Stage Processing:**

For each stage:
1. **Validation**
   - Check customer exists
   - Validate stage name
   - Check attempt count

2. **Processing**
   - Simulate processing time (15-45s)
   - Calculate success/failure based on rates
   - Update attempt counter

3. **ML Prediction**
   - Call dropout predictor
   - Get probability and risk level
   - Generate recommendation

4. **Decision**
   - If success: Move to next stage
   - If failure: Check attempts
     - Attempts < 3: Allow retry
     - Attempts >= 3: Reject with support message
   - If all stages complete: Approve KYC

5. **Response**
   - Return status, next action, prediction
   - Frontend updates UI accordingly

**Stage Success Rates (Configurable):**
- Select Document Type: 85% success
- Document Scan: 65% success (35% failure)
- Upload Document: 75% success
- KYC Check: 85% success

---

### **Workflow 3: ML Prediction**

```
Input Parameters → Validate Input
      ↓
   Encode Features
      ↓
   Load ML Model
      ↓
   Predict Dropout Probability
      ↓
   Calculate Risk Level
      ↓
   Generate Recommendation
      ↓
   Return JSON Response
```

**Input Parameters:**
- Stage name
- Attempt count
- Failure percentage
- Time taken

**Processing:**
1. Validate all inputs (ranges, types)
2. Encode categorical features
3. Create feature array
4. Run prediction through Random Forest
5. Calculate dropout probability (0-1)
6. Assign risk level:
   - Low: < 0.4
   - Medium: 0.4 - 0.7
   - High: > 0.7
7. Generate contextual recommendation
8. Return structured response

**Output:**
```json
{
  "dropout_probability": 0.72,
  "risk_level": "High",
  "recommendation": "⚠️ HIGH RISK: Immediate intervention needed..."
}
```

---

## 📊 Data Flow Diagram

### **Complete Data Flow:**

```
┌─────────────┐
│   User      │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────┐
│   Frontend (HTML/JS)            │
│   - index.html                  │
│   - kyc_flow.html              │
│   - analytics.html             │
└──────────┬──────────────────────┘
           │ AJAX Requests
           ▼
┌─────────────────────────────────┐
│   Flask API Layer               │
│   - Route handlers              │
│   - Input validation            │
│   - Error handling             │
│   - Logging                    │
└──────┬──────────────┬───────────┘
       │              │
       ▼              ▼
┌──────────────┐  ┌──────────────┐
│ KYC Analyzer │  │  Predictor   │
│              │  │              │
│ - Stats      │  │ - ML Model   │
│ - Analysis   │  │ - Features   │
│ - Viz        │  │ - Predict    │
└──────┬───────┘  └──────┬───────┘
       │                 │
       ▼                 ▼
┌──────────────┐  ┌──────────────┐
│ Excel File   │  │  Model.pkl   │
└──────────────┘  └──────────────┘
```

---

## 🔐 Security & Validation

### **Input Validation:**
- ✅ JSON content type checks
- ✅ Required field validation
- ✅ Data type validation
- ✅ Range validation
- ✅ Stage name validation

### **Error Handling:**
- ✅ Try-catch on all endpoints
- ✅ Specific error messages
- ✅ Proper HTTP status codes
- ✅ Exception logging

### **Current Limitations (Development):**
⚠️ No authentication
⚠️ No rate limiting
⚠️ In-memory storage (data lost on restart)
⚠️ No encryption
⚠️ Debug mode enabled

**For Production:** Implement authentication, database, HTTPS, rate limiting

---

## 🚀 Deployment Architecture

### **Development:**
```
Flask Dev Server (port 5000)
  ↓
Direct HTTP access
```

### **Recommended Production:**
```
Internet
  ↓
Nginx (Reverse Proxy, SSL)
  ↓
Gunicorn (WSGI Server)
  ↓
Flask Application
  ↓
PostgreSQL / MySQL (Database)
```

---

## 📈 Scalability Considerations

### **Current Architecture:**
- Single-threaded development server
- In-memory session storage
- File-based data storage

### **For Scaling:**
1. **Database Integration**
   - PostgreSQL for KYC records
   - Redis for session caching

2. **Horizontal Scaling**
   - Load balancer
   - Multiple Flask instances
   - Shared database

3. **Caching**
   - Redis for API responses
   - CDN for static files

4. **Async Processing**
   - Celery for ML predictions
   - Queue for stage processing

---

## 🧪 Testing Strategy

### **API Testing:**
- Unit tests for each endpoint
- Integration tests for workflows
- Load testing for performance

### **ML Model Testing:**
- Cross-validation scores
- Feature importance analysis
- Prediction accuracy metrics

### **Frontend Testing:**
- UI/UX testing
- Browser compatibility
- Responsive design testing

---

## 📝 File Structure

```
KYC_pROJECT/
├── backend/
│   └── app.py                    # Flask API (548 lines)
├── data_analysis/
│   └── kyc_analysis.py           # Data analyzer (314 lines)
├── ml_models/
│   ├── dropout_predictor.py      # ML model (284 lines)
│   └── kyc_dropout_model.pkl     # Trained model
├── templates/
│   ├── index.html                # Main dashboard
│   ├── kyc_flow.html            # KYC simulator
│   └── analytics.html           # Analytics view
├── static/                      # Generated files
│   ├── *.html                   # Plotly charts
│   └── *.csv                    # Reports
├── requirements.txt             # Dependencies
├── .env.example                # Config template
└── *.md                        # Documentation
```

---

## 🎯 Component Interaction Matrix

| Component | Interacts With | Purpose |
|-----------|---------------|---------|
| Flask API | All components | Central orchestrator |
| KYC Analyzer | Excel data, Flask API | Data analysis |
| ML Predictor | Model file, Flask API | Predictions |
| Frontend | Flask API | User interface |
| Excel Data | KYC Analyzer | Historical data |
| Model File | ML Predictor | Trained model |
| In-Memory DB | Flask API, Process Manager | Session storage |

---

## ✨ Key Features

1. **Real-time Analytics** - Live dashboard updates
2. **ML Predictions** - AI-powered dropout forecasting
3. **Interactive Simulation** - Test KYC flows
4. **Comprehensive Logging** - Debug and monitor
5. **Error Handling** - Graceful failure management
6. **Input Validation** - Data integrity
7. **Health Monitoring** - System status checks

---

**For detailed API documentation, see:** `API_TESTING_GUIDE.md`
**For setup instructions, see:** `QUICKSTART.md`
**For bug fixes, see:** `BUGFIXES_AND_IMPROVEMENTS.md`
