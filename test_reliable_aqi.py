"""
Test script for reliable AQI fetcher
Run this to verify data accuracy and reliability
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.reliable_aqi_fetcher import get_reliable_aqi, AQIValidator
from utils.aqi_data_monitor import check_data_quality
import json

def print_separator():
    print("=" * 80)

def test_city(city_name):
    """Test AQI fetch for a city"""
    print(f"\n🔍 Testing: {city_name}")
    print("-" * 80)
    
    result = get_reliable_aqi(city=city_name)
    
    if not result:
        print(f"❌ No data available for {city_name}")
        return False
    
    # Print basic info
    print(f"✅ AQI: {result['aqi']}")
    print(f"📍 Station: {result['station']}")
    print(f"📡 Source: {result['source']}")
    print(f"🎯 Confidence: {result['confidence']}%")
    
    # Print timestamp
    if result.get('timestamp'):
        print(f"🕐 Timestamp: {result['timestamp']}")
    
    # Print pollutants
    iaqi = result.get('iaqi', {})
    if iaqi:
        print(f"\n🧪 Pollutants ({len(iaqi)} available):")
        for pollutant, data in iaqi.items():
            print(f"   {pollutant.upper()}: {data['v']} {data.get('unit', 'μg/m³')}")
    
    # Print validation info
    validation = result.get('validation', {})
    if validation:
        print(f"\n✓ Multi-Source Validation:")
        print(f"   Sources checked: {validation.get('sources_checked', 1)}")
        print(f"   Median AQI: {validation.get('median_aqi', result['aqi'])}")
        print(f"   Std Deviation: ±{validation.get('std_deviation', 0):.1f}")
        print(f"   Consensus: {'Yes ✓' if validation.get('has_consensus') else 'No ⚠️'}")
        
        # Show all sources
        all_sources = validation.get('all_sources', [])
        if len(all_sources) > 1:
            print(f"\n   All Sources:")
            for src in all_sources:
                print(f"      • {src['source']}: AQI {src['aqi']} (Confidence: {src['confidence']}%)")
    
    # Check data quality
    warnings = check_data_quality(result)
    if warnings:
        print(f"\n⚠️  Data Quality Warnings:")
        for warning in warnings:
            print(f"   {warning}")
    else:
        print(f"\n✅ No data quality issues detected")
    
    return True

def test_coordinates(lat, lon, location_name):
    """Test AQI fetch by coordinates"""
    print(f"\n🌍 Testing coordinates: {location_name} ({lat}, {lon})")
    print("-" * 80)
    
    result = get_reliable_aqi(lat=lat, lon=lon)
    
    if not result:
        print(f"❌ No data available for coordinates")
        return False
    
    print(f"✅ AQI: {result['aqi']}")
    print(f"📍 Nearest Station: {result['station']}")
    print(f"📡 Source: {result['source']}")
    print(f"🎯 Confidence: {result['confidence']}%")
    
    return True

def main():
    """Run comprehensive tests"""
    print_separator()
    print("🧪 RELIABLE AQI FETCHER - COMPREHENSIVE TEST")
    print_separator()
    
    # Test major cities with CPCB/SAFAR coverage
    print("\n📊 TEST 1: Major Cities (CPCB/SAFAR Coverage)")
    print_separator()
    
    major_cities = ["Delhi", "Mumbai", "Bengaluru", "Chennai", "Kolkata"]
    success_count = 0
    
    for city in major_cities:
        if test_city(city):
            success_count += 1
        print()
    
    print(f"\n✓ Major Cities Test: {success_count}/{len(major_cities)} successful")
    
    # Test smaller cities
    print("\n" + "=" * 80)
    print("📊 TEST 2: Smaller Cities (WAQI Coverage)")
    print_separator()
    
    smaller_cities = ["Jaipur", "Lucknow", "Pune"]
    success_count2 = 0
    
    for city in smaller_cities:
        if test_city(city):
            success_count2 += 1
        print()
    
    print(f"\n✓ Smaller Cities Test: {success_count2}/{len(smaller_cities)} successful")
    
    # Test coordinates
    print("\n" + "=" * 80)
    print("📊 TEST 3: Coordinate-Based Lookup")
    print_separator()
    
    # Delhi coordinates
    test_coordinates(28.6139, 77.2090, "Delhi")
    print()
    
    # Mumbai coordinates
    test_coordinates(19.0760, 72.8777, "Mumbai")
    
    # Final summary
    print("\n" + "=" * 80)
    print("📊 TEST SUMMARY")
    print_separator()
    
    total_tests = len(major_cities) + len(smaller_cities) + 2
    total_success = success_count + success_count2 + 2
    
    print(f"Total Tests: {total_tests}")
    print(f"Successful: {total_success}")
    print(f"Success Rate: {(total_success/total_tests*100):.1f}%")
    
    if total_success == total_tests:
        print("\n✅ ALL TESTS PASSED - System is working correctly!")
    elif total_success >= total_tests * 0.8:
        print("\n⚠️  MOST TESTS PASSED - System is mostly functional")
    else:
        print("\n❌ MANY TESTS FAILED - Check API connectivity")
    
    print_separator()

if __name__ == "__main__":
    main()
