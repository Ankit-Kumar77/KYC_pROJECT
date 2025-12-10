from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import os
import sys
import json
from datetime import datetime
import random
import logging
from pathlib import Path
from functools import wraps

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Add parent directory to path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from data_analysis.kyc_analysis import KYCAnalyzer
from ml_models.dropout_predictor import KYCDropoutPredictor

# Helper function for input validation
def validate_json(required_fields):
    """Decorator to validate JSON input"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not request.is_json:
                return jsonify({'error': 'Request must be JSON'}), 400
            
            data = request.get_json()
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                return jsonify({
                    'error': f'Missing required fields: {", ".join(missing_fields)}'
                }), 400
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

app = Flask(__name__, 
            template_folder='../templates',
            static_folder='../static')
CORS(app)

# Global variables
analyzer = None
predictor = None
kyc_database = {}  # Simulated KYC database


def initialize_models():
    """Initialize analyzer and predictor models"""
    global analyzer, predictor
    
    # Use absolute path from BASE_DIR
    excel_path = BASE_DIR / 'Digital KYC_Reduce Drop-Off_Lift Conversion.xlsx'
    model_path = BASE_DIR / 'ml_models' / 'kyc_dropout_model.pkl'
    
    logger.info("Initializing models...")
    
    # Check if Excel file exists
    if not excel_path.exists():
        logger.error(f"Excel file not found at: {excel_path}")
        logger.warning("Analyzer will not be initialized")
        return
    
    try:
        analyzer = KYCAnalyzer(str(excel_path))
        logger.info("✓ KYC Analyzer initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize KYC Analyzer: {e}", exc_info=True)
        analyzer = None
    
    try:
        predictor = KYCDropoutPredictor()
        # Try to load existing model, if not train new one
        if model_path.exists():
            try:
                predictor.load_model(str(model_path))
                logger.info("✓ ML Model loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load existing model: {e}")
                logger.info("Training new ML model...")
                predictor.train_model(str(excel_path))
                predictor.save_model(str(model_path))
                logger.info("✓ ML Model trained and saved successfully")
        else:
            logger.info("No existing model found. Training new ML model...")
            predictor.train_model(str(excel_path))
            # Ensure directory exists
            model_path.parent.mkdir(parents=True, exist_ok=True)
            predictor.save_model(str(model_path))
            logger.info("✓ ML Model trained and saved successfully")
    except Exception as e:
        logger.error(f"Failed to initialize ML Predictor: {e}", exc_info=True)
        predictor = None


# Initialize on startup
initialize_models()


@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'analyzer_initialized': analyzer is not None,
        'predictor_initialized': predictor is not None,
        'kyc_records': len(kyc_database)
    }), 200


@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/kyc-flow')
def kyc_flow():
    """KYC flow simulation page"""
    return render_template('kyc_flow.html')


@app.route('/analytics')
def analytics():
    """Analytics dashboard page"""
    return render_template('analytics.html')


@app.route('/api/stats')
def get_stats():
    """Get summary statistics"""
    try:
        if analyzer is None:
            logger.warning("Stats requested but analyzer not initialized")
            return jsonify({'error': 'Analyzer not initialized. Check server logs.'}), 500
        
        stats = analyzer.get_summary_stats()
        logger.debug("Stats retrieved successfully")
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error retrieving stats: {e}", exc_info=True)
        return jsonify({'error': 'Failed to retrieve statistics'}), 500


@app.route('/api/stage-analysis')
def get_stage_analysis():
    """Get stage-wise analysis"""
    try:
        if analyzer is None:
            logger.warning("Stage analysis requested but analyzer not initialized")
            return jsonify({'error': 'Analyzer not initialized'}), 500
        
        stage_analysis = analyzer.analyze_stages()
        return jsonify(stage_analysis.to_dict())
    except Exception as e:
        logger.error(f"Error in stage analysis: {e}", exc_info=True)
        return jsonify({'error': 'Failed to analyze stages'}), 500


@app.route('/api/error-analysis')
def get_error_analysis():
    """Get error analysis"""
    try:
        if analyzer is None:
            logger.warning("Error analysis requested but analyzer not initialized")
            return jsonify({'error': 'Analyzer not initialized'}), 500
        
        error_analysis = analyzer.analyze_errors()
        return jsonify(error_analysis.to_dict())
    except Exception as e:
        logger.error(f"Error in error analysis: {e}", exc_info=True)
        return jsonify({'error': 'Failed to analyze errors'}), 500


@app.route('/api/bottlenecks')
def get_bottlenecks():
    """Get identified bottlenecks"""
    try:
        if analyzer is None:
            logger.warning("Bottlenecks requested but analyzer not initialized")
            return jsonify({'error': 'Analyzer not initialized'}), 500
        
        bottlenecks = analyzer.identify_bottlenecks()
        return jsonify(bottlenecks.to_dict('records'))
    except Exception as e:
        logger.error(f"Error identifying bottlenecks: {e}", exc_info=True)
        return jsonify({'error': 'Failed to identify bottlenecks'}), 500


@app.route('/api/recommendations')
def get_recommendations():
    """Get recommendations"""
    try:
        if analyzer is None:
            logger.warning("Recommendations requested but analyzer not initialized")
            return jsonify({'error': 'Analyzer not initialized'}), 500
        
        recommendations = analyzer.generate_recommendations()
        return jsonify(recommendations.to_dict('records'))
    except Exception as e:
        logger.error(f"Error generating recommendations: {e}", exc_info=True)
        return jsonify({'error': 'Failed to generate recommendations'}), 500


@app.route('/api/predict-dropout', methods=['POST'])
def predict_dropout():
    """Predict dropout probability"""
    try:
        if predictor is None:
            logger.warning("Dropout prediction requested but predictor not initialized")
            return jsonify({'error': 'Predictor not initialized'}), 500
        
        if not request.is_json:
            return jsonify({'error': 'Request must be JSON'}), 400
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['stage', 'attempt_count', 'failure_percentage', 'time_taken']
        missing_fields = [field for field in required_fields if field not in data]
        
        if missing_fields:
            return jsonify({
                'error': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate data types and ranges
        try:
            stage = str(data['stage'])
            attempt_count = int(data['attempt_count'])
            failure_pct = float(data['failure_percentage'])
            time_taken = int(data['time_taken'])
            
            # Validate ranges
            if attempt_count < 1 or attempt_count > 10:
                return jsonify({'error': 'attempt_count must be between 1 and 10'}), 400
            
            if failure_pct < 0 or failure_pct > 1:
                return jsonify({'error': 'failure_percentage must be between 0 and 1'}), 400
            
            if time_taken < 0 or time_taken > 300:
                return jsonify({'error': 'time_taken must be between 0 and 300 seconds'}), 400
            
        except ValueError as e:
            return jsonify({'error': f'Invalid data type: {str(e)}'}), 400
        
        result = predictor.predict_dropout_probability(
            stage=stage,
            attempt_count=attempt_count,
            failure_pct=failure_pct,
            time_taken=time_taken
        )
        
        logger.debug(f"Dropout prediction successful for stage: {stage}")
        return jsonify(result)
        
    except KeyError as e:
        logger.error(f"Missing key in dropout prediction: {e}")
        return jsonify({'error': f'Missing required field: {str(e)}'}), 400
    except Exception as e:
        logger.error(f"Error in dropout prediction: {e}", exc_info=True)
        return jsonify({'error': f'Prediction failed: {str(e)}'}), 500


@app.route('/api/kyc/start', methods=['POST'])
def start_kyc():
    """Start new KYC process"""
    try:
        if not request.is_json:
            data = {}
        else:
            data = request.get_json()
        
        customer_id = data.get('customer_id') if data else None
        
        if not customer_id or customer_id.strip() == '':
            customer_id = f"CUST{random.randint(1000000, 9999999)}"
        
        # Check if customer already has an active KYC
        if customer_id in kyc_database:
            existing_status = kyc_database[customer_id].get('status')
            if existing_status == 'in_progress':
                logger.warning(f"KYC already in progress for {customer_id}")
                return jsonify({
                    'error': 'KYC already in progress for this customer',
                    'customer_id': customer_id,
                    'current_stage': kyc_database[customer_id]['current_stage']
                }), 409
        
        # Initialize KYC record
        kyc_database[customer_id] = {
            'customer_id': customer_id,
            'status': 'in_progress',
            'current_stage': 'Select Document Type',
            'stage_attempts': {
                'Select Document Type': 0,
                'Document Scan': 0,
                'Upload Document': 0,
                'KYC Check': 0
            },
            'stages_completed': [],
            'start_time': datetime.now().isoformat(),
            'stage_times': {},
            'documents': {}
        }
        
        logger.info(f"KYC process started for customer: {customer_id}")
        
        return jsonify({
            'customer_id': customer_id,
            'status': 'success',
            'message': 'KYC process started',
            'current_stage': 'Select Document Type'
        })
    
    except Exception as e:
        logger.error(f"Error starting KYC: {e}", exc_info=True)
        return jsonify({'error': 'Failed to start KYC process'}), 500


@app.route('/api/kyc/check-duplicate', methods=['POST'])
def check_duplicate():
    """Check for duplicate KYC"""
    try:
        if not request.is_json:
            return jsonify({'error': 'Request must be JSON'}), 400
        
        data = request.get_json()
        customer_id = data.get('customer_id')
        document_id = data.get('document_id')
        
        if not customer_id:
            return jsonify({'error': 'customer_id is required'}), 400
        
        # Simulate duplicate check (10% chance of duplicate)
        is_duplicate = random.random() < 0.10
        
        logger.debug(f"Duplicate check for {customer_id}: {is_duplicate}")
        
        if is_duplicate:
            return jsonify({
                'is_duplicate': True,
                'message': 'KYC document already exists in database',
                'action': 'retry_with_different_document'
            })
        
        return jsonify({
            'is_duplicate': False,
            'message': 'Document is unique',
            'action': 'proceed'
        })
    
    except Exception as e:
        logger.error(f"Error checking duplicate: {e}", exc_info=True)
        return jsonify({'error': 'Failed to check duplicate'}), 500


@app.route('/api/kyc/stage', methods=['POST'])
def process_stage():
    """Process a KYC stage"""
    try:
        if not request.is_json:
            return jsonify({'error': 'Request must be JSON'}), 400
        
        data = request.get_json()
        customer_id = data.get('customer_id')
        stage = data.get('stage')
        document_type = data.get('document_type')
        
        # Validate required fields
        if not customer_id:
            return jsonify({'error': 'customer_id is required'}), 400
        if not stage:
            return jsonify({'error': 'stage is required'}), 400
        
        if customer_id not in kyc_database:
            logger.warning(f"Customer ID not found: {customer_id}")
            return jsonify({'error': 'Customer ID not found'}), 404
        
        kyc_record = kyc_database[customer_id]
        
        # Check if stage is valid
        valid_stages = ['Select Document Type', 'Document Scan', 'Upload Document', 'KYC Check']
        if stage not in valid_stages:
            return jsonify({'error': f'Invalid stage. Must be one of: {", ".join(valid_stages)}'}), 400
        
        # Initialize stage attempts if not exists
        if stage not in kyc_record['stage_attempts']:
            kyc_record['stage_attempts'][stage] = 0
        
        kyc_record['stage_attempts'][stage] += 1
        attempts = kyc_record['stage_attempts'][stage]
        
        logger.info(f"Processing stage '{stage}' for {customer_id}, attempt {attempts}")
        
        # Check if max attempts exceeded
        if attempts > 3:
            kyc_record['status'] = 'rejected'
            logger.warning(f"Max attempts exceeded for {customer_id} at stage {stage}")
            return jsonify({
                'status': 'failed',
                'error': 'Maximum tries exceeded',
                'attempts': attempts,
                'next_action': 'contact_support'
            })
        
        # Simulate processing time
        processing_time = random.randint(15, 45)
        
        # Simulate failure based on stage
        failure_rates = {
            'Select Document Type': 0.15,
            'Document Scan': 0.35,
            'Upload Document': 0.25,
            'KYC Check': 0.15
        }
        
        failure_rate = failure_rates.get(stage, 0.10)
        is_success = random.random() > failure_rate
        
        # Predict dropout probability
        prediction = None
        if predictor:
            try:
                prediction = predictor.predict_dropout_probability(
                    stage=stage,
                    attempt_count=attempts,
                    failure_pct=failure_rate,
                    time_taken=processing_time
                )
            except Exception as e:
                logger.warning(f"Prediction failed: {e}")
                prediction = {'dropout_probability': 0.5, 'risk_level': 'Medium', 'recommendation': 'N/A'}
        else:
            prediction = {'dropout_probability': 0.5, 'risk_level': 'Medium', 'recommendation': 'N/A'}
        
        if is_success:
            kyc_record['stages_completed'].append(stage)
            kyc_record['stage_times'][stage] = processing_time
            
            # Determine next stage
            stage_order = ['Select Document Type', 'Document Scan', 'Upload Document', 'KYC Check']
            
            try:
                current_idx = stage_order.index(stage)
            except ValueError:
                logger.error(f"Stage '{stage}' not in stage_order")
                return jsonify({'error': 'Invalid stage'}), 400
            
            if current_idx < len(stage_order) - 1:
                next_stage = stage_order[current_idx + 1]
                kyc_record['current_stage'] = next_stage
                
                logger.info(f"Stage {stage} completed for {customer_id}, moving to {next_stage}")
                
                return jsonify({
                    'status': 'success',
                    'stage': stage,
                    'next_stage': next_stage,
                    'processing_time': processing_time,
                    'attempts': attempts,
                    'prediction': prediction,
                    'message': f'Stage {stage} completed successfully'
                })
            else:
                # All stages completed
                kyc_record['status'] = 'approved'
                kyc_record['current_stage'] = 'KYC Approved'
                
                logger.info(f"KYC approved for {customer_id}")
                
                return jsonify({
                    'status': 'approved',
                    'stage': stage,
                    'next_stage': 'KYC Approved',
                    'processing_time': processing_time,
                    'message': 'KYC process completed successfully! ✓',
                    'total_time': sum(kyc_record['stage_times'].values())
                })
        else:
            # Stage failed
            error_messages = {
                'Select Document Type': 'Please select correct document type',
                'Document Scan': 'Please scan the correct document',
                'Upload Document': 'Please upload the correct selected document',
                'KYC Check': 'KYC data not found; please upload correct KYC'
            }
            
            logger.info(f"Stage {stage} failed for {customer_id}, attempt {attempts}")
            
            return jsonify({
                'status': 'failed',
                'stage': stage,
                'error': error_messages.get(stage, 'Processing failed'),
                'attempts': attempts,
                'remaining_attempts': 3 - attempts,
                'processing_time': processing_time,
                'prediction': prediction,
                'next_action': 'retry'
            })
    
    except Exception as e:
        logger.error(f"Error processing stage: {e}", exc_info=True)
        return jsonify({'error': 'Failed to process stage'}), 500


@app.route('/api/kyc/status/<customer_id>')
def get_kyc_status(customer_id):
    """Get KYC status for a customer"""
    try:
        if customer_id not in kyc_database:
            logger.warning(f"Status requested for non-existent customer: {customer_id}")
            return jsonify({'error': 'Customer ID not found'}), 404
        
        logger.debug(f"Returning status for customer: {customer_id}")
        return jsonify(kyc_database[customer_id])
    
    except Exception as e:
        logger.error(f"Error getting KYC status: {e}", exc_info=True)
        return jsonify({'error': 'Failed to retrieve status'}), 500


if __name__ == '__main__':
    print("\n" + "="*80)
    print("🚀 KYC Analytics & Processing System")
    print("="*80)
    print("\n📍 Server starting...")
    print("📊 Main Dashboard: http://localhost:5000/")
    print("🔄 KYC Flow: http://localhost:5000/kyc-flow")
    print("📈 Analytics: http://localhost:5000/analytics")
    print("\n" + "="*80 + "\n")
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        logger.error(f"Failed to start server: {e}", exc_info=True)
        print(f"\n❌ Error starting server: {e}\n")