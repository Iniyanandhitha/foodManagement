"""
Data Generation Module
Generates synthetic historical data for cafeteria food demand forecasting
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
from backend.config import *

class DataGenerator:
    def __init__(self, start_date="2023-01-01", num_days=730):
        """
        Initialize data generator
        
        Args:
            start_date: Starting date for data generation
            num_days: Number of days to generate data for (default 2 years)
        """
        self.start_date = pd.to_datetime(start_date)
        self.num_days = num_days
        self.menu_items = self._create_menu_items()
        
    def _create_menu_items(self):
        """Create a comprehensive menu database"""
        menu_db = {
            "Breakfast": {
                "Indian": ["Idli Sambar", "Dosa", "Poha", "Upma", "Paratha"],
                "Continental": ["Pancakes", "French Toast", "Omelette", "Cereal"],
                "South Indian": ["Vada", "Pongal", "Uttapam", "Rava Idli"],
                "Healthy": ["Fruit Bowl", "Oats", "Smoothie Bowl", "Sprouts Salad"]
            },
            "Lunch": {
                "Indian": ["Dal Rice", "Chole Bhature", "Rajma Rice", "Paneer Curry", "Biryani"],
                "Chinese": ["Fried Rice", "Noodles", "Manchurian", "Spring Rolls"],
                "Continental": ["Pasta", "Pizza", "Burger", "Sandwich"],
                "South Indian": ["Sambar Rice", "Rasam Rice", "Curd Rice", "Lemon Rice"],
                "Healthy": ["Salad Bowl", "Grilled Chicken", "Quinoa Bowl"]
            },
            "Dinner": {
                "Indian": ["Roti Sabzi", "Paratha", "Pulao", "Khichdi"],
                "Chinese": ["Fried Rice", "Hakka Noodles", "Chowmein"],
                "Continental": ["Pasta", "Soup", "Grilled Sandwich"],
                "Italian": ["Pizza", "Risotto", "Lasagna"]
            },
            "Snacks": {
                "Fast Food": ["Samosa", "Pakora", "Vada Pav", "Pav Bhaji"],
                "Desserts": ["Ice Cream", "Gulab Jamun", "Jalebi", "Cake"],
                "Healthy": ["Fresh Juice", "Fruit Chat", "Roasted Nuts"]
            }
        }
        return menu_db
    
    def generate_historical_data(self):
        """Generate comprehensive historical data"""
        print("Generating historical cafeteria data...")
        
        data = []
        date = self.start_date
        
        for day in range(self.num_days):
            current_date = date + timedelta(days=day)
            day_of_week = current_date.dayofweek
            month = current_date.month
            
            # Determine if special event
            event_type = self._get_event_type(current_date, day_of_week)
            
            # Generate data for each meal type
            for meal_type in ["Breakfast", "Lunch", "Dinner", "Snacks"]:
                # Select menu items for this meal
                categories = list(self.menu_items[meal_type].keys())
                
                for _ in range(random.randint(2, 4)):  # 2-4 items per meal
                    category = random.choice(categories)
                    item = random.choice(self.menu_items[meal_type][category])
                    
                    # Generate weather
                    weather = self._get_weather(month)
                    
                    # Generate attendance
                    base_attendance = 500
                    attendance = self._get_attendance(day_of_week, event_type, base_attendance)
                    
                    # Generate reservations
                    reservations = int(attendance * random.uniform(0.6, 0.9))
                    
                    # Calculate base demand
                    base_demand = self._calculate_base_demand(
                        meal_type, category, item, day_of_week, 
                        weather, event_type, attendance
                    )
                    
                    # Add randomness
                    actual_demand = int(base_demand * random.uniform(0.85, 1.15))
                    
                    # Production (with typical overproduction)
                    production = int(actual_demand * random.uniform(1.05, 1.35))
                    
                    # Calculate waste
                    waste = max(0, production - actual_demand)
                    waste_percentage = (waste / production * 100) if production > 0 else 0
                    
                    # Calculate unmet demand (if underproduction)
                    unmet_demand = max(0, actual_demand - production)
                    
                    # Temperature
                    temperature = self._get_temperature(month, weather)
                    
                    # Popularity score (for the item)
                    popularity = random.uniform(0.5, 1.0)
                    
                    data.append({
                        'date': current_date,
                        'day_of_week': day_of_week,
                        'day_name': current_date.strftime('%A'),
                        'month': month,
                        'year': current_date.year,
                        'meal_type': meal_type,
                        'menu_category': category,
                        'menu_item': item,
                        'weather': weather,
                        'temperature': temperature,
                        'event_type': event_type,
                        'is_holiday': 1 if event_type in ['Holiday', 'Festival'] else 0,
                        'attendance': attendance,
                        'reservations': reservations,
                        'popularity_score': round(popularity, 2),
                        'actual_demand': actual_demand,
                        'production': production,
                        'waste_kg': waste,
                        'waste_percentage': round(waste_percentage, 2),
                        'unmet_demand': unmet_demand,
                        'revenue': actual_demand * random.uniform(50, 150)
                    })
            
            if (day + 1) % 100 == 0:
                print(f"Generated data for {day + 1} days...")
        
        df = pd.DataFrame(data)
        df.to_csv(RAW_DATA_FILE, index=False)
        print(f"\n✅ Historical data saved to {RAW_DATA_FILE}")
        print(f"Total records: {len(df)}")
        print(f"Date range: {df['date'].min()} to {df['date'].max()}")
        return df
    
    def _get_event_type(self, date, day_of_week):
        """Determine if date has special events"""
        # Weekends
        if day_of_week >= 5:
            return "Normal"
        
        # Random holidays/festivals (5% chance)
        if random.random() < 0.05:
            return random.choice(["Holiday", "Festival"])
        
        # Exam periods (specific months)
        if date.month in [5, 11]:  # May, November
            if random.random() < 0.15:
                return "Exam"
        
        # Sports/Cultural events (3% chance)
        if random.random() < 0.03:
            return random.choice(["Sports Day", "Cultural Event"])
        
        return "Normal"
    
    def _get_weather(self, month):
        """Get weather based on season"""
        if month in [6, 7, 8, 9]:  # Monsoon
            return random.choices(
                ["Rainy", "Cloudy", "Stormy", "Sunny"],
                weights=[0.5, 0.3, 0.1, 0.1]
            )[0]
        elif month in [12, 1, 2]:  # Winter
            return random.choices(
                ["Sunny", "Cloudy", "Foggy"],
                weights=[0.5, 0.3, 0.2]
            )[0]
        else:  # Summer
            return random.choices(
                ["Sunny", "Cloudy", "Rainy"],
                weights=[0.7, 0.2, 0.1]
            )[0]
    
    def _get_attendance(self, day_of_week, event_type, base):
        """Calculate attendance based on various factors"""
        attendance = base
        
        # Weekend effect
        if day_of_week >= 5:
            attendance *= 0.3
        
        # Event effects
        if event_type == "Holiday":
            attendance *= 0.2
        elif event_type == "Exam":
            attendance *= 1.3
        elif event_type in ["Sports Day", "Cultural Event"]:
            attendance *= 1.5
        
        return int(attendance * random.uniform(0.9, 1.1))
    
    def _calculate_base_demand(self, meal_type, category, item, 
                                day_of_week, weather, event_type, attendance):
        """Calculate base demand with multiple factors"""
        # Base demand as percentage of attendance
        base_rates = {
            "Breakfast": 0.6,
            "Lunch": 0.9,
            "Dinner": 0.7,
            "Snacks": 0.4
        }
        
        demand = attendance * base_rates[meal_type]
        
        # Weather effects
        if weather == "Rainy":
            if category == "Indian":
                demand *= 1.2  # People prefer hot Indian food in rain
        elif weather == "Sunny":
            if category == "Healthy":
                demand *= 1.15
        
        # Day of week effects
        if day_of_week == 0:  # Monday
            demand *= 0.95
        elif day_of_week == 4:  # Friday
            demand *= 1.05
        
        # Category popularity
        category_multiplier = {
            "Indian": 1.0,
            "Chinese": 0.85,
            "Continental": 0.75,
            "South Indian": 0.9,
            "Italian": 0.7,
            "Fast Food": 0.8,
            "Healthy": 0.65,
            "Desserts": 0.5
        }
        
        demand *= category_multiplier.get(category, 0.8)
        
        # Distribute across items
        return int(demand / random.randint(2, 4))
    
    def _get_temperature(self, month, weather):
        """Get temperature based on month and weather"""
        base_temps = {
            1: 18, 2: 20, 3: 25, 4: 30, 5: 35, 6: 32,
            7: 28, 8: 27, 9: 28, 10: 27, 11: 22, 12: 18
        }
        
        temp = base_temps[month]
        
        if weather == "Rainy":
            temp -= random.randint(3, 7)
        elif weather == "Sunny":
            temp += random.randint(2, 5)
        
        return temp + random.uniform(-2, 2)
    
    def generate_waste_logs(self, df):
        """Generate detailed waste logs with IoT sensor data"""
        print("\nGenerating waste logs...")
        
        waste_data = []
        
        for _, row in df.iterrows():
            if row['waste_kg'] > 0:
                # Simulate multiple waste measurements throughout the day
                num_measurements = random.randint(3, 8)
                waste_per_measurement = row['waste_kg'] / num_measurements
                
                for i in range(num_measurements):
                    timestamp = pd.to_datetime(row['date']) + timedelta(
                        hours=random.randint(0, 23),
                        minutes=random.randint(0, 59)
                    )
                    
                    waste_data.append({
                        'timestamp': timestamp,
                        'date': row['date'],
                        'meal_type': row['meal_type'],
                        'menu_item': row['menu_item'],
                        'waste_kg': round(waste_per_measurement, 2),
                        'sensor_id': f"SENSOR_{random.randint(1, 5)}",
                        'bin_location': random.choice(['Kitchen', 'Dining Hall', 'Service Area']),
                        'waste_type': random.choice(['Plate Waste', 'Preparation Waste', 'Expired'])
                    })
        
        waste_df = pd.DataFrame(waste_data)
        waste_df = waste_df.sort_values('timestamp')
        waste_df.to_csv(WASTE_DATA_FILE, index=False)
        print(f"✅ Waste logs saved to {WASTE_DATA_FILE}")
        print(f"Total waste records: {len(waste_df)}")
        
        return waste_df
    
    def generate_ingredient_mapping(self):
        """Generate ingredient requirements for menu items"""
        print("\nGenerating ingredient mappings...")
        
        ingredients_db = {
            "Rice": {"unit": "kg", "co2_per_unit": 2.7, "water_per_unit": 2500},
            "Wheat Flour": {"unit": "kg", "co2_per_unit": 1.2, "water_per_unit": 1800},
            "Lentils": {"unit": "kg", "co2_per_unit": 0.9, "water_per_unit": 5000},
            "Vegetables": {"unit": "kg", "co2_per_unit": 0.4, "water_per_unit": 300},
            "Paneer": {"unit": "kg", "co2_per_unit": 8.0, "water_per_unit": 5000},
            "Chicken": {"unit": "kg", "co2_per_unit": 6.9, "water_per_unit": 4300},
            "Oil": {"unit": "liter", "co2_per_unit": 3.0, "water_per_unit": 2000},
            "Spices": {"unit": "kg", "co2_per_unit": 1.5, "water_per_unit": 500},
            "Milk": {"unit": "liter", "co2_per_unit": 1.9, "water_per_unit": 1000},
            "Eggs": {"unit": "dozen", "co2_per_unit": 4.8, "water_per_unit": 3300}
        }
        
        ingredient_data = []
        
        # Create ingredient mappings for each menu item
        for meal_type, categories in self.menu_items.items():
            for category, items in categories.items():
                for item in items:
                    # Assign random ingredients (2-5 per item)
                    num_ingredients = random.randint(2, 5)
                    selected_ingredients = random.sample(list(ingredients_db.keys()), num_ingredients)
                    
                    for ingredient in selected_ingredients:
                        ingredient_data.append({
                            'menu_item': item,
                            'meal_type': meal_type,
                            'category': category,
                            'ingredient': ingredient,
                            'quantity_per_serving': round(random.uniform(0.05, 0.3), 2),
                            'unit': ingredients_db[ingredient]['unit'],
                            'co2_per_unit': ingredients_db[ingredient]['co2_per_unit'],
                            'water_per_unit': ingredients_db[ingredient]['water_per_unit']
                        })
        
        ingredient_df = pd.DataFrame(ingredient_data)
        ingredient_df.to_csv(INGREDIENT_DATA_FILE, index=False)
        print(f"✅ Ingredient mappings saved to {INGREDIENT_DATA_FILE}")
        print(f"Total ingredient mappings: {len(ingredient_df)}")
        
        return ingredient_df


def main():
    """Main function to generate all data"""
    print("=" * 80)
    print("Smart Food Waste Forecasting - Data Generation")
    print("=" * 80)
    
    # Create data generator
    generator = DataGenerator(start_date="2023-01-01", num_days=730)
    
    # Generate historical data
    df = generator.generate_historical_data()
    
    # Generate waste logs
    waste_df = generator.generate_waste_logs(df)
    
    # Generate ingredient mappings
    ingredient_df = generator.generate_ingredient_mapping()
    
    # Print summary statistics
    print("\n" + "=" * 80)
    print("DATA GENERATION SUMMARY")
    print("=" * 80)
    print(f"Total food items served: {df['actual_demand'].sum():,.0f}")
    print(f"Total food produced: {df['production'].sum():,.0f} kg")
    print(f"Total food waste: {df['waste_kg'].sum():,.0f} kg")
    print(f"Average waste percentage: {df['waste_percentage'].mean():.2f}%")
    print(f"Total unmet demand: {df['unmet_demand'].sum():,.0f}")
    print(f"\nUnique menu items: {df['menu_item'].nunique()}")
    print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")
    print("=" * 80)


if __name__ == "__main__":
    main()
