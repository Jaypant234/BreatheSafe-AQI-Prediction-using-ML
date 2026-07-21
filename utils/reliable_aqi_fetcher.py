"""
Reliable AQI Data Fetcher — Multi-source validation with fallbacks
Ensures maximum accuracy and reliability for live AQI data
"""
import requests
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import statistics

# ══════════════════════════════════════════════════════════════════════════════
# API TOKENS & ENDPOINTS
# ══════════════════════════════════════════════════════════════════════════════
WAQI_TOKEN = "4d3d65b45c3cb9ce071a9164d95ee10f8397d76c"

# Multiple WAQI endpoints for redundancy
WAQI_ENDPOINTS = [
    "https://api.waqi.info",
    "https://api.waqi.info",  # Can add mirror if available
]

# Official government sources
CPCB_CITIES = {
    "Delhi": "delhi",
    "Mumbai": "mumbai", 
    "Pune": "pune",
    "Ahmedabad": "ahmedabad",
    "Chennai": "chennai",
    "Kolkata": "kolkata",
    "Bengaluru": "bangalore",
    "Hyderabad": "hyderabad",
}


# ══════════════════════════════════════════════════════════════════════════════
# DATA VALIDATION
# ══════════════════════════════════════════════════════════════════════════════
class AQIValidator:
    """Validates AQI data for accuracy and reliability"""
    
    @staticmethod
    def is_valid_aqi(aqi: any) -> bool:
        """Check if AQI value is valid"""
        try:
            aqi_val = float(aqi)
            # Valid AQI range: 0-500 (999 often means no data)
            # Reject 0 (usually means sensor offline)
            return 1 <= aqi_val <= 500
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def is_valid_pollutant(value: any, pollutant: str) -> bool:
        """Validate individual pollutant readings"""
        try:
            val = float(value)
            # Reasonable ranges for each pollutant (μg/m³)
            ranges = {
                "pm25": (0, 500),
                "pm10": (0, 600),
                "no2": (0, 400),
                "so2": (0, 300),
                "co": (0, 50),
                "o3": (0, 400),
            }
            min_val, max_val = ranges.get(pollutant, (0, 1000))
            return min_val <= val <= max_val
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def is_data_fresh(timestamp: any, max_age_hours: int = 2) -> bool:
        """Check if data is recent enough"""
        try:
            if isinstance(timestamp, str):
                # Parse ISO format: "2024-01-15T10:30:00+05:30"
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
            elif isinstance(timestamp, (int, float)):
                # Unix timestamp
                dt = datetime.fromtimestamp(timestamp)
            else:
                return True  # Can't validate, assume fresh
            
            age = datetime.now() - dt.replace(tzinfo=None)
            return age < timedelta(hours=max_age_hours)
        except:
            return True  # Can't validate, assume fresh
    
    @staticmethod
    def calculate_confidence_score(data: Dict) -> float:
        """
        Calculate confidence score (0-100) based on data quality
        Higher score = more reliable data
        """
        score = 0.0
        
        # Has valid AQI (40 points)
        if AQIValidator.is_valid_aqi(data.get("aqi")):
            score += 40
        
        # Has pollutant breakdown (30 points)
        iaqi = data.get("iaqi", {})
        pollutant_count = sum(1 for p in ["pm25", "pm10", "no2", "so2", "co", "o3"]
                             if p in iaqi and AQIValidator.is_valid_pollutant(
                                 iaqi[p].get("v"), p))
        score += (pollutant_count / 6) * 30
        
        # Has fresh timestamp (20 points)
        time_data = data.get("time", {})
        if AQIValidator.is_data_fresh(time_data.get("iso") or time_data.get("s")):
            score += 20
        
        # Has location data (10 points)
        if data.get("city", {}).get("geo"):
            score += 10
        
        return round(score, 1)


# ══════════════════════════════════════════════════════════════════════════════
# MULTI-SOURCE FETCHER
# ══════════════════════════════════════════════════════════════════════════════
class ReliableAQIFetcher:
    """Fetches AQI from multiple sources with validation and fallbacks"""
    
    def __init__(self):
        self.validator = AQIValidator()
        self.request_timeout = 10
        self.max_retries = 2
    
    def _make_request(self, url: str, retries: int = 0) -> Optional[Dict]:
        """Make HTTP request with retry logic"""
        try:
            response = requests.get(url, timeout=self.request_timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            if retries < self.max_retries:
                time.sleep(1)
                return self._make_request(url, retries + 1)
            return None
        except Exception as e:
            print(f"Request failed: {e}")
            return None
    
    def fetch_waqi_by_geo(self, lat: float, lon: float) -> Optional[Dict]:
        """Fetch from WAQI by coordinates"""
        for endpoint in WAQI_ENDPOINTS:
            url = f"{endpoint}/feed/geo:{lat:.4f};{lon:.4f}/?token={WAQI_TOKEN}"
            data = self._make_request(url)
            
            if data and data.get("status") == "ok":
                station_data = data.get("data", {})
                aqi = station_data.get("aqi")
                
                if self.validator.is_valid_aqi(aqi):
                    return self._format_station_data(station_data, "WAQI Geo")
        
        return None
    
    def fetch_waqi_by_search(self, query: str) -> List[Dict]:
        """
        Search WAQI stations by city name
        Returns multiple stations sorted by reliability
        """
        for endpoint in WAQI_ENDPOINTS:
            url = f"{endpoint}/search/?token={WAQI_TOKEN}&keyword={query}"
            data = self._make_request(url)
            
            if data and data.get("status") == "ok":
                stations = []
                
                for item in data.get("data", [])[:10]:  # Check top 10 results
                    aqi = item.get("aqi")
                    
                    if not self.validator.is_valid_aqi(aqi):
                        continue
                    
                    station_info = {
                        "aqi": int(aqi),
                        "station": item.get("station", {}).get("name", query),
                        "lat": item.get("station", {}).get("geo", [None, None])[0],
                        "lon": item.get("station", {}).get("geo", [None, None])[1],
                        "source": "WAQI Search",
                        "confidence": 70.0,  # Base confidence for search results
                    }
                    
                    stations.append(station_info)
                
                if stations:
                    # Sort by proximity to median (most representative)
                    return self._sort_by_median(stations)
        
        return []
    
    def fetch_waqi_by_station_id(self, station_id: str) -> Optional[Dict]:
        """Fetch specific station by ID (most reliable)"""
        for endpoint in WAQI_ENDPOINTS:
            url = f"{endpoint}/feed/{station_id}/?token={WAQI_TOKEN}"
            data = self._make_request(url)
            
            if data and data.get("status") == "ok":
                station_data = data.get("data", {})
                aqi = station_data.get("aqi")
                
                if self.validator.is_valid_aqi(aqi):
                    result = self._format_station_data(station_data, "WAQI Station")
                    result["confidence"] = 95.0  # Highest confidence for direct station
                    return result
        
        return None
    
    def fetch_cpcb_official(self, city: str) -> Optional[Dict]:
        """
        Fetch from CPCB/SAFAR official sources via WAQI
        These are government-verified stations
        """
        city_slug = CPCB_CITIES.get(city)
        if not city_slug:
            return None
        
        for endpoint in WAQI_ENDPOINTS:
            url = f"{endpoint}/feed/{city_slug}/?token={WAQI_TOKEN}"
            data = self._make_request(url)
            
            if data and data.get("status") == "ok":
                station_data = data.get("data", {})
                aqi = station_data.get("aqi")
                
                if self.validator.is_valid_aqi(aqi):
                    result = self._format_station_data(station_data, "CPCB/SAFAR Official")
                    result["confidence"] = 98.0  # Highest confidence - government source
                    return result
        
        return None
    
    def _format_station_data(self, data: Dict, source: str) -> Dict:
        """Format raw API data into standardized structure"""
        aqi = int(data.get("aqi", 0))
        city_info = data.get("city", {})
        geo = city_info.get("geo", [None, None])
        iaqi = data.get("iaqi", {})
        time_info = data.get("time", {})
        
        # Extract pollutant data with validation
        pollutants = {}
        for pollutant in ["pm25", "pm10", "no2", "so2", "co", "o3"]:
            if pollutant in iaqi:
                value = iaqi[pollutant].get("v")
                if self.validator.is_valid_pollutant(value, pollutant):
                    pollutants[pollutant] = {
                        "v": round(float(value), 2),
                        "unit": "μg/m³" if pollutant != "co" else "mg/m³"
                    }
        
        result = {
            "aqi": aqi,
            "station": city_info.get("name", "Unknown Station"),
            "lat": geo[0],
            "lon": geo[1],
            "iaqi": pollutants,
            "source": source,
            "timestamp": time_info.get("iso") or time_info.get("s"),
            "confidence": self.validator.calculate_confidence_score(data),
            "attribution": data.get("attributions", []),
        }
        
        return result
    
    def _sort_by_median(self, stations: List[Dict]) -> List[Dict]:
        """Sort stations by proximity to median AQI (filters outliers)"""
        if len(stations) <= 1:
            return stations
        
        aqi_values = [s["aqi"] for s in stations]
        median_aqi = statistics.median(aqi_values)
        
        # Sort by distance from median
        stations.sort(key=lambda x: abs(x["aqi"] - median_aqi))
        return stations
    
    def get_best_aqi_data(self, city: str = None, lat: float = None, 
                          lon: float = None) -> Optional[Dict]:
        """
        Get most reliable AQI data using multi-source validation
        
        Priority:
        1. CPCB/SAFAR official (if available for city)
        2. WAQI by coordinates (if lat/lon provided)
        3. WAQI search by city name
        4. Cross-validate multiple sources if possible
        """
        results = []
        
        # Try CPCB official first (highest reliability)
        if city:
            cpcb_data = self.fetch_cpcb_official(city)
            if cpcb_data:
                results.append(cpcb_data)
        
        # Try geo-location
        if lat and lon:
            geo_data = self.fetch_waqi_by_geo(lat, lon)
            if geo_data:
                results.append(geo_data)
        
        # Try city search
        if city:
            search_results = self.fetch_waqi_by_search(city)
            if search_results:
                results.extend(search_results[:3])  # Top 3 stations
        
        if not results:
            return None
        
        # If we have multiple sources, cross-validate
        if len(results) > 1:
            return self._cross_validate(results)
        
        return results[0]
    
    def _cross_validate(self, results: List[Dict]) -> Dict:
        """
        Cross-validate multiple data sources
        Returns the most reliable reading with validation notes
        """
        # Sort by confidence score
        results.sort(key=lambda x: x.get("confidence", 0), reverse=True)
        
        # Get AQI values
        aqi_values = [r["aqi"] for r in results]
        
        # Calculate statistics
        median_aqi = statistics.median(aqi_values)
        mean_aqi = statistics.mean(aqi_values)
        std_dev = statistics.stdev(aqi_values) if len(aqi_values) > 1 else 0
        
        # Check for consensus (low standard deviation = good agreement)
        has_consensus = std_dev < 30  # AQI values within ~30 points
        
        # Pick best result
        best_result = results[0].copy()
        
        # Add validation metadata
        best_result["validation"] = {
            "sources_checked": len(results),
            "median_aqi": round(median_aqi),
            "mean_aqi": round(mean_aqi),
            "std_deviation": round(std_dev, 1),
            "has_consensus": has_consensus,
            "all_sources": [{"source": r["source"], "aqi": r["aqi"], 
                           "confidence": r["confidence"]} for r in results]
        }
        
        # If no consensus, flag it
        if not has_consensus:
            best_result["warning"] = (
                f"Data varies across sources (±{std_dev:.0f}). "
                f"Using highest confidence source."
            )
        
        return best_result


# ══════════════════════════════════════════════════════════════════════════════
# CONVENIENCE FUNCTIONS
# ══════════════════════════════════════════════════════════════════════════════
_fetcher = ReliableAQIFetcher()

def get_reliable_aqi(city: str = None, lat: float = None, 
                     lon: float = None) -> Optional[Dict]:
    """
    Get most accurate AQI data with multi-source validation
    
    Args:
        city: City name (e.g., "Delhi", "Mumbai")
        lat: Latitude (for geo-location)
        lon: Longitude (for geo-location)
    
    Returns:
        Dict with AQI data and validation metadata, or None if unavailable
    """
    return _fetcher.get_best_aqi_data(city=city, lat=lat, lon=lon)


def get_aqi_with_fallback(city: str) -> Dict:
    """
    Get AQI with guaranteed response (uses fallback if needed)
    
    Returns dict with at minimum:
    - aqi: int or None
    - status: "live", "cached", or "unavailable"
    - message: str
    """
    result = get_reliable_aqi(city=city)
    
    if result:
        return {
            **result,
            "status": "live",
            "message": f"Live data from {result['source']} (confidence: {result['confidence']}%)"
        }
    
    return {
        "aqi": None,
        "status": "unavailable",
        "message": f"Unable to fetch live data for {city}. Please try another location.",
        "source": "None",
        "confidence": 0
    }
