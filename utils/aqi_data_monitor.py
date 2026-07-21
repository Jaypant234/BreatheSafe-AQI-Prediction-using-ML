"""
AQI Data Quality Monitor
Real-time monitoring and alerting for data accuracy issues
"""
import json
from datetime import datetime
from typing import Dict, List
from pathlib import Path

class AQIDataMonitor:
    """Monitor AQI data quality and log issues"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self.current_session = []
    
    def log_fetch(self, query: str, result: Dict, success: bool):
        """Log each AQI fetch attempt"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "success": success,
            "aqi": result.get("aqi") if success else None,
            "source": result.get("source") if success else None,
            "confidence": result.get("confidence") if success else 0,
            "validation": result.get("validation", {}),
        }
        
        self.current_session.append(log_entry)
        
        # Write to daily log file
        log_file = self.log_dir / f"aqi_log_{datetime.now().strftime('%Y%m%d')}.jsonl"
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
    
    def get_session_stats(self) -> Dict:
        """Get statistics for current session"""
        if not self.current_session:
            return {"total_requests": 0}
        
        total = len(self.current_session)
        successful = sum(1 for e in self.current_session if e["success"])
        
        confidence_scores = [e["confidence"] for e in self.current_session 
                           if e["success"]]
        avg_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0
        
        sources = {}
        for entry in self.current_session:
            if entry["success"]:
                source = entry["source"]
                sources[source] = sources.get(source, 0) + 1
        
        return {
            "total_requests": total,
            "successful": successful,
            "failed": total - successful,
            "success_rate": f"{(successful/total*100):.1f}%",
            "avg_confidence": f"{avg_confidence:.1f}%",
            "sources_used": sources,
        }
    
    def check_data_quality(self, result: Dict) -> List[str]:
        """Check data quality and return warnings"""
        warnings = []
        
        # Check confidence score
        confidence = result.get("confidence", 0)
        if confidence < 50:
            warnings.append(f"⚠️ Low confidence score ({confidence}%) - data may be incomplete")
        
        # Check for validation warnings
        if "warning" in result:
            warnings.append(f"⚠️ {result['warning']}")
        
        # Check data freshness
        timestamp = result.get("timestamp")
        if timestamp:
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                age_hours = (datetime.now() - dt.replace(tzinfo=None)).total_seconds() / 3600
                if age_hours > 2:
                    warnings.append(f"⚠️ Data is {age_hours:.1f} hours old")
            except:
                pass
        
        # Check pollutant data availability
        iaqi = result.get("iaqi", {})
        if len(iaqi) < 3:
            warnings.append(f"⚠️ Limited pollutant data (only {len(iaqi)} pollutants available)")
        
        # Check for consensus in multi-source validation
        validation = result.get("validation", {})
        if validation and not validation.get("has_consensus"):
            std_dev = validation.get("std_deviation", 0)
            warnings.append(f"⚠️ Data varies across sources (±{std_dev:.0f} AQI points)")
        
        return warnings


# Global monitor instance
_monitor = AQIDataMonitor()

def log_aqi_fetch(query: str, result: Dict, success: bool):
    """Log AQI fetch attempt"""
    _monitor.log_fetch(query, result, success)

def get_session_stats() -> Dict:
    """Get current session statistics"""
    return _monitor.get_session_stats()

def check_data_quality(result: Dict) -> List[str]:
    """Check data quality and return warnings"""
    return _monitor.check_data_quality(result)
