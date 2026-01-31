"""
IoT Waste Feedback System Simulation
Simulates IoT sensors for waste measurement and provides feedback to ML models
"""

import random
import time
from datetime import datetime, date
from pathlib import Path
import sys
import json

sys.path.append(str(Path(__file__).parent.parent))
from backend.config import *


class IoTWasteSensor:
    """Simulates an IoT waste sensor"""
    
    def __init__(self, sensor_id, location, max_capacity_kg=50):
        self.sensor_id = sensor_id
        self.location = location
        self.max_capacity_kg = max_capacity_kg
        self.current_weight_kg = 0
        self.measurements = []
        self.status = "active"
        
    def add_waste(self, weight_kg):
        """Simulate adding waste to the bin"""
        self.current_weight_kg += weight_kg
        
        measurement = {
            'sensor_id': self.sensor_id,
            'location': self.location,
            'weight_kg': round(self.current_weight_kg, 2),
            'timestamp': datetime.now(),
            'capacity_used_%': round((self.current_weight_kg / self.max_capacity_kg) * 100, 2)
        }
        
        self.measurements.append(measurement)
        
        # Alert if near capacity
        if self.current_weight_kg >= self.max_capacity_kg * 0.9:
            measurement['alert'] = 'HIGH_CAPACITY'
            print(f"⚠️  Sensor {self.sensor_id}: Near capacity at {measurement['capacity_used_%']}%")
        
        return measurement
    
    def empty_bin(self):
        """Simulate emptying the bin"""
        total_waste = self.current_weight_kg
        self.current_weight_kg = 0
        
        print(f"🗑️  Sensor {self.sensor_id}: Bin emptied. Total waste collected: {total_waste:.2f} kg")
        
        return {
            'sensor_id': self.sensor_id,
            'location': self.location,
            'total_waste_collected_kg': round(total_waste, 2),
            'timestamp': datetime.now()
        }
    
    def get_status(self):
        """Get current sensor status"""
        return {
            'sensor_id': self.sensor_id,
            'location': self.location,
            'current_weight_kg': round(self.current_weight_kg, 2),
            'capacity_used_%': round((self.current_weight_kg / self.max_capacity_kg) * 100, 2),
            'status': self.status,
            'total_measurements': len(self.measurements)
        }


class IoTWasteMonitoringSystem:
    """Manages multiple IoT waste sensors"""
    
    def __init__(self):
        self.sensors = {}
        self.waste_logs = []
        self.initialize_sensors()
        
    def initialize_sensors(self):
        """Initialize sensors at different locations"""
        locations = [
            ('Kitchen', 50),
            ('Dining Hall', 30),
            ('Service Area', 40),
            ('Prep Station', 35),
            ('Disposal Area', 60)
        ]
        
        for idx, (location, capacity) in enumerate(locations, 1):
            sensor_id = f"SENSOR_{idx:03d}"
            self.sensors[sensor_id] = IoTWasteSensor(sensor_id, location, capacity)
        
        print(f"✅ Initialized {len(self.sensors)} IoT waste sensors")
    
    def record_waste(self, sensor_id, weight_kg, meal_type=None, menu_item=None, waste_type=None):
        """Record waste measurement from sensor"""
        if sensor_id not in self.sensors:
            print(f"⚠️  Sensor {sensor_id} not found")
            return None
        
        sensor = self.sensors[sensor_id]
        measurement = sensor.add_waste(weight_kg)
        
        # Enhanced log with meal information
        waste_log = {
            **measurement,
            'meal_type': meal_type,
            'menu_item': menu_item,
            'waste_type': waste_type or 'General',
            'date': datetime.now().date()
        }
        
        self.waste_logs.append(waste_log)
        
        return waste_log
    
    def get_real_time_waste(self):
        """Get current waste levels from all sensors"""
        return [sensor.get_status() for sensor in self.sensors.values()]
    
    def get_total_waste_today(self):
        """Calculate total waste collected today"""
        today = datetime.now().date()
        today_logs = [log for log in self.waste_logs if log['date'] == today]
        
        total_weight = sum(log['weight_kg'] for log in today_logs)
        
        # Breakdown by waste type
        waste_by_type = {}
        for log in today_logs:
            waste_type = log.get('waste_type', 'General')
            waste_by_type[waste_type] = waste_by_type.get(waste_type, 0) + log['weight_kg']
        
        return {
            'date': today,
            'total_waste_kg': round(total_weight, 2),
            'waste_by_type': {k: round(v, 2) for k, v in waste_by_type.items()},
            'number_of_measurements': len(today_logs)
        }
    
    def get_waste_by_meal(self, date=None):
        """Get waste breakdown by meal type"""
        if date is None:
            date = datetime.now().date()
        
        date_logs = [log for log in self.waste_logs if log['date'] == date]
        
        waste_by_meal = {}
        for log in date_logs:
            meal = log.get('meal_type', 'Unknown')
            if meal not in waste_by_meal:
                waste_by_meal[meal] = {'total_kg': 0, 'items': {}}
            
            waste_by_meal[meal]['total_kg'] += log['weight_kg']
            
            item = log.get('menu_item', 'Unknown')
            if item not in waste_by_meal[meal]['items']:
                waste_by_meal[meal]['items'][item] = 0
            waste_by_meal[meal]['items'][item] += log['weight_kg']
        
        # Round values
        for meal in waste_by_meal:
            waste_by_meal[meal]['total_kg'] = round(waste_by_meal[meal]['total_kg'], 2)
            waste_by_meal[meal]['items'] = {k: round(v, 2) for k, v in waste_by_meal[meal]['items'].items()}
        
        return waste_by_meal
    
    def simulate_day_waste_collection(self, meal_schedule):
        """Simulate waste collection for a full day"""
        print("\n🤖 Simulating IoT waste collection for the day...")
        
        for meal in meal_schedule:
            meal_type = meal['type']
            items = meal['items']
            
            print(f"\n{meal_type}:")
            
            for item in items:
                # Simulate waste from each item
                waste_amount = random.uniform(5, 20)  # kg
                sensor_id = random.choice(list(self.sensors.keys()))
                waste_type = random.choice(['Plate Waste', 'Preparation Waste', 'Expired'])
                
                log = self.record_waste(
                    sensor_id=sensor_id,
                    weight_kg=waste_amount,
                    meal_type=meal_type,
                    menu_item=item,
                    waste_type=waste_type
                )
                
                if log:
                    print(f"  • {item}: {waste_amount:.2f} kg ({waste_type}) → {log['location']}")
        
        # Show daily summary
        summary = self.get_total_waste_today()
        print(f"\n📊 Daily Summary:")
        print(f"   Total Waste: {summary['total_waste_kg']} kg")
        print(f"   Measurements: {summary['number_of_measurements']}")
        print(f"   By Type: {summary['waste_by_type']}")
    
    def generate_waste_heatmap_data(self, days=7):
        """Generate data for waste heatmap visualization"""
        from collections import defaultdict
        
        heatmap_data = defaultdict(lambda: defaultdict(float))
        
        for log in self.waste_logs[-days*50:]:  # Last N days (approx)
            meal = log.get('meal_type', 'Unknown')
            item = log.get('menu_item', 'Unknown')
            heatmap_data[meal][item] += log['weight_kg']
        
        # Convert to list format for visualization
        heatmap_list = []
        for meal, items in heatmap_data.items():
            for item, waste in items.items():
                heatmap_list.append({
                    'meal_type': meal,
                    'menu_item': item,
                    'waste_kg': round(waste, 2)
                })
        
        return sorted(heatmap_list, key=lambda x: x['waste_kg'], reverse=True)
    
    def get_alert_recommendations(self):
        """Generate recommendations based on waste patterns"""
        recommendations = []
        
        # Check for high waste items
        waste_by_meal = self.get_waste_by_meal()
        
        for meal, data in waste_by_meal.items():
            if data['total_kg'] > 50:  # High waste threshold
                recommendations.append({
                    'type': 'HIGH_WASTE',
                    'meal': meal,
                    'message': f"⚠️ High waste detected in {meal}: {data['total_kg']} kg",
                    'recommendation': f"Consider reducing production for {meal}"
                })
            
            # Check individual items
            for item, waste in data['items'].items():
                if waste > 15:  # High item waste
                    recommendations.append({
                        'type': 'HIGH_ITEM_WASTE',
                        'item': item,
                        'waste_kg': waste,
                        'message': f"⚠️ High waste for {item}: {waste} kg",
                        'recommendation': f"Review demand forecasting for {item} or consider menu adjustment"
                    })
        
        return recommendations
    
    def export_waste_data(self, filepath=None):
        """Export waste data to file"""
        if filepath is None:
            filepath = DATA_DIR / f"iot_waste_logs_{datetime.now().strftime('%Y%m%d')}.json"
        
        export_data = {
            'export_date': datetime.now().isoformat(),
            'sensors': [sensor.get_status() for sensor in self.sensors.values()],
            'waste_logs': [
                {k: v.isoformat() if isinstance(v, datetime) else str(v) if isinstance(v, (date, )) else v 
                 for k, v in log.items()}
                for log in self.waste_logs
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"✅ IoT waste data exported to {filepath}")


def main():
    """Test IoT waste monitoring system"""
    from datetime import date
    
    print("="*80)
    print("Smart Food Waste Forecasting - IoT Waste Monitoring System")
    print("="*80)
    
    # Initialize system
    iot_system = IoTWasteMonitoringSystem()
    
    # Simulate a day's meal schedule
    meal_schedule = [
        {
            'type': 'Breakfast',
            'items': ['Idli Sambar', 'Dosa', 'Poha']
        },
        {
            'type': 'Lunch',
            'items': ['Dal Rice', 'Roti Sabzi', 'Biryani', 'Salad']
        },
        {
            'type': 'Snacks',
            'items': ['Samosa', 'Tea', 'Biscuits']
        },
        {
            'type': 'Dinner',
            'items': ['Roti', 'Paneer Curry', 'Rice']
        }
    ]
    
    # Simulate waste collection
    iot_system.simulate_day_waste_collection(meal_schedule)
    
    # Show waste breakdown
    print("\n" + "="*80)
    print("WASTE BREAKDOWN BY MEAL")
    print("="*80)
    waste_by_meal = iot_system.get_waste_by_meal()
    for meal, data in waste_by_meal.items():
        print(f"\n{meal}: {data['total_kg']} kg")
        for item, waste in data['items'].items():
            print(f"   • {item}: {waste} kg")
    
    # Show recommendations
    print("\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80)
    recommendations = iot_system.get_alert_recommendations()
    for rec in recommendations:
        print(f"\n{rec['message']}")
        print(f"   ➜ {rec['recommendation']}")
    
    # Show sensor status
    print("\n" + "="*80)
    print("SENSOR STATUS")
    print("="*80)
    for sensor_status in iot_system.get_real_time_waste():
        print(f"\n{sensor_status['sensor_id']} ({sensor_status['location']}):")
        print(f"   Current: {sensor_status['current_weight_kg']} kg ({sensor_status['capacity_used_%']}% capacity)")
    
    # Export data
    iot_system.export_waste_data()
    
    print("\n" + "="*80)


if __name__ == "__main__":
    main()
