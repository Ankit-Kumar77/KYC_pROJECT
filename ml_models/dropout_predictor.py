import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import warnings
warnings.filterwarnings('ignore')


class KYCDropoutPredictor:
    """Machine Learning model to predict KYC drop-off probability"""
    
    def __init__(self):
        self.model = None
        self.label_encoders = {}
        self.feature_names = []
        
    def prepare_data(self, excel_path):
        """Load and prepare data for ML model"""
        # Load data
        df = pd.read_excel(excel_path, header=0)
        df.columns = df.iloc[0]
        df = df[1:].reset_index(drop=True)
        df = df.drop(columns=[df.columns[0]])
        
        # Convert data types
        df['Failure Percentage'] = df['Failure Percentage'].astype(float)
        df['Time Taken (in seconds)'] = df['Time Taken (in seconds)'].astype(int)
        df['Attempt Count'] = df['Attempt Count'].astype(int)
        
        # Create target variable: 1 if failed, 0 if successful
        df['Is_Dropout'] = (df['Error'] != 'KYC Successful').astype(int)
        
        # Feature engineering
        df['Time_Category'] = pd.cut(df['Time Taken (in seconds)'], 
                                      bins=[0, 20, 30, 50], 
                                      labels=['Fast', 'Medium', 'Slow'])
        
        df['Failure_Category'] = pd.cut(df['Failure Percentage'], 
                                         bins=[0, 0.15, 0.30, 1.0], 
                                         labels=['Low', 'Medium', 'High'])
        
        df['High_Attempts'] = (df['Attempt Count'] >= 3).astype(int)
        
        # Encode categorical variables
        categorical_cols = ['Stage Name', 'Time_Category', 'Failure_Category']
        for col in categorical_cols:
            le = LabelEncoder()
            df[f'{col}_Encoded'] = le.fit_transform(df[col].astype(str))
            self.label_encoders[col] = le
        
        return df
    
    def train_model(self, excel_path, test_size=0.2, random_state=42):
        """Train the dropout prediction model"""
        print("🔄 Preparing data...")
        df = self.prepare_data(excel_path)
        
        # Select features
        feature_cols = [
            'Stage Name_Encoded',
            'Attempt Count',
            'Failure Percentage',
            'Time Taken (in seconds)',
            'Time_Category_Encoded',
            'Failure_Category_Encoded',
            'High_Attempts'
        ]
        
        self.feature_names = feature_cols
        
        X = df[feature_cols]
        y = df['Is_Dropout']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"📊 Training set: {len(X_train)} samples")
        print(f"📊 Test set: {len(X_test)} samples")
        print(f"📊 Dropout rate: {y.mean()*100:.2f}%")
        
        # Train Random Forest model
        print("\n🎯 Training Random Forest model...")
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            min_samples_split=10,
            min_samples_leaf=5,
            random_state=random_state,
            class_weight='balanced'
        )
        
        self.model.fit(X_train, y_train)
        
        # Predictions
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Evaluation
        print("\n📈 MODEL PERFORMANCE")
        print("=" * 60)
        print(f"Accuracy: {accuracy_score(y_test, y_pred)*100:.2f}%")
        print("\nClassification Report:")
        print(classification_report(y_test, y_pred, 
                                   target_names=['Success', 'Dropout']))
        
        # Feature importance
        print("\n🔍 FEATURE IMPORTANCE")
        print("=" * 60)
        feature_importance = pd.DataFrame({
            'Feature': feature_cols,
            'Importance': self.model.feature_importances_
        }).sort_values('Importance', ascending=False)
        
        for idx, row in feature_importance.iterrows():
            print(f"{row['Feature']}: {row['Importance']:.4f}")
        
        return {
            'accuracy': accuracy_score(y_test, y_pred),
            'feature_importance': feature_importance,
            'y_test': y_test,
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba
        }
    
    def predict_dropout_probability(self, stage, attempt_count, failure_pct, time_taken):
        """Predict dropout probability for a given scenario"""
        if self.model is None:
            raise ValueError("Model not trained. Call train_model() first.")
        
        # Encode stage
        stage_encoded = self.label_encoders['Stage Name'].transform([stage])[0]
        
        # Create time and failure categories
        if time_taken <= 20:
            time_cat = 'Fast'
        elif time_taken <= 30:
            time_cat = 'Medium'
        else:
            time_cat = 'Slow'
        
        if failure_pct <= 0.15:
            failure_cat = 'Low'
        elif failure_pct <= 0.30:
            failure_cat = 'Medium'
        else:
            failure_cat = 'High'
        
        time_cat_encoded = self.label_encoders['Time_Category'].transform([time_cat])[0]
        failure_cat_encoded = self.label_encoders['Failure_Category'].transform([failure_cat])[0]
        
        high_attempts = 1 if attempt_count >= 3 else 0
        
        # Create feature array
        features = np.array([[
            stage_encoded,
            attempt_count,
            failure_pct,
            time_taken,
            time_cat_encoded,
            failure_cat_encoded,
            high_attempts
        ]])
        
        # Predict
        dropout_prob = self.model.predict_proba(features)[0][1]
        
        return {
            'dropout_probability': dropout_prob,
            'risk_level': 'High' if dropout_prob > 0.7 else 'Medium' if dropout_prob > 0.4 else 'Low',
            'recommendation': self._get_recommendation(dropout_prob, stage, attempt_count, time_taken)
        }
    
    def _get_recommendation(self, dropout_prob, stage, attempt_count, time_taken):
        """Get recommendation based on dropout probability"""
        recommendations = []
        
        if dropout_prob > 0.7:
            recommendations.append("⚠️ HIGH RISK: Immediate intervention needed")
        
        if attempt_count >= 3:
            recommendations.append("Provide customer support assistance")
        
        if time_taken > 30:
            recommendations.append("Optimize server response time")
        
        if stage == 'Document Scan':
            recommendations.append("Show scanning tips and guidelines")
        elif stage == 'Upload Document':
            recommendations.append("Provide upload progress indicator")
        
        if not recommendations:
            recommendations.append("Continue with standard process")
        
        return " | ".join(recommendations)
    
    def save_model(self, filepath='ml_models/kyc_dropout_model.pkl'):
        """Save trained model to disk"""
        if self.model is None:
            raise ValueError("No model to save. Train a model first.")
        
        model_data = {
            'model': self.model,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names
        }
        
        joblib.dump(model_data, filepath)
        print(f"✓ Model saved to {filepath}")
    
    def load_model(self, filepath='ml_models/kyc_dropout_model.pkl'):
        """Load trained model from disk"""
        model_data = joblib.load(filepath)
        self.model = model_data['model']
        self.label_encoders = model_data['label_encoders']
        self.feature_names = model_data['feature_names']
        print(f"✓ Model loaded from {filepath}")
    
    def batch_predict(self, excel_path):
        """Predict dropout probability for all records"""
        df = self.prepare_data(excel_path)
        
        feature_cols = self.feature_names
        X = df[feature_cols]
        
        dropout_probs = self.model.predict_proba(X)[:, 1]
        df['Predicted_Dropout_Prob'] = dropout_probs
        df['Predicted_Risk_Level'] = pd.cut(dropout_probs, 
                                             bins=[0, 0.4, 0.7, 1.0],
                                             labels=['Low', 'Medium', 'High'])
        
        return df[['Customer ID', 'Stage Name', 'Error', 'Is_Dropout', 
                   'Predicted_Dropout_Prob', 'Predicted_Risk_Level']]


def demo_predictions():
    """Demo predictions for different scenarios"""
    predictor = KYCDropoutPredictor()
    predictor.load_model()
    
    scenarios = [
        {'stage': 'Select Document Type', 'attempt': 1, 'failure': 0.15, 'time': 16},
        {'stage': 'Document Scan', 'attempt': 2, 'failure': 0.35, 'time': 39},
        {'stage': 'Upload Document', 'attempt': 3, 'failure': 0.40, 'time': 36},
        {'stage': 'KYC Check', 'attempt': 1, 'failure': 0.10, 'time': 18},
    ]
    
    print("\n" + "="*80)
    print("DROPOUT PREDICTION SCENARIOS")
    print("="*80)
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📋 Scenario {i}:")
        print(f"   Stage: {scenario['stage']}")
        print(f"   Attempt: {scenario['attempt']}")
        print(f"   Failure Rate: {scenario['failure']*100}%")
        print(f"   Time: {scenario['time']}s")
        
        result = predictor.predict_dropout_probability(
            scenario['stage'],
            scenario['attempt'],
            scenario['failure'],
            scenario['time']
        )
        
        print(f"\n   🎯 Dropout Probability: {result['dropout_probability']*100:.2f}%")
        print(f"   📊 Risk Level: {result['risk_level']}")
        print(f"   💡 Recommendation: {result['recommendation']}")


if __name__ == '__main__':
    # Train model
    predictor = KYCDropoutPredictor()
    results = predictor.train_model('Digital KYC_Reduce Drop-Off_Lift Conversion.xlsx')
    predictor.save_model()
    
    print("\n" + "="*80)
    print("✓ Model training complete!")
    print("="*80)
