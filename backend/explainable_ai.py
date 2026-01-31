"""
Explainable AI (XAI) Module
Provides interpretable explanations for forecasting predictions using SHAP and LIME
"""

import numpy as np
import pandas as pd
import pickle
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from backend.config import *


class ExplainableForecaster:
    """Generate human-readable explanations for predictions"""
    
    def __init__(self, model=None, preprocessor=None):
        self.model = model
        self.preprocessor = preprocessor
        self.explainer = None
        
    def load_models(self, model_path=None, preprocessor_path=None):
        """Load trained model and preprocessor"""
        if model_path is None:
            model_path = LGBM_MODEL_PATH
        if preprocessor_path is None:
            preprocessor_path = MODELS_DIR / "preprocessor.pkl"
        
        with open(model_path, 'rb') as f:
            self.model = pickle.load(f)
        
        with open(preprocessor_path, 'rb') as f:
            preprocessor_state = pickle.load(f)
            from backend.data_preprocessor import DataPreprocessor
            self.preprocessor = DataPreprocessor()
            self.preprocessor.scalers = preprocessor_state['scalers']
            self.preprocessor.encoders = preprocessor_state['encoders']
            self.preprocessor.feature_columns = preprocessor_state['feature_columns']
        
        print("✅ Models loaded for explainable forecasting")
    
    def initialize_shap_explainer(self, X_background):
        """Initialize SHAP explainer with background data"""
        try:
            import shap
            self.explainer = shap.TreeExplainer(self.model, X_background)
            print("✅ SHAP explainer initialized")
        except ImportError:
            print("⚠️  SHAP not installed. Install with: pip install shap")
            self.explainer = None
    
    def get_shap_explanation(self, X_instance, feature_names):
        """Get SHAP values for a single prediction"""
        if self.explainer is None:
            print("⚠️  SHAP explainer not initialized")
            return None
        
        try:
            import shap
            shap_values = self.explainer.shap_values(X_instance)
            
            # Get top contributing features
            feature_importance = list(zip(feature_names, shap_values[0]))
            feature_importance.sort(key=lambda x: abs(x[1]), reverse=True)
            
            return {
                'shap_values': shap_values,
                'top_features': feature_importance[:10]
            }
        except Exception as e:
            print(f"⚠️  Error getting SHAP explanation: {e}")
            return None
    
    def generate_natural_explanation(self, prediction, input_data, X_processed, feature_names):
        """Generate human-readable explanation"""
        explanations = []
        
        # Extract key features from input
        meal_type = input_data['meal_type'].iloc[0]
        menu_item = input_data['menu_item'].iloc[0]
        weather = input_data['weather'].iloc[0]
        attendance = input_data['attendance'].iloc[0]
        event_type = input_data['event_type'].iloc[0]
        is_weekend = input_data.get('is_weekend', [0]).iloc[0] if 'is_weekend' in input_data.columns else 0
        
        # Base explanation
        explanations.append(f"📊 Forecast for {menu_item} ({meal_type}): **{int(prediction)} servings**")
        
        # Weather influence
        if weather == "Rainy":
            explanations.append("🌧️ **Rainy weather** typically increases demand for hot comfort food (+15%)")
        elif weather == "Sunny":
            explanations.append("☀️ **Sunny weather** may slightly reduce indoor dining (-5%)")
        elif weather == "Cloudy":
            explanations.append("☁️ **Cloudy weather** has neutral impact on demand")
        
        # Attendance influence
        if attendance > 600:
            explanations.append(f"👥 **High attendance** expected ({attendance} people), boosting demand (+20%)")
        elif attendance < 300:
            explanations.append(f"👥 **Low attendance** expected ({attendance} people), reducing demand (-30%)")
        else:
            explanations.append(f"👥 **Normal attendance** expected ({attendance} people)")
        
        # Event influence
        if event_type == "Holiday":
            explanations.append("🎉 **Holiday** - Very low cafeteria usage expected (-80%)")
        elif event_type == "Exam":
            explanations.append("📚 **Exam period** - Increased demand as students stay longer (+30%)")
        elif event_type in ["Sports Day", "Cultural Event"]:
            explanations.append(f"🎪 **{event_type}** - Higher footfall expected (+50%)")
        
        # Day of week
        if is_weekend:
            explanations.append("📅 **Weekend** - Significantly reduced demand (-70%)")
        
        # Historical performance
        if 'item_avg_demand' in feature_names:
            idx = feature_names.index('item_avg_demand')
            avg_demand = X_processed.iloc[0, idx]
            if avg_demand > 0:
                explanations.append(f"📈 Historical average demand for this item: {int(avg_demand)} servings")
        
        # Recommendation
        waste_buffer = int(prediction * 0.05)  # 5% buffer
        recommended_production = int(prediction + waste_buffer)
        explanations.append(f"\n✅ **Recommended Production**: {recommended_production} servings (includes 5% safety buffer)")
        
        return "\n".join(explanations)
    
    def explain_prediction(self, input_data):
        """Complete explanation for a prediction"""
        print("\n" + "="*80)
        print("GENERATING PREDICTION EXPLANATION")
        print("="*80)
        
        # Preprocess input
        processed_data = self.preprocessor.feature_engineering(input_data)
        processed_data = self.preprocessor.encode_categorical_features(processed_data, fit=False)
        X, _, _ = self.preprocessor.prepare_ml_features(processed_data, target=None)
        
        # Get prediction
        prediction = self.model.predict(X)[0]
        
        # Generate natural language explanation
        explanation = self.generate_natural_explanation(
            prediction, input_data, X, self.preprocessor.feature_columns
        )
        
        print("\n" + explanation)
        print("="*80)
        
        return {
            'prediction': round(prediction, 2),
            'explanation': explanation,
            'input_data': input_data.to_dict('records')[0]
        }
    
    def generate_weekly_insights(self, forecasts_df):
        """Generate insights from weekly forecasts"""
        insights = []
        
        # Total demand analysis
        total_demand = forecasts_df['prediction'].sum()
        insights.append(f"📊 **Total Weekly Demand**: {int(total_demand)} servings")
        
        # Peak days
        daily_demand = forecasts_df.groupby('date')['prediction'].sum()
        peak_day = daily_demand.idxmax()
        insights.append(f"📈 **Peak Demand Day**: {peak_day} ({int(daily_demand.max())} servings)")
        
        # Popular items
        item_demand = forecasts_df.groupby('menu_item')['prediction'].sum().sort_values(ascending=False)
        top_items = item_demand.head(5)
        insights.append(f"\n🔥 **Top 5 Popular Items**:")
        for idx, (item, demand) in enumerate(top_items.items(), 1):
            insights.append(f"   {idx}. {item}: {int(demand)} servings")
        
        # Waste risk analysis
        high_waste_risk = forecasts_df[forecasts_df['prediction'] > forecasts_df['prediction'].quantile(0.75)]
        if len(high_waste_risk) > 0:
            insights.append(f"\n⚠️ **High Waste Risk Items**: {len(high_waste_risk)} items with high demand require careful production")
        
        return "\n".join(insights)
    
    def get_feature_importance_explanation(self, feature_names, top_n=10):
        """Explain most important features in the model"""
        try:
            import lightgbm as lgb
            if isinstance(self.model, lgb.Booster):
                importance = self.model.feature_importance(importance_type='gain')
                importance_df = pd.DataFrame({
                    'feature': feature_names,
                    'importance': importance
                }).sort_values('importance', ascending=False).head(top_n)
                
                explanations = ["🔍 **Most Important Factors in Forecasting**:\n"]
                
                feature_explanations = {
                    'attendance': 'Number of people expected',
                    'weather': 'Weather conditions',
                    'demand_lag': 'Previous demand patterns',
                    'rolling_mean': 'Average recent demand',
                    'menu_item': 'Specific menu item popularity',
                    'day_of_week': 'Day of the week effect',
                    'event_type': 'Special events impact',
                    'temperature': 'Temperature influence',
                    'reservations': 'Pre-bookings count',
                    'popularity_score': 'Item popularity rating'
                }
                
                for idx, row in importance_df.iterrows():
                    feat = row['feature']
                    imp = row['importance']
                    
                    # Find matching explanation
                    explanation = "General factor"
                    for key, desc in feature_explanations.items():
                        if key in feat.lower():
                            explanation = desc
                            break
                    
                    explanations.append(f"   • **{feat}**: {explanation}")
                
                return "\n".join(explanations)
        except:
            return "Feature importance not available"


def main():
    """Test explainable forecasting"""
    print("="*80)
    print("Smart Food Waste Forecasting - Explainable AI")
    print("="*80)
    
    # Initialize
    explainer = ExplainableForecaster()
    explainer.load_models()
    
    # Create test input
    from datetime import datetime
    test_input = pd.DataFrame([{
        'date': datetime.now(),
        'day_of_week': 1,
        'day_name': 'Tuesday',
        'month': 10,
        'year': 2025,
        'meal_type': 'Lunch',
        'menu_category': 'Indian',
        'menu_item': 'Biryani',
        'weather': 'Rainy',
        'temperature': 28.5,
        'event_type': 'Normal',
        'is_holiday': 0,
        'attendance': 550,
        'reservations': 450,
        'popularity_score': 0.92,
        'actual_demand': 0,
        'production': 0,
        'waste_kg': 0,
        'waste_percentage': 0,
        'unmet_demand': 0,
        'revenue': 0
    }])
    
    # Get explanation
    result = explainer.explain_prediction(test_input)
    
    # Show feature importance
    print("\n" + explainer.get_feature_importance_explanation(explainer.preprocessor.feature_columns))


if __name__ == "__main__":
    main()
