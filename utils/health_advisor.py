"""
Health Advisory Module - Personalized Health Recommendations
Based on AQI, age, health conditions, and activities
"""

from typing import Dict, List
from datetime import datetime

# ============================================
# HEALTH RISK CATEGORIES
# ============================================
HEALTH_CONDITIONS = {
    'asthma': {'risk_multiplier': 1.5, 'threshold_reduction': 50},
    'copd': {'risk_multiplier': 1.6, 'threshold_reduction': 50},
    'heart_disease': {'risk_multiplier': 1.4, 'threshold_reduction': 40},
    'diabetes': {'risk_multiplier': 1.2, 'threshold_reduction': 30},
    'pregnancy': {'risk_multiplier': 1.3, 'threshold_reduction': 40},
    'elderly': {'risk_multiplier': 1.3, 'threshold_reduction': 35},
    'children': {'risk_multiplier': 1.4, 'threshold_reduction': 40},
    'healthy_adult': {'risk_multiplier': 1.0, 'threshold_reduction': 0}
}

AGE_GROUPS = {
    'infant': (0, 2),
    'child': (3, 12),
    'teen': (13, 19),
    'adult': (20, 59),
    'senior': (60, 120)
}


# ============================================
# RISK ASSESSMENT
# ============================================
def calculate_health_risk(aqi: float, age: int, conditions: List[str]) -> Dict:
    """Calculate personalized health risk score"""
    
    # Determine age group
    age_group = 'adult'
    for group, (min_age, max_age) in AGE_GROUPS.items():
        if min_age <= age <= max_age:
            age_group = group
            break
    
    # Base risk from AQI
    if aqi <= 50:
        base_risk = 'low'
        risk_score = 1
    elif aqi <= 100:
        base_risk = 'moderate'
        risk_score = 2
    elif aqi <= 200:
        base_risk = 'high'
        risk_score = 3
    elif aqi <= 300:
        base_risk = 'very_high'
        risk_score = 4
    else:
        base_risk = 'severe'
        risk_score = 5
    
    # Apply age multiplier
    age_multipliers = {
        'infant': 1.5,
        'child': 1.3,
        'teen': 1.1,
        'adult': 1.0,
        'senior': 1.3
    }
    risk_score *= age_multipliers.get(age_group, 1.0)
    
    # Apply condition multipliers
    for condition in conditions:
        if condition in HEALTH_CONDITIONS:
            risk_score *= HEALTH_CONDITIONS[condition]['risk_multiplier']
    
    # Normalize to 0-10 scale
    final_risk_score = min(10, risk_score)
    
    return {
        'risk_level': base_risk,
        'risk_score': round(final_risk_score, 1),
        'age_group': age_group,
        'conditions': conditions,
        'personalized': len(conditions) > 0 or age_group in ['infant', 'child', 'senior']
    }


# ============================================
# ACTIVITY RECOMMENDATIONS
# ============================================
def get_activity_recommendations(aqi: float, risk_assessment: Dict) -> Dict:
    """Get personalized activity recommendations"""
    
    risk_score = risk_assessment['risk_score']
    
    recommendations = {
        'outdoor_activities': [],
        'exercise': {},
        'mask_advisory': {},
        'ventilation': {},
        'general_advice': []
    }
    
    # Outdoor Activities
    if aqi <= 50:
        recommendations['outdoor_activities'] = [
            "✅ All outdoor activities safe",
            "✅ Perfect for jogging, cycling, sports",
            "✅ Children can play outside freely",
            "✅ No restrictions for any age group"
        ]
    elif aqi <= 100:
        recommendations['outdoor_activities'] = [
            "⚠️ Sensitive groups should limit prolonged outdoor exertion",
            "✅ General public can enjoy outdoor activities",
            "⚠️ Monitor children and elderly during extended outdoor time"
        ]
    elif aqi <= 200:
        recommendations['outdoor_activities'] = [
            "🚫 Sensitive groups should avoid prolonged outdoor activities",
            "⚠️ General public should limit outdoor exertion",
            "🚫 Children should play indoors",
            "⚠️ Reduce time spent outdoors"
        ]
    else:
        recommendations['outdoor_activities'] = [
            "🚫 Everyone should avoid outdoor activities",
            "🚫 Stay indoors with windows closed",
            "🚫 Cancel outdoor events",
            "🚫 Emergency outdoor exposure only"
        ]
    
    # Exercise Recommendations
    if aqi <= 50:
        recommendations['exercise'] = {
            'outdoor': 'Safe for all intensity levels',
            'timing': 'Any time of day',
            'duration': 'No restrictions',
            'type': 'Running, cycling, sports, yoga'
        }
    elif aqi <= 100:
        recommendations['exercise'] = {
            'outdoor': 'Moderate intensity acceptable',
            'timing': 'Early morning or evening preferred',
            'duration': 'Limit to 45-60 minutes',
            'type': 'Walking, light jogging, yoga'
        }
    elif aqi <= 200:
        recommendations['exercise'] = {
            'outdoor': 'Light exercise only',
            'timing': 'Best hours: 6-8 AM',
            'duration': 'Maximum 30 minutes',
            'type': 'Walking, stretching only'
        }
    else:
        recommendations['exercise'] = {
            'outdoor': 'Avoid all outdoor exercise',
            'timing': 'Indoor exercise only',
            'duration': 'Indoor workouts recommended',
            'type': 'Home workouts, yoga, stretching'
        }
    
    # Mask Advisory
    if aqi <= 50:
        recommendations['mask_advisory'] = {
            'required': False,
            'type': 'Not needed',
            'message': '😊 No mask required - air quality is good'
        }
    elif aqi <= 100:
        recommendations['mask_advisory'] = {
            'required': False,
            'type': 'Optional for sensitive groups',
            'message': '😷 Sensitive individuals may wear N95 masks'
        }
    elif aqi <= 200:
        recommendations['mask_advisory'] = {
            'required': True,
            'type': 'N95 or N99 recommended',
            'message': '😷 Wear N95/N99 masks when outdoors'
        }
    else:
        recommendations['mask_advisory'] = {
            'required': True,
            'type': 'N99 or respirator required',
            'message': '😷 N99 masks mandatory for any outdoor exposure'
        }
    
    # Ventilation Guidance
    if aqi <= 50:
        recommendations['ventilation'] = {
            'windows': 'Open windows for fresh air',
            'purifier': 'Not necessary',
            'indoor_plants': 'Beneficial for air quality'
        }
    elif aqi <= 100:
        recommendations['ventilation'] = {
            'windows': 'Open during early morning hours',
            'purifier': 'Optional, beneficial for sensitive groups',
            'indoor_plants': 'Recommended'
        }
    elif aqi <= 200:
        recommendations['ventilation'] = {
            'windows': 'Keep windows closed',
            'purifier': 'Strongly recommended',
            'indoor_plants': 'Use air purifying plants'
        }
    else:
        recommendations['ventilation'] = {
            'windows': 'Keep all windows closed',
            'purifier': 'Essential - run continuously',
            'indoor_plants': 'Multiple air purifying plants recommended'
        }
    
    # General Advice
    if risk_assessment['personalized']:
        if 'asthma' in risk_assessment['conditions']:
            recommendations['general_advice'].append("🏥 Keep rescue inhaler accessible")
            recommendations['general_advice'].append("📞 Monitor symptoms closely")
        
        if 'pregnancy' in risk_assessment['conditions']:
            recommendations['general_advice'].append("🤰 Extra precautions recommended")
            recommendations['general_advice'].append("🏥 Consult doctor if experiencing discomfort")
        
        if risk_assessment['age_group'] in ['infant', 'child']:
            recommendations['general_advice'].append("👶 Keep children indoors during peak pollution")
            recommendations['general_advice'].append("🎮 Plan indoor activities")
        
        if risk_assessment['age_group'] == 'senior':
            recommendations['general_advice'].append("👴 Limit physical exertion")
            recommendations['general_advice'].append("💊 Keep medications handy")
    
    return recommendations


# ============================================
# PET SAFETY
# ============================================
def get_pet_safety_advice(aqi: float) -> Dict:
    """Get pet walk safety recommendations"""
    
    if aqi <= 50:
        return {
            'safe': True,
            'duration': 'Normal walk duration',
            'advice': '🐕 Safe for regular walks and outdoor play',
            'precautions': []
        }
    elif aqi <= 100:
        return {
            'safe': True,
            'duration': 'Normal duration, monitor pet',
            'advice': '🐕 Generally safe, watch for signs of discomfort',
            'precautions': ['Monitor breathing', 'Provide water']
        }
    elif aqi <= 200:
        return {
            'safe': False,
            'duration': 'Short walks only (10-15 min)',
            'advice': '⚠️ Limit outdoor time, short bathroom breaks only',
            'precautions': ['Short walks', 'Avoid exercise', 'Watch for coughing']
        }
    else:
        return {
            'safe': False,
            'duration': 'Minimal outdoor exposure',
            'advice': '🚫 Keep pets indoors, bathroom breaks only',
            'precautions': ['Indoor only', 'Use pee pads if possible', 'Monitor health']
        }


# ============================================
# EXPOSURE TRACKING
# ============================================
def calculate_exposure_index(aqi_values: List[float], durations: List[int]) -> Dict:
    """
    Calculate cumulative exposure index
    aqi_values: list of AQI values
    durations: list of exposure durations in minutes
    """
    
    if len(aqi_values) != len(durations):
        return {'error': 'Mismatched data lengths'}
    
    # Calculate weighted exposure
    total_exposure = sum(aqi * (duration / 60) for aqi, duration in zip(aqi_values, durations))
    total_hours = sum(durations) / 60
    
    avg_exposure = total_exposure / total_hours if total_hours > 0 else 0
    
    # Risk assessment
    if avg_exposure <= 50:
        risk = 'Low'
        color = '#00b09b'
    elif avg_exposure <= 100:
        risk = 'Moderate'
        color = '#f9d423'
    elif avg_exposure <= 200:
        risk = 'High'
        color = '#f12711'
    else:
        risk = 'Very High'
        color = '#b24592'
    
    return {
        'total_exposure_index': round(total_exposure, 1),
        'average_exposure': round(avg_exposure, 1),
        'total_hours': round(total_hours, 1),
        'risk_level': risk,
        'color': color,
        'recommendation': f"Your {total_hours:.1f}h exposure resulted in {risk.lower()} health risk"
    }
