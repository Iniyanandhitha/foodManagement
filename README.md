# Smart Food Waste Management System

An intelligent machine learning-powered system designed to predict food waste in cafeterias and optimize meal preparations. This full-stack application utilizes advanced ML models, including Adaptive Forecasting and Explainable AI (XAI), to provide actionable insights for sustainability and cost reduction.

## 🎯 Project Overview

This system leverages historical data, weather patterns, and event schedules to predict crowd attendance and optimize food preparation quantities. By doing so, it aims to reduce food waste by up to **76.5%** while ensuring that demand is met.

### Key Features

*   **⚡ Gradient Boosting Prediction**: High-accuracy attendance forecasting (84.5% accuracy).
*   **📈 Adaptive Forecasting**: Self-learning models that adjust to changing trends over time.
*   **🧠 Explainable AI (XAI)**: Transperant predictions with detailed factor analysis (Weather, Events, etc.).
*   **📡 IoT Simulation**: Real-time integration capabilities for smart kitchen environments.
*   **🌱 Sustainability Tracking**: monitors CO₂, water, and cost savings in real-time.
*   **🖥️ Interactive Dashboard**: Next.js-based frontend for visualizing data and managing kitchen operations.

## 📁 Project Structure

```
Food-Management-ML/
├── frontend/                      # Next.js web application
│   ├── app/                       # App router pages and layouts
│   ├── components/                # Reusable React components
│   └── lib/                       # Utility functions
│
├── backend/                       # Backend support modules
│   ├── ml_models.py               # ML model class definitions
│   └── data_preprocessor.py       # Data cleaning and transformation
│
├── ml_api_server.py               # 🚀 Main Flask API Server (Entry Point)
├── adaptive_forecaster.py         # Rolling window forecasting logic
├── explainable_ai.py              # SHAP/LIME style explanation logic
├── iot_simulation.py              # IoT device data simulators
├── sustainability_tracker.py      # Sustainability impact calculations
│
├── models/                        # Serialized ML models (.pkl) & metadata
├── data/                          # CSV datasets (Historical, Menu, Waste logs)
│
├── start.sh                       # 🟢 Master startup script
└── install.sh                     # 📦 Dependency installation script
```

## 🚀 Quick Start

### Prerequisites

*   **Python**: 3.8+
*   **Node.js**: 16+
*   **npm**: Installed with Node.js

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/dhanush-adi/Food-Management-ML.git
    cd Food-Management-ML
    ```

2.  **Install Dependencies:**
    Run the automated install script to set up both Python (backend) and Node.js (frontend) environments.
    ```bash
    chmod +x install.sh
    ./install.sh
    ```

### Running the Application

1.  **Start Services:**
    Use the start script to launch both the Flask API and the Next.js frontend.
    ```bash
    chmod +x start.sh
    ./start.sh
    ```

2.  **Access the Dashboard:**
    Open your browser and navigate to:
    👉 **http://localhost:3000**

    The Backend API will be available at:
    👉 **http://localhost:5000**

## 💻 Tech Stack

### Frontend
*   **Framework**: [Next.js 14](https://nextjs.org/) (React)
*   **Language**: TypeScript
*   **Styling**: [Tailwind CSS](https://tailwindcss.com/)
*   **UI Components**: Lucide Icons, Framer Motion
*   **Data Visualization**: Recharts

### Backend
*   **Server**: [Flask](https://flask.palletsprojects.com/)
*   **Language**: Python 3.x
*   **Machine Learning**: Scikit-Learn (Gradient Boosting, Random Forest), NumPy, Pandas
*   **Forecasting**: Adaptive Rolling Window models
*   **Data Models**: Pickle serialization

## 📊 API Documentation

### POST `/api/predict`
Generates predictions for attendance and food preparation.

**Request Body:**
```json
{
  "date": "2025-11-04",
  "meal_type": "Lunch",
  "expected_attendance": 500,
  "reservations": 480,
  "weather": "Sunny",
  "temperature": 25,
  "isHoliday": false,
  "eventType": "None"
}
```

**Response:**
Returns predicted attendance, recommended preparation quantities per menu item, waste reduction metrics, and XAI factors.

### GET `/api/menu/<meal_type>`
Retrieves the menu items for a specific meal type (e.g., `Lunch`, `Dinner`).

### GET `/api/health`
Health check endpoint to verify system status and model loading.

## 🌿 Environmental Impact

The system tracks its contribution to sustainability:
*   **Waste Reduction**: Calculates kg of food saved.
*   **CO₂ Savings**: Estimates carbon footprint reduction.
*   **Water Conservation**: Tracks liters of water saved from wasted food production.
*   **Economic Value**: Computes direct cost savings for the cafeteria.

## 🤝 Contributing

Contributions are welcome! Please fork the repository and submit a pull request for any enhancements or bug fixes.

## 📝 License

This project is open-source and available for educational and non-commercial use.
