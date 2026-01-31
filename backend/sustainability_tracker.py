"""
Sustainability Impact Tracker
Calculates and tracks environmental impact metrics
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import sys
import json

sys.path.append(str(Path(__file__).parent.parent))
from backend.config import *


class SustainabilityTracker:
    """Track environmental impact of food waste reduction"""
    
    def __init__(self):
        self.metrics_history = []
        self.baseline_metrics = None
        
    def calculate_waste_impact(self, waste_kg):
        """Calculate environmental impact of food waste"""
        impact = {
            'waste_kg': round(waste_kg, 2),
            'co2_emissions_kg': round(waste_kg * CO2_PER_KG, 2),
            'water_footprint_liters': round(waste_kg * WATER_PER_KG, 2),
            'cost_inr': round(waste_kg * COST_PER_KG, 2)
        }
        return impact
    
    def calculate_waste_reduction(self, actual_waste_kg, predicted_optimal_waste_kg):
        """Calculate waste reduction achieved"""
        reduction_kg = actual_waste_kg - predicted_optimal_waste_kg
        reduction_percentage = (reduction_kg / actual_waste_kg * 100) if actual_waste_kg > 0 else 0
        
        # Environmental savings
        co2_saved = reduction_kg * CO2_PER_KG
        water_saved = reduction_kg * WATER_PER_KG
        cost_saved = reduction_kg * COST_PER_KG
        
        return {
            'waste_reduction_kg': round(reduction_kg, 2),
            'waste_reduction_%': round(reduction_percentage, 2),
            'co2_saved_kg': round(co2_saved, 2),
            'water_saved_liters': round(water_saved, 2),
            'cost_saved_inr': round(cost_saved, 2)
        }
    
    def track_daily_sustainability(self, date, production_kg, actual_demand_kg, waste_kg):
        """Track daily sustainability metrics"""
        # Calculate metrics
        waste_percentage = (waste_kg / production_kg * 100) if production_kg > 0 else 0
        
        impact = self.calculate_waste_impact(waste_kg)
        
        daily_metrics = {
            'date': date,
            'production_kg': round(production_kg, 2),
            'consumption_kg': round(actual_demand_kg, 2),
            'waste_kg': round(waste_kg, 2),
            'waste_%': round(waste_percentage, 2),
            'co2_emissions_kg': impact['co2_emissions_kg'],
            'water_footprint_liters': impact['water_footprint_liters'],
            'cost_impact_inr': impact['cost_inr'],
            'timestamp': datetime.now()
        }
        
        self.metrics_history.append(daily_metrics)
        return daily_metrics
    
    def get_weekly_summary(self, start_date=None, end_date=None):
        """Get weekly sustainability summary"""
        if not self.metrics_history:
            return None
        
        df = pd.DataFrame(self.metrics_history)
        df['date'] = pd.to_datetime(df['date'])
        
        if start_date:
            df = df[df['date'] >= pd.to_datetime(start_date)]
        if end_date:
            df = df[df['date'] <= pd.to_datetime(end_date)]
        
        if len(df) == 0:
            return None
        
        summary = {
            'period': f"{df['date'].min().date()} to {df['date'].max().date()}",
            'total_production_kg': round(df['production_kg'].sum(), 2),
            'total_consumption_kg': round(df['consumption_kg'].sum(), 2),
            'total_waste_kg': round(df['waste_kg'].sum(), 2),
            'avg_waste_%': round(df['waste_%'].mean(), 2),
            'total_co2_emissions_kg': round(df['co2_emissions_kg'].sum(), 2),
            'total_water_footprint_liters': round(df['water_footprint_liters'].sum(), 2),
            'total_cost_impact_inr': round(df['cost_impact_inr'].sum(), 2),
            'days_tracked': len(df)
        }
        
        return summary
    
    def get_monthly_summary(self, year, month):
        """Get monthly sustainability summary"""
        if not self.metrics_history:
            return None
        
        df = pd.DataFrame(self.metrics_history)
        df['date'] = pd.to_datetime(df['date'])
        
        df = df[(df['date'].dt.year == year) & (df['date'].dt.month == month)]
        
        if len(df) == 0:
            return None
        
        summary = {
            'period': f"{year}-{month:02d}",
            'total_production_kg': round(df['production_kg'].sum(), 2),
            'total_consumption_kg': round(df['consumption_kg'].sum(), 2),
            'total_waste_kg': round(df['waste_kg'].sum(), 2),
            'avg_waste_%': round(df['waste_%'].mean(), 2),
            'total_co2_emissions_kg': round(df['co2_emissions_kg'].sum(), 2),
            'total_co2_emissions_tons': round(df['co2_emissions_kg'].sum() / 1000, 2),
            'total_water_footprint_liters': round(df['water_footprint_liters'].sum(), 2),
            'total_water_footprint_m3': round(df['water_footprint_liters'].sum() / 1000, 2),
            'total_cost_impact_inr': round(df['cost_impact_inr'].sum(), 2),
            'days_tracked': len(df),
            'best_day': df.loc[df['waste_%'].idxmin()]['date'].date() if len(df) > 0 else None,
            'worst_day': df.loc[df['waste_%'].idxmax()]['date'].date() if len(df) > 0 else None
        }
        
        return summary
    
    def set_baseline(self, baseline_waste_percentage=25):
        """Set baseline metrics before AI implementation"""
        self.baseline_metrics = {
            'waste_%': baseline_waste_percentage,
            'description': 'Baseline before AI forecasting implementation'
        }
        print(f"✅ Baseline set: {baseline_waste_percentage}% food waste")
    
    def calculate_improvement(self, current_waste_percentage):
        """Calculate improvement vs baseline"""
        if not self.baseline_metrics:
            return None
        
        baseline = self.baseline_metrics['waste_%']
        improvement = baseline - current_waste_percentage
        improvement_percentage = (improvement / baseline * 100) if baseline > 0 else 0
        
        return {
            'baseline_waste_%': baseline,
            'current_waste_%': round(current_waste_percentage, 2),
            'absolute_improvement_%': round(improvement, 2),
            'relative_improvement_%': round(improvement_percentage, 2)
        }
    
    def generate_sustainability_report(self):
        """Generate comprehensive sustainability report"""
        if not self.metrics_history:
            return "No data available for report generation"
        
        df = pd.DataFrame(self.metrics_history)
        
        report = []
        report.append("="*80)
        report.append("SUSTAINABILITY IMPACT REPORT")
        report.append("="*80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Data Period: {df['date'].min().date()} to {df['date'].max().date()}")
        report.append("")
        
        # Overall metrics
        report.append("📊 OVERALL METRICS")
        report.append("-"*80)
        report.append(f"Total Food Produced: {df['production_kg'].sum():,.2f} kg")
        report.append(f"Total Food Consumed: {df['consumption_kg'].sum():,.2f} kg")
        report.append(f"Total Food Waste: {df['waste_kg'].sum():,.2f} kg")
        report.append(f"Average Waste Rate: {df['waste_%'].mean():.2f}%")
        report.append("")
        
        # Environmental impact
        report.append("🌍 ENVIRONMENTAL IMPACT")
        report.append("-"*80)
        total_co2 = df['co2_emissions_kg'].sum()
        total_water = df['water_footprint_liters'].sum()
        
        report.append(f"CO₂ Emissions: {total_co2:,.2f} kg ({total_co2/1000:.2f} tons)")
        report.append(f"   Equivalent to: {total_co2/0.404:.0f} km driven by average car")
        report.append(f"Water Footprint: {total_water:,.2f} liters ({total_water/1000:.2f} m³)")
        report.append(f"   Equivalent to: {total_water/200:.0f} days of drinking water for one person")
        report.append("")
        
        # Cost impact
        report.append("💰 ECONOMIC IMPACT")
        report.append("-"*80)
        total_cost = df['cost_impact_inr'].sum()
        report.append(f"Total Waste Cost: ₹{total_cost:,.2f}")
        report.append(f"Average Daily Waste Cost: ₹{total_cost/len(df):,.2f}")
        report.append("")
        
        # Improvement tracking
        if self.baseline_metrics:
            current_avg = df['waste_%'].mean()
            improvement = self.calculate_improvement(current_avg)
            
            report.append("📈 IMPROVEMENT vs BASELINE")
            report.append("-"*80)
            report.append(f"Baseline Waste Rate: {improvement['baseline_waste_%']}%")
            report.append(f"Current Waste Rate: {improvement['current_waste_%']}%")
            report.append(f"Absolute Improvement: {improvement['absolute_improvement_%']}%")
            report.append(f"Relative Improvement: {improvement['relative_improvement_%']:.1f}%")
            report.append("")
        
        # Projected annual savings
        days_tracked = len(df)
        if days_tracked > 0:
            daily_avg_waste = df['waste_kg'].mean()
            annual_waste = daily_avg_waste * 365
            annual_co2 = annual_waste * CO2_PER_KG
            annual_water = annual_waste * WATER_PER_KG
            annual_cost = annual_waste * COST_PER_KG
            
            report.append("🎯 PROJECTED ANNUAL IMPACT (if maintained)")
            report.append("-"*80)
            report.append(f"Annual Food Waste: {annual_waste:,.2f} kg")
            report.append(f"Annual CO₂ Emissions: {annual_co2/1000:,.2f} tons")
            report.append(f"Annual Water Footprint: {annual_water/1000:,.2f} m³")
            report.append(f"Annual Cost Impact: ₹{annual_cost:,.2f}")
            report.append("")
            
            # Potential savings with AI
            if self.baseline_metrics:
                baseline_waste = self.baseline_metrics['waste_%']
                current_waste = df['waste_%'].mean()
                waste_reduction = (baseline_waste - current_waste) / 100
                
                potential_savings_kg = annual_waste * waste_reduction
                potential_co2_saved = potential_savings_kg * CO2_PER_KG
                potential_water_saved = potential_savings_kg * WATER_PER_KG
                potential_cost_saved = potential_savings_kg * COST_PER_KG
                
                report.append("💚 POTENTIAL ANNUAL SAVINGS WITH AI")
                report.append("-"*80)
                report.append(f"Food Waste Reduced: {potential_savings_kg:,.2f} kg")
                report.append(f"CO₂ Emissions Avoided: {potential_co2_saved/1000:,.2f} tons")
                report.append(f"Water Saved: {potential_water_saved/1000:,.2f} m³")
                report.append(f"Cost Savings: ₹{potential_cost_saved:,.2f}")
                report.append("")
        
        report.append("="*80)
        
        return "\n".join(report)
    
    def export_to_json(self, filepath=None):
        """Export metrics to JSON file"""
        if filepath is None:
            filepath = DATA_DIR / f"sustainability_metrics_{datetime.now().strftime('%Y%m%d')}.json"
        
        export_data = {
            'export_date': datetime.now().isoformat(),
            'baseline_metrics': self.baseline_metrics,
            'metrics_history': [
                {k: v.isoformat() if isinstance(v, datetime) else v for k, v in m.items()}
                for m in self.metrics_history
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"✅ Sustainability metrics exported to {filepath}")


def main():
    """Test sustainability tracking"""
    print("="*80)
    print("Smart Food Waste Forecasting - Sustainability Tracker")
    print("="*80)
    
    # Initialize tracker
    tracker = SustainabilityTracker()
    tracker.set_baseline(baseline_waste_percentage=25)
    
    # Simulate tracking for 30 days
    print("\n📊 Simulating 30 days of tracking...")
    start_date = datetime.now() - timedelta(days=30)
    
    for i in range(30):
        date = start_date + timedelta(days=i)
        
        # Simulate daily data
        production = np.random.uniform(200, 300)
        # Waste decreases over time as AI improves
        waste_rate = 0.25 - (i * 0.005)  # Gradually reducing from 25% to 10%
        waste = production * max(waste_rate, 0.10)
        consumption = production - waste
        
        tracker.track_daily_sustainability(date, production, consumption, waste)
    
    print("✅ Tracking complete\n")
    
    # Generate report
    report = tracker.generate_sustainability_report()
    print(report)
    
    # Export data
    tracker.export_to_json()


if __name__ == "__main__":
    main()
