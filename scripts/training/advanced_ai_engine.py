# scripts/training/advanced_ai_engine.py - FIXED VERSION
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier, VotingClassifier, ExtraTreesClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import accuracy_score, classification_report
import warnings
warnings.filterwarnings('ignore')

# Handle optional dependencies
try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
    print("✅ XGBoost available")
except ImportError:
    XGBOOST_AVAILABLE = False
    print("⚠️ XGBoost not available, using ExtraTrees instead")

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
    print("✅ PyTorch available")
except ImportError:
    TORCH_AVAILABLE = False
    print("⚠️ PyTorch not available, skipping neural networks")

class AdvancedAIEngine:
    def __init__(self):
        self.models = {}
        self.ensemble_model = None
        self.feature_names = [
            'duration', 'protocol', 'src_bytes', 'dst_bytes', 
            'packet_count', 'connection_state', 'src_port', 'dst_port'
        ]
        
    def load_models(self):
        """Load or train all AI models"""
        print("🧠 Loading Advanced AI Engine...")
        
        try:
            # Try to load existing models
            self.models['random_forest'] = joblib.load('models/ids_random_forest.pkl')
            
            # Try to load other models if they exist
            try:
                self.models['svm'] = joblib.load('models/svm_model.pkl')
            except:
                pass
                
            try:
                if XGBOOST_AVAILABLE:
                    self.models['xgboost'] = joblib.load('models/xgboost_model.pkl')
            except:
                pass
                
            try:
                self.ensemble_model = joblib.load('models/ensemble_model.pkl')
            except:
                pass
                
            print("✅ AI models loaded successfully!")
            
        except Exception as e:
            print(f"🔄 Training new models: {e}")
            self.train_ensemble_models()
    
    def train_ensemble_models(self):
        """Train multiple models and create ensemble"""
        from scripts.utils.dataset_generator import generate_network_dataset
        
        # Generate training data
        df = generate_network_dataset(15000)
        X = df[self.feature_names]
        y = df['label']
        
        from sklearn.model_selection import train_test_split
        from sklearn.preprocessing import StandardScaler
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Train individual models
        estimators = []
        
        print("🤖 Training Random Forest...")
        self.models['random_forest'] = RandomForestClassifier(
            n_estimators=100, max_depth=20, random_state=42
        )
        self.models['random_forest'].fit(X_train, y_train)
        estimators.append(('rf', self.models['random_forest']))
        
        print("🤖 Training SVM...")
        self.models['svm'] = SVC(probability=True, random_state=42)
        self.models['svm'].fit(X_train_scaled, y_train)
        estimators.append(('svm', self.models['svm']))
        
        # Train XGBoost if available, otherwise use ExtraTrees
        if XGBOOST_AVAILABLE:
            print("🤖 Training XGBoost...")
            self.models['xgboost'] = XGBClassifier(
                n_estimators=100, max_depth=6, learning_rate=0.1, random_state=42
            )
            self.models['xgboost'].fit(X_train, y_train)
            estimators.append(('xgb', self.models['xgboost']))
        else:
            print("🤖 Training ExtraTrees (XGBoost alternative)...")
            self.models['extratrees'] = ExtraTreesClassifier(
                n_estimators=100, random_state=42
            )
            self.models['extratrees'].fit(X_train, y_train)
            estimators.append(('et', self.models['extratrees']))
        
        # Create ensemble
        print("🎯 Creating Ensemble Model...")
        self.ensemble_model = VotingClassifier(
            estimators=estimators,
            voting='soft'
        )
        self.ensemble_model.fit(X_train, y_train)
        
        # Evaluate models
        self.evaluate_models(X_test, X_test_scaled, y_test)
        
        # Save models
        joblib.dump(self.models['random_forest'], 'models/ids_random_forest.pkl')
        joblib.dump(self.models['svm'], 'models/svm_model.pkl')
        
        if XGBOOST_AVAILABLE:
            joblib.dump(self.models['xgboost'], 'models/xgboost_model.pkl')
        else:
            joblib.dump(self.models['extratrees'], 'models/extratrees_model.pkl')
            
        joblib.dump(self.ensemble_model, 'models/ensemble_model.pkl')
        joblib.dump(scaler, 'models/advanced_scaler.pkl')
        
        print("✅ All models trained and saved!")
    
    def evaluate_models(self, X_test, X_test_scaled, y_test):
        """Evaluate all models"""
        print("\n📊 MODEL PERFORMANCE COMPARISON")
        print("="*50)
        
        for name, model in self.models.items():
            if name == 'svm':
                X_eval = X_test_scaled
            else:
                X_eval = X_test
                
            y_pred = model.predict(X_eval)
            accuracy = accuracy_score(y_test, y_pred)
            print(f"✅ {name.upper():<15}: {accuracy:.4f}")
        
        # Ensemble performance
        y_pred_ensemble = self.ensemble_model.predict(X_test)
        accuracy_ensemble = accuracy_score(y_test, y_pred_ensemble)
        print(f"🎯 ENSEMBLE        : {accuracy_ensemble:.4f}")
        print("="*50)
    
    def predict_advanced(self, features):
        """Make prediction using ensemble model"""
        try:
            # Convert to DataFrame for consistency
            if isinstance(features, list):
                features = [features]
            
            feature_df = pd.DataFrame(features, columns=self.feature_names)
            
            # Get ensemble prediction
            ensemble_pred = self.ensemble_model.predict(feature_df)[0]
            ensemble_proba = self.ensemble_model.predict_proba(feature_df)[0][1]
            
            return {
                'final_prediction': int(ensemble_pred),
                'final_confidence': float(ensemble_proba),
                'model_used': 'ensemble',
                'success': True
            }
            
        except Exception as e:
            print(f"❌ Ensemble prediction failed, using fallback: {e}")
            # Fallback to random forest
            try:
                rf_pred = self.models['random_forest'].predict(feature_df)[0]
                rf_proba = self.models['random_forest'].predict_proba(feature_df)[0][1]
                
                return {
                    'final_prediction': int(rf_pred),
                    'final_confidence': float(rf_proba),
                    'model_used': 'random_forest_fallback',
                    'success': True
                }
            except Exception as e2:
                print(f"❌ All predictions failed: {e2}")
                return {
                    'final_prediction': 0,
                    'final_confidence': 0.0,
                    'model_used': 'none',
                    'success': False
                }

# Test the advanced AI engine
if __name__ == "__main__":
    ai_engine = AdvancedAIEngine()
    ai_engine.load_models()
    
    # Test prediction
    test_features = [30.5, 6, 1200, 800, 8, 1, 54321, 22]
    result = ai_engine.predict_advanced(test_features)
    print(f"🧠 Test Prediction: {result}")
