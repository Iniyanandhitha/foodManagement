"""
Data Preprocessing Module
Handles feature engineering, scaling, and preparation for ML models
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
import pickle
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from backend.config import *


class DataPreprocessor:
    def __init__(self):
        self.scalers = {}
        self.encoders = {}
        self.feature_columns = []
        
    def load_data(self, filepath=None):
        """Load historical data"""
        if filepath is None:
            filepath = RAW_DATA_FILE
        
        print(f"Loading data from {filepath}...")
        df = pd.read_csv(filepath)
        df['date'] = pd.to_datetime(df['date'])
        print(f"✅ Loaded {len(df)} records")
        return df
    
    def feature_engineering(self, df):
        """Create advanced features for ML models"""
        print("Creating advanced features...")
        
        df = df.copy()
        
        # Time-based features
        df['is_weekend'] = df['day_of_week'].apply(lambda x: 1 if x >= 5 else 0)
        df['is_monday'] = df['day_of_week'].apply(lambda x: 1 if x == 0 else 0)
        df['is_friday'] = df['day_of_week'].apply(lambda x: 1 if x == 4 else 0)
        df['week_of_year'] = pd.to_datetime(df['date']).dt.isocalendar().week
        df['quarter'] = pd.to_datetime(df['date']).dt.quarter
        
        # Cyclical encoding for day of week and month
        df['day_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
        df['day_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
        df['month_sin'] = np.sin(2 * np.pi * df['month'] / 12)
        df['month_cos'] = np.cos(2 * np.pi * df['month'] / 12)
        
        # Lagged features (previous days' demand)
        df = df.sort_values(['menu_item', 'meal_type', 'date'])
        for lag in [1, 7, 14]:
            df[f'demand_lag_{lag}'] = df.groupby(['menu_item', 'meal_type'])['actual_demand'].shift(lag)
            df[f'waste_lag_{lag}'] = df.groupby(['menu_item', 'meal_type'])['waste_kg'].shift(lag)
        
        # Rolling averages
        for window in [7, 14, 30]:
            df[f'demand_rolling_mean_{window}'] = df.groupby(['menu_item', 'meal_type'])['actual_demand'].transform(
                lambda x: x.rolling(window=window, min_periods=1).mean()
            )
            df[f'demand_rolling_std_{window}'] = df.groupby(['menu_item', 'meal_type'])['actual_demand'].transform(
                lambda x: x.rolling(window=window, min_periods=1).std()
            )
        
        # Attendance features
        df['attendance_to_base_ratio'] = df['attendance'] / df['attendance'].mean()
        df['reservation_rate'] = df['reservations'] / df['attendance']
        
        # Weather interaction features
        df['temp_attendance_interaction'] = df['temperature'] * df['attendance_to_base_ratio']
        
        # Historical performance features
        df['item_avg_demand'] = df.groupby('menu_item')['actual_demand'].transform('mean')
        df['item_demand_volatility'] = df.groupby('menu_item')['actual_demand'].transform('std')
        df['category_avg_demand'] = df.groupby('menu_category')['actual_demand'].transform('mean')
        
        # Trend features
        df['demand_trend_7d'] = df.groupby(['menu_item', 'meal_type'])['actual_demand'].transform(
            lambda x: x.rolling(window=7, min_periods=1).apply(lambda y: np.polyfit(range(len(y)), y, 1)[0] if len(y) > 1 else 0)
        )
        
        # Fill NaN values from lagged features
        df = df.fillna(method='bfill').fillna(0)
        
        print(f"✅ Created {len(df.columns)} total features")
        return df
    
    def encode_categorical_features(self, df, fit=True):
        """Encode categorical variables"""
        print("Encoding categorical features...")
        
        df = df.copy()
        categorical_columns = ['meal_type', 'menu_category', 'menu_item', 
                               'weather', 'event_type', 'day_name']
        
        for col in categorical_columns:
            if col in df.columns:
                if fit:
                    le = LabelEncoder()
                    df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
                    self.encoders[col] = le
                else:
                    if col in self.encoders:
                        # Handle unseen labels
                        le = self.encoders[col]
                        df[f'{col}_encoded'] = df[col].apply(
                            lambda x: le.transform([str(x)])[0] if str(x) in le.classes_ else -1
                        )
        
        print(f"✅ Encoded {len(categorical_columns)} categorical features")
        return df
    
    def scale_features(self, df, features, fit=True):
        """Scale numerical features"""
        print("Scaling numerical features...")
        
        df = df.copy()
        
        if fit:
            scaler = StandardScaler()
            df[features] = scaler.fit_transform(df[features])
            self.scalers['standard'] = scaler
        else:
            if 'standard' in self.scalers:
                scaler = self.scalers['standard']
                df[features] = scaler.transform(df[features])
        
        print(f"✅ Scaled {len(features)} numerical features")
        return df
    
    def prepare_ml_features(self, df, target='actual_demand'):
        """Prepare final feature set for ML models"""
        print("Preparing ML feature set...")
        
        # Numerical features
        numerical_features = [
            'day_of_week', 'month', 'temperature', 'attendance', 'reservations',
            'popularity_score', 'is_holiday', 'is_weekend', 'is_monday', 'is_friday',
            'week_of_year', 'quarter', 'day_sin', 'day_cos', 'month_sin', 'month_cos',
            'attendance_to_base_ratio', 'reservation_rate', 'temp_attendance_interaction',
            'item_avg_demand', 'item_demand_volatility', 'category_avg_demand', 'demand_trend_7d'
        ]
        
        # Add lagged features
        for lag in [1, 7, 14]:
            numerical_features.extend([f'demand_lag_{lag}', f'waste_lag_{lag}'])
        
        # Add rolling features
        for window in [7, 14, 30]:
            numerical_features.extend([
                f'demand_rolling_mean_{window}',
                f'demand_rolling_std_{window}'
            ])
        
        # Encoded categorical features
        categorical_encoded = [
            'meal_type_encoded', 'menu_category_encoded', 'menu_item_encoded',
            'weather_encoded', 'event_type_encoded', 'day_name_encoded'
        ]
        
        # Combine all features
        all_features = numerical_features + categorical_encoded
        
        # Filter features that exist in dataframe
        available_features = [f for f in all_features if f in df.columns]
        self.feature_columns = available_features
        
        X = df[available_features]
        y = df[target] if target in df.columns else None
        
        print(f"✅ Prepared {len(available_features)} features for ML")
        return X, y, available_features
    
    def split_data(self, X, y, test_size=0.2, val_size=0.1):
        """Split data into train, validation, and test sets"""
        print("Splitting data into train/val/test sets...")
        
        # First split: train+val and test
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, shuffle=True
        )
        
        # Second split: train and val
        val_ratio = val_size / (1 - test_size)
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=val_ratio, random_state=42, shuffle=True
        )
        
        print(f"✅ Train: {len(X_train)}, Val: {len(X_val)}, Test: {len(X_test)}")
        return X_train, X_val, X_test, y_train, y_val, y_test
    
    def preprocess_pipeline(self, df, target='actual_demand', fit=True):
        """Complete preprocessing pipeline"""
        print("\n" + "=" * 80)
        print("PREPROCESSING PIPELINE")
        print("=" * 80)
        
        # Feature engineering
        df = self.feature_engineering(df)
        
        # Encode categorical
        df = self.encode_categorical_features(df, fit=fit)
        
        # Prepare features
        X, y, features = self.prepare_ml_features(df, target=target)
        
        # Scale features
        numerical_features = [f for f in features if f not in 
                             ['meal_type_encoded', 'menu_category_encoded', 'menu_item_encoded',
                              'weather_encoded', 'event_type_encoded', 'day_name_encoded']]
        
        X = self.scale_features(X, numerical_features, fit=fit)
        
        print("=" * 80)
        return X, y, df
    
    def save_preprocessor(self, filepath=None):
        """Save preprocessor state"""
        if filepath is None:
            filepath = MODELS_DIR / "preprocessor.pkl"
        
        with open(filepath, 'wb') as f:
            pickle.dump({
                'scalers': self.scalers,
                'encoders': self.encoders,
                'feature_columns': self.feature_columns
            }, f)
        print(f"✅ Preprocessor saved to {filepath}")
    
    def load_preprocessor(self, filepath=None):
        """Load preprocessor state"""
        if filepath is None:
            filepath = MODELS_DIR / "preprocessor.pkl"
        
        with open(filepath, 'rb') as f:
            state = pickle.load(f)
            self.scalers = state['scalers']
            self.encoders = state['encoders']
            self.feature_columns = state['feature_columns']
        print(f"✅ Preprocessor loaded from {filepath}")


def main():
    """Main preprocessing function"""
    print("=" * 80)
    print("Smart Food Waste Forecasting - Data Preprocessing")
    print("=" * 80)
    
    # Initialize preprocessor
    preprocessor = DataPreprocessor()
    
    # Load data
    df = preprocessor.load_data()
    
    # Run preprocessing pipeline
    X, y, processed_df = preprocessor.preprocess_pipeline(df)
    
    # Split data
    X_train, X_val, X_test, y_train, y_val, y_test = preprocessor.split_data(X, y)
    
    # Save preprocessor
    preprocessor.save_preprocessor()
    
    # Save processed data
    processed_df.to_csv(PROCESSED_DATA_FILE, index=False)
    print(f"✅ Processed data saved to {PROCESSED_DATA_FILE}")
    
    # Print summary
    print("\n" + "=" * 80)
    print("PREPROCESSING SUMMARY")
    print("=" * 80)
    print(f"Total features: {X.shape[1]}")
    print(f"Training samples: {len(X_train)}")
    print(f"Validation samples: {len(X_val)}")
    print(f"Test samples: {len(X_test)}")
    print(f"\nFeature list:")
    for i, feat in enumerate(preprocessor.feature_columns, 1):
        print(f"  {i}. {feat}")
    print("=" * 80)
    
    return X_train, X_val, X_test, y_train, y_val, y_test, preprocessor


if __name__ == "__main__":
    main()
