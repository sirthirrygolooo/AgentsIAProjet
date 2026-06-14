#!/usr/bin/env python3
"""
Script CLI pour le skill FBI Geo Match.
Filtre les suspects du FBI par bureau régional ou ville, avec fallback local en cas de panne.
"""
import argparse
import json
import os
import sys
import requests

FBI_API_URL = "https://api.fbi.gov/wanted/v1/list"

def load_local_cache():
    """Charge la base de données locale de secours partagée."""
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        cache_path = os.path.abspath(os.path.join(script_dir, "..", "wouhoudescente-de-police", "references", "fbi_wanted_cache.json"))
        if os.path.exists(cache_path):
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {"total": 0, "items": []}

def get_local_threats_cache(office):
    """Filtre les suspects locaux du cache de secours."""
    cache = load_local_cache()
    office_lower = office.lower()
    condensed = []
    
    for item in cache.get("items", []):
        offices = [o.lower() for o in (item.get("field_offices") or [])]
        if office_lower in offices:
            condensed.append({
                "nom": item.get("title"),
                "categories": item.get("subjects", []),
                "danger": item.get("warning_message", "Non spécifié")
            })
            
    return {
        "bureau": office,
        "suspects_prio": condensed[:3],
        "total_bureau": len(condensed),
        "source": "local_cache_fallback"
    }

def get_local_threats(office):
    """Recherche des suspects affectés à un bureau régional via l'API, avec fallback."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(f"{FBI_API_URL}?field_offices={office.lower()}", headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            items = data.get("items", [])
            
            if not items:
                return {"message": f"Aucun suspect critique actuellement géré par le bureau de {office}.", "source": "fbi_api"}
                
            condensed = []
            for item in items[:3]:
                condensed.append({
                    "nom": item.get("title"),
                    "categories": item.get("subjects", []),
                    "danger": item.get("warning_message", "Non spécifié")
                })
                
            return {
                "bureau": office,
                "suspects_prio": condensed,
                "total_bureau": data.get("total", 0),
                "source": "fbi_api"
            }
            
        # Si code HTTP d'erreur (403, 500, etc.), utiliser le cache local
        return get_local_threats_cache(office)
    except Exception:
        return get_local_threats_cache(office)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FBI Geo Match CLI")
    parser.add_argument("--office", required=True, help="Nom du bureau du FBI (ex: miami, newyork)")
    args = parser.parse_args()
    
    result = get_local_threats(args.office)
    print(json.dumps(result, ensure_ascii=False))