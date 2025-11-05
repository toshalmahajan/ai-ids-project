# scripts/training/train_model.py
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Required for saving plots without GUI
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, roc_auc_score
from sklearn.preprocessing import StandardScaler
import joblib
import os
import sys

# Add the utils directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'utils'))
from dataset_generator import generate_network_dataset

class IDSModelTrainer:
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = [
            'duration', 'protocol', 'src_bytes', 'dst_bytes', 
            'packet_count', 'connection_state', 'src_port', 'dst_port'
        ]
    
    def load_or_generate_data(self):
        """Load existing dataset or generate new one"""
        data_path = 'data/raw/network_traffic.csv'
        
        if os.path.exists(data_path):
            print("📁 Loading existing dataset...")
            df = pd.read_csv(data_path)
        else:
            print("🔄 Generating new dataset...")
            df = generate_network_dataset(15000)
            # Create directory if it doesn't exist
            os.makedirs(os.path.dirname(data_path), exist_ok=True)
            df.to_csv(data_path, index=False)
        
        print(f"📊 Dataset loaded: {df.shape}")
        return df
    
    def preprocess_data(self, df):
        """Preprocess the dataset for training"""
        print("🔄 Preprocessing data...")
        
        # Separate features and target
        X = df[self.feature_names]
        y = df['label']
        
        # Split the data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        print(f"✅ Data preprocessing complete:")
        print(f"   Training set: {X_train_scaled.shape}")
        print(f"   Testing set: {X_test_scaled.shape}")
        
        return X_train_scaled, X_test_scaled, y_train, y_test, X_train, X_test
    
    def train_model(self, X_train, y_train):
        """Train the Random Forest model"""
        print("🤖 Training Random Forest model...")
        
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1  # Use all available cores
        )
        
        self.model.fit(X_train, y_train)
        print("✅ Model training complete!")
        
        return self.model
    
    def evaluate_model(self, X_test, y_test, X_train, y_train):
        """Evaluate model performance"""
        print("📊 Evaluating model performance...")
        
        # Predictions
        y_pred = self.model.predict(X_test)
        y_pred_proba = self.model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        auc_score = roc_auc_score(y_test, y_pred_proba)
        
        # Cross-validation
        cv_scores = cross_val_score(self.model, X_train, y_train, cv=5, scoring='accuracy')
        
        print("\n" + "="*50)
        print("🎯 MODEL PERFORMANCE RESULTS")
        print("="*50)
        print(f"📈 Accuracy: {accuracy:.4f}")
        print(f"📊 AUC Score: {auc_score:.4f}")
        print(f"🔄 Cross-Validation Accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
        print("\n📋 Classification Report:")
        print(classification_report(y_test, y_pred, target_names=['Normal', 'Attack']))
        
        return accuracy, auc_score, y_pred, y_pred_proba
    
    def plot_results(self, X_test, y_test, y_pred):
        """Create visualization plots"""
        print("📈 Generating performance plots...")
        
        # Create plots directory
        os.makedirs('app/static/images', exist_ok=True)
        
        # 1. Confusion Matrix
        plt.figure(figsize=(10, 8))
        
        plt.subplot(2, 2, 1)
        cm = confusion_matrix(y_test, y_pred)
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['Normal', 'Attack'], 
                   yticklabels=['Normal', 'Attack'])
        plt.title('Confusion Matrix')
        plt.ylabel('Actual')
        plt.xlabel('Predicted')
        
        # 2. Feature Importance
        plt.subplot(2, 2, 2)
        feature_importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.model.feature_importances_
        }).sort_values('importance', ascending=True)
        
        plt.barh(feature_importance['feature'], feature_importance['importance'])
        plt.title('Feature Importance')
        plt.xlabel('Importance Score')
        
        # 3. Class Distribution
        plt.subplot(2, 2, 3)
        class_counts = pd.Series(y_test).value_counts()
        plt.pie(class_counts.values, labels=['Normal', 'Attack'], autopct='%1.1f%%', colors=['lightblue', 'lightcoral'])
        plt.title('Test Set Class Distribution')
        
        # 4. ROC Curve (simplified)
        plt.subplot(2, 2, 4)
        from sklearn.metrics import RocCurveDisplay
        RocCurveDisplay.from_predictions(y_test, self.model.predict_proba(X_test)[:, 1])
        plt.title('ROC Curve')
        
        plt.tight_layout()
        plt.savefig('app/static/images/model_performance.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        print("✅ Plots saved to app/static/images/model_performance.png")
    
    def save_model(self):
        """Save the trained model and scaler"""
        print("💾 Saving model and artifacts...")
        
        # Create models directory
        os.makedirs('models', exist_ok=True)
        
        # Save model
        joblib.dump(self.model, 'models/ids_random_forest.pkl')
        
        # Save scaler
        joblib.dump(self.scaler, 'models/scaler.pkl')
        
        # Save feature names
        joblib.dump(self.feature_names, 'models/feature_names.pkl')
        
        print("✅ Model saved as: models/ids_random_forest.pkl")
        print("✅ Scaler saved as: models/scaler.pkl")
        print("✅ Feature names saved as: models/feature_names.pkl")
    
    def run_training_pipeline(self):
        """Run the complete training pipeline"""
        print("🚀 Starting AI Model Training Pipeline...")
        print("="*60)
        
        # Step 1: Load data
        df = self.load_or_generate_data()
        
        # Step 2: Preprocess data
        X_train, X_test, y_train, y_test, X_train_raw, X_test_raw = self.preprocess_data(df)
        
        # Step 3: Train model
        self.train_model(X_train, y_train)
        
        # Step 4: Evaluate model
        accuracy, auc_score, y_pred, y_pred_proba = self.evaluate_model(X_test, y_test, X_train_raw, y_train)
        
        # Step 5: Create plots
        self.plot_results(X_test, y_test, y_pred)
        
        # Step 6: Save model
        self.save_model()
        
        print("\n🎉 TRAINING PIPELINE COMPLETED SUCCESSFULLY!")
        print("="*60)
        print("📁 Generated Files:")
        print("   - models/ids_random_forest.pkl (AI Model)")
        print("   - models/scaler.pkl (Feature Scaler)")
        print("   - app/static/images/model_performance.png (Performance Plots)")
        print("   - data/raw/network_traffic.csv (Dataset)")
        
        return accuracy, auc_score

if __name__ == "__main__":
    trainer = IDSModelTrainer()
    accuracy, auc_score = trainer.run_training_pipeline()

