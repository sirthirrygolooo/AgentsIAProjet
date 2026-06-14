#!/usr/bin/env python3
"""
Script CLI pour le skill Emergency Weather Alert.
Interroge l'API Open-Meteo pour obtenir les conditions en zone d'intervention.
"""
import argparse
import json
import sys
import urllib.parse
import requests

def geocode_city(city_name):
    """Géolocalise une ville en coordonnées (lat, lon) avec cache local rapide et API en secours."""
    local_cities = {
        "paris": (48.8566, 2.3522),
        "marseille": (43.2965, 5.3698),
        "lyon": (45.7640, 4.8357),
        "miami": (25.7617, -80.1918),
        "new york": (40.7128, -74.0060),
        "newyork": (40.7128, -74.0060),
        "washington": (38.9072, -77.0369),
        "seattle": (47.6062, -122.3321),
        "boston": (42.3601, -71.0589),
        "los angeles": (34.0522, -118.2437),
        "losangeles": (34.0522, -118.2437),
    }
    
    name_clean = city_name.strip().lower()
    if name_clean in local_cities:
        return local_cities[name_clean], "local_cache"
        
    try:
        url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(city_name)}&format=json&limit=1"
        headers = {"User-Agent": "ClaudeCodeCrisisWeatherPlugin/1.0"}
        r = requests.get(url, headers=headers, timeout=5)
        if r.status_code == 200:
            data = r.json()
            if data:
                return (float(data[0]["lat"]), float(data[0]["lon"])), "nominatim_api"
    except Exception:
        pass
        
    # Standard fallback
    return (48.8566, 2.3522), "default_fallback_paris"

def get_wmo_description(code):
    """Traduit les codes météorologiques WMO en français."""
    wmo_codes = {
        0: "Ciel dégagé",
        1: "Principalement dégagé",
        2: "Partiellement nuageux",
        3: "Couvert",
        45: "Brouillard",
        48: "Brouillard givrant",
        51: "Bruine légère",
        53: "Bruine modérée",
        55: "Bruine dense",
        61: "Pluie faible",
        63: "Pluie modérée",
        65: "Pluie forte",
        71: "Chute de neige légère",
        73: "Chute de neige modérée",
        75: "Chute de neige forte",
        80: "Averses de pluie faibles",
        81: "Averses de pluie modérées",
        82: "Averses de pluie violentes",
        95: "Orage faible ou modéré",
        96: "Orage avec grêle faible",
        99: "Orage avec grêle forte"
    }
    return wmo_codes.get(code, "Non spécifié")

def get_weather_data(lat, lon):
    """Requête les données météorologiques depuis Open-Meteo."""
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        response = requests.get(url, timeout=5)
        if response.status_code != 200:
            return {"error": f"Erreur API Open-Meteo (Code {response.status_code})"}
            
        data = response.json()
        current = data.get("current_weather", {})
        
        temp = current.get("temperature")
        wind = current.get("windspeed")
        wcode = current.get("weathercode", 0)
        
        description = get_wmo_description(wcode)
        
        # Évaluation des risques pour l'intervention d'urgence
        risk_evaluation = "Conditions opérationnelles normales."
        if wind and wind > 50:
            risk_evaluation = "DANGER VENT VIOLENT : Risques opérationnels élevés (vols de drones impossibles, chutes d'arbres)."
        elif wcode in [95, 96, 99]:
            risk_evaluation = "ALERTE ORAGE : Risque élevé de foudre, abris extérieurs recommandés."
        elif wcode in [65, 82]:
            risk_evaluation = "ALERTE PLUIE INTENSE : Visibilité réduite, risques d'aquaplaning et d'inondation locale."
        elif temp and temp < 0:
            risk_evaluation = "VIGILANCE GEL : Risque de verglas sur les voies d'accès."
            
        return {
            "latitude": lat,
            "longitude": lon,
            "temperature_celsius": temp,
            "windspeed_kmh": wind,
            "weather_description": description,
            "operational_evaluation": risk_evaluation
        }
    except Exception as e:
        return {"error": f"Impossible de contacter l'API Open-Meteo : {str(e)}"}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Emergency Weather Alert CLI")
    parser.add_argument("--city", required=False, help="Nom de la ville")
    parser.add_argument("--lat", required=False, type=float, help="Latitude")
    parser.add_argument("--lon", required=False, type=float, help="Longitude")
    
    args = parser.parse_args()
    
    if args.city:
        coords, source = geocode_city(args.city)
        weather = get_weather_data(coords[0], coords[1])
        weather["target_city"] = args.city
        weather["geocoding_source"] = source
        print(json.dumps(weather, ensure_ascii=False))
        
    elif args.lat is not None and args.lon is not None:
        weather = get_weather_data(args.lat, args.lon)
        print(json.dumps(weather, ensure_ascii=False))
        
    else:
        print(json.dumps({"error": "Veuillez spécifier soit --city, soit --lat et --lon"}))
        sys.exit(1)
