import requests, json

TOKEN = "4d3d65b45c3cb9ce071a9164d95ee10f8397d76c"

cities = {
    "Mumbai":    (19.0760, 72.8777),
    "Thane":     (19.2183, 72.9781),
    "Delhi":     (28.6139, 77.2090),
    "Shillong":  (25.5788, 91.8933),
    "Bengaluru": (12.9716, 77.5946),
    "Chennai":   (13.0827, 80.2707),
}

print("=== GEO-BASED (most accurate) ===")
for city, (lat, lon) in cities.items():
    r = requests.get(
        f"https://api.waqi.info/feed/geo:{lat};{lon}/?token={TOKEN}",
        timeout=8).json()
    if r["status"] == "ok":
        d = r["data"]
        aqi = d["aqi"]
        name = d["city"]["name"]
        time = d["time"]["s"]
        pm25 = d.get("iaqi", {}).get("pm25", {}).get("v", "N/A")
        print(f"  {city}: AQI={aqi} | station={name} | pm25={pm25} | time={time}")
    else:
        print(f"  {city}: ERROR - {r.get('data','unknown')}")

print()
print("=== SEARCH-BASED (for comparison) ===")
for city in ["Mumbai", "Shillong", "Delhi"]:
    r = requests.get(
        f"https://api.waqi.info/search/?token={TOKEN}&keyword={city}",
        timeout=8).json()
    if r["status"] == "ok":
        print(f"  {city} stations:")
        for item in r["data"][:4]:
            aqi = item.get("aqi", "?")
            name = item.get("station", {}).get("name", "?")
            print(f"    AQI={aqi} | {name}")
