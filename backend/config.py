"""
Configuration file for Smart Food Waste Forecasting System
"""
import os
from pathlib import Path

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
STATIC_DIR = BASE_DIR / "static"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
STATIC_DIR.mkdir(exist_ok=True)

# Data Files
RAW_DATA_FILE = DATA_DIR / "historical_data.csv"
PROCESSED_DATA_FILE = DATA_DIR / "processed_data.csv"
WASTE_DATA_FILE = DATA_DIR / "waste_logs.csv"
INGREDIENT_DATA_FILE = DATA_DIR / "ingredient_mapping.csv"

# Model Paths
RF_MODEL_PATH = MODELS_DIR / "random_forest_model.pkl"
LGBM_MODEL_PATH = MODELS_DIR / "lightgbm_model.pkl"
LSTM_MODEL_PATH = MODELS_DIR / "lstm_model.h5"
TRANSFORMER_MODEL_PATH = MODELS_DIR / "transformer_model.pt"

# Forecasting Parameters
FORECAST_HORIZON = 7  # Days ahead to forecast
LOOKBACK_WINDOW = 30  # Historical days to consider
BATCH_SIZE = 32
EPOCHS = 100
LEARNING_RATE = 0.001

# Feature Categories
MENU_CATEGORIES = [
    "Indian", "Chinese", "Continental", "Italian", 
    "South Indian", "Fast Food", "Healthy", "Desserts"
]

MENU_TYPES = ["Breakfast", "Lunch", "Dinner", "Snacks"]

WEATHER_CONDITIONS = ["Sunny", "Rainy", "Cloudy", "Stormy", "Foggy"]

EVENT_TYPES = ["Normal", "Holiday", "Festival", "Exam", "Sports Day", "Cultural Event"]

# Sustainability Metrics (per kg of food waste)
CO2_PER_KG = 2.5  # kg CO2 equivalent
WATER_PER_KG = 1000  # liters of water
COST_PER_KG = 150  # INR per kg

# IoT Configuration
IOT_ENABLED = True
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
WASTE_SENSOR_TOPIC = "cafeteria/waste/bin"

# API Configuration
API_HOST = "0.0.0.0"
API_PORT = 5000
DEBUG = True

# Dashboard Configuration
DASHBOARD_PORT = 8501
REFRESH_INTERVAL = 5  # seconds

# Model Performance Thresholds
MIN_ACCURACY = 0.80
MAX_WASTE_PERCENTAGE = 0.15
TARGET_WASTE_REDUCTION = 0.40  # 40% reduction target

# Alerts Configuration
ENABLE_ALERTS = True
WASTE_THRESHOLD_KG = 50  # Alert if waste exceeds this
DEMAND_ACCURACY_THRESHOLD = 0.85

# Federated Learning (Future)
ENABLE_FEDERATED_LEARNING = False
CANTEEN_ID = "CANTEEN_001"

# Database Configuration
DB_TYPE = "sqlite"  # Options: sqlite, mongodb, postgresql
DB_PATH = DATA_DIR / "food_waste_db.sqlite"

print("Configuration loaded successfully!")
print(f"Data Directory: {DATA_DIR}")
print(f"Models Directory: {MODELS_DIR}")
