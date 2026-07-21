"""
What-If Scenario Simulator
Simulate AQI changes based on various environmental factors
"""

import numpy as np
from typing import Dict, List
from datetime import datetime

# ============================================
# BASE SIMULATION ENGINE
# ============================================
class WhatIfSimulator:
    """Simulate AQI changes based on environmental modifications"""
    
    def __init__(self, base_aqi: float, base_features: Dict):
        self.base_aqi = base_aqi
        self.base_features = base_features
    
    def simulate_wind_change(self, wind_speed_change: float) -> Dict:
        """
        Simulate AQI change with wind speed modification
        wind_speed_change: change in m/s (positive = increase)
        """
        current_wind = self.base_features.get('wind_speed', 3.0)
        new_wind = max(0, current_wind + wind_speed_change)
        
        # Wind disperses pollutants
        # Higher wind = lower AQI
        wind_factor = 1 - (wind_speed_change * 0.08)
        wind_factor = max(0.5, min(1.5, wind_factor))
        
        new_aqi = self.base_aqi * wind_factor
        
        return {
            'scenario': 'Wind Speed Change',
            'original_wind': current_wind,
            'new_wind': new_wind,
            'change': wind_speed_change,
            'original_aqi': self.base_aqi,
            'new_aqi': round(new_aqi, 1),
            'aqi_change': round(new_aqi - self.base_aqi, 1),
            'percent_change': round(((new_aqi - self.base_aqi) / self.base_aqi) * 100, 1)
        }
    
    def simulate_traffic_change(self, traffic_reduction_percent: float) -> Dict:
        """
        Simulate AQI change with traffic reduction
        traffic_reduction_percent: 0-100 (e.g., 50 = 50% reduction)
        """
        # Traffic contributes ~30% to urban AQI
        traffic_contribution = self.base_aqi * 0.30
        reduction_factor = traffic_reduction_percent / 100
        
        aqi_reduction = traffic_contribution * reduction_factor
        new_aqi = self.base_aqi - aqi_reduction
        
        return {
            'scenario': 'Traffic Reduction',
            'reduction_percent': traffic_reduction_percent,
            'original_aqi': self.base_aqi,
            'new_aqi': round(new_aqi, 1),
            'aqi_change': round(-aqi_reduction, 1),
            'percent_change': round((aqi_reduction / self.base_aqi) * -100, 1),
            'equivalent_to': f"Removing {int(traffic_reduction_percent * 1000)} vehicles"
        }
    
    def simulate_temperature_change(self, temp_change: float) -> Dict:
        """
        Simulate AQI change with temperature modification
        temp_change: change in °C (positive = warmer)
        """
        current_temp = self.base_features.get('temp', 25.0)
        new_temp = current_temp + temp_change
        
        # Higher temp can increase ground-level ozone
        # But also increases convection (mixing)
        if temp_change > 0:
            temp_factor = 1 + (temp_change * 0.02)
        else:
            temp_factor = 1 + (temp_change * 0.015)
        
        new_aqi = self.base_aqi * temp_factor
        
        return {
            'scenario': 'Temperature Change',
            'original_temp': current_temp,
            'new_temp': new_temp,
            'change': temp_change,
            'original_aqi': self.base_aqi,
            'new_aqi': round(new_aqi, 1),
            'aqi_change': round(new_aqi - self.base_aqi, 1),
            'percent_change': round(((new_aqi - self.base_aqi) / self.base_aqi) * 100, 1)
        }
    
    def simulate_humidity_change(self, humidity_change: float) -> Dict:
        """
        Simulate AQI change with humidity modification
        humidity_change: change in % (positive = more humid)
        """
        current_humidity = self.base_features.get('humidity', 60.0)
        new_humidity = max(0, min(100, current_humidity + humidity_change))
        
        # Higher humidity can trap pollutants
        humidity_factor = 1 + (humidity_change * 0.003)
        new_aqi = self.base_aqi * humidity_factor
        
        return {
            'scenario': 'Humidity Change',
            'original_humidity': current_humidity,
            'new_humidity': new_humidity,
            'change': humidity_change,
            'original_aqi': self.base_aqi,
            'new_aqi': round(new_aqi, 1),
            'aqi_change': round(new_aqi - self.base_aqi, 1),
            'percent_change': round(((new_aqi - self.base_aqi) / self.base_aqi) * 100, 1)
        }
    
    def simulate_rainfall(self, rainfall_mm: float) -> Dict:
        """
        Simulate AQI improvement due to rainfall
        rainfall_mm: amount of rainfall in mm
        """
        # Rainfall washes out pollutants
        # Effect saturates after ~10mm
        reduction_factor = min(0.6, rainfall_mm * 0.06)
        new_aqi = self.base_aqi * (1 - reduction_factor)
        
        return {
            'scenario': 'Rainfall Effect',
            'rainfall_mm': rainfall_mm,
            'original_aqi': self.base_aqi,
            'new_aqi': round(new_aqi, 1),
            'aqi_change': round(new_aqi - self.base_aqi, 1),
            'percent_change': round(((new_aqi - self.base_aqi) / self.base_aqi) * 100, 1),
            'washout_effect': f"{reduction_factor * 100:.0f}% pollutant removal"
        }
    
    def simulate_industrial_emissions(self, emission_change_percent: float) -> Dict:
        """
        Simulate AQI change with industrial emission changes
        emission_change_percent: -100 to +100 (negative = reduction)
        """
        # Industrial emissions contribute ~25% to AQI
        industrial_contribution = self.base_aqi * 0.25
        change_factor = emission_change_percent / 100
        
        aqi_change = industrial_contribution * change_factor
        new_aqi = self.base_aqi + aqi_change
        
        return {
            'scenario': 'Industrial Emissions',
            'emission_change': emission_change_percent,
            'original_aqi': self.base_aqi,
            'new_aqi': round(new_aqi, 1),
            'aqi_change': round(aqi_change, 1),
            'percent_change': round((aqi_change / self.base_aqi) * 100, 1)
        }
    
    def simulate_green_cover(self, green_cover_increase_percent: float) -> Dict:
        """
        Simulate AQI improvement with increased green cover
        green_cover_increase_percent: 0-100 (e.g., 20 = 20% more trees)
        """
        # Green cover can reduce AQI by ~0.5% per 1% increase
        reduction_factor = green_cover_increase_percent * 0.005
        reduction_factor = min(0.3, reduction_factor)  # Max 30% reduction
        
        new_aqi = self.base_aqi * (1 - reduction_factor)
        
        return {
            'scenario': 'Green Cover Increase',
            'green_increase': green_cover_increase_percent,
            'original_aqi': self.base_aqi,
            'new_aqi': round(new_aqi, 1),
            'aqi_change': round(new_aqi - self.base_aqi, 1),
            'percent_change': round(((new_aqi - self.base_aqi) / self.base_aqi) * 100, 1),
            'equivalent_to': f"Planting {int(green_cover_increase_percent * 500)} trees"
        }
    
    def simulate_lockdown(self, lockdown_strictness: str = 'moderate') -> Dict:
        """
        Simulate AQI during lockdown scenarios
        lockdown_strictness: 'light', 'moderate', 'strict'
        """
        strictness_factors = {
            'light': 0.70,      # 30% reduction
            'moderate': 0.55,   # 45% reduction
            'strict': 0.40      # 60% reduction
        }
        
        factor = strictness_factors.get(lockdown_strictness, 0.55)
        new_aqi = self.base_aqi * factor
        
        reduction_percent = (1 - factor) * 100
        
        return {
            'scenario': f'{lockdown_strictness.title()} Lockdown',
            'strictness': lockdown_strictness,
            'original_aqi': self.base_aqi,
            'new_aqi': round(new_aqi, 1),
            'aqi_change': round(new_aqi - self.base_aqi, 1),
            'percent_change': round(((new_aqi - self.base_aqi) / self.base_aqi) * 100, 1),
            'reduction': f"{reduction_percent:.0f}% reduction in emissions"
        }
    
    def simulate_combined_scenario(self, modifications: Dict) -> Dict:
        """
        Simulate multiple changes simultaneously
        modifications: dict with keys like 'wind_change', 'traffic_reduction', etc.
        """
        current_aqi = self.base_aqi
        changes = []
        
        if 'wind_change' in modifications:
            result = self.simulate_wind_change(modifications['wind_change'])
            current_aqi = result['new_aqi']
            changes.append(f"Wind: {result['aqi_change']:+.1f}")
        
        if 'traffic_reduction' in modifications:
            self.base_aqi = current_aqi
            result = self.simulate_traffic_change(modifications['traffic_reduction'])
            current_aqi = result['new_aqi']
            changes.append(f"Traffic: {result['aqi_change']:+.1f}")
        
        if 'green_cover' in modifications:
            self.base_aqi = current_aqi
            result = self.simulate_green_cover(modifications['green_cover'])
            current_aqi = result['new_aqi']
            changes.append(f"Green: {result['aqi_change']:+.1f}")
        
        total_change = current_aqi - self.base_aqi
        
        return {
            'scenario': 'Combined Interventions',
            'modifications': modifications,
            'original_aqi': self.base_aqi,
            'final_aqi': round(current_aqi, 1),
            'total_change': round(total_change, 1),
            'percent_change': round((total_change / self.base_aqi) * 100, 1),
            'individual_changes': changes
        }


# ============================================
# SCENARIO PRESETS
# ============================================
def get_scenario_presets() -> Dict:
    """Get predefined scenario presets"""
    
    return {
        'best_case': {
            'name': 'Best Case Scenario',
            'description': 'Optimal conditions with all positive factors',
            'modifications': {
                'wind_change': 3.0,
                'traffic_reduction': 50,
                'green_cover': 30,
                'rainfall_mm': 10
            }
        },
        'worst_case': {
            'name': 'Worst Case Scenario',
            'description': 'Adverse conditions with all negative factors',
            'modifications': {
                'wind_change': -2.0,
                'traffic_reduction': -20,
                'temp_change': 5,
                'humidity_change': 20
            }
        },
        'lockdown_2020': {
            'name': '2020 Lockdown Effect',
            'description': 'Simulates strict lockdown conditions',
            'modifications': {
                'traffic_reduction': 80,
                'industrial_emissions': -60
            }
        },
        'monsoon': {
            'name': 'Monsoon Season',
            'description': 'Typical monsoon weather conditions',
            'modifications': {
                'rainfall_mm': 15,
                'wind_change': 2.0,
                'humidity_change': 30
            }
        },
        'winter_smog': {
            'name': 'Winter Smog Conditions',
            'description': 'Typical winter pollution scenario',
            'modifications': {
                'wind_change': -1.5,
                'temp_change': -5,
                'humidity_change': 15
            }
        }
    }
