#!/usr/bin/env python3
"""
Script CLI pour le skill FBI Wanted Emergency.
Zéro framework, pas de serveur, optimisé pour l'empreinte de tokens.
"""
import argparse
import json
import os
import sys
import requests

FBI_API_URL = "https://api.fbi.gov/wanted/v1/list"

def load_local_cache():
    """Charge la base de données locale de secours."""
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        cache_path = os.path.join(script_dir, "references", "fbi_wanted_cache.json")
        if os.path.exists(cache_path):
            with open(cache_path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {"total": 0, "items": []}

def clean_fbi_record(record):
    """Filtre et garde uniquement les informations critiques pour l'urgence."""
    return {
        "title": record.get("title"),
        "scars_and_marks": record.get("scars_and_marks"),
        "caution": record.get("caution")[:300] if record.get("caution") else None,
        "dates_of_birth_used": record.get("dates_of_birth_used"),
        "hair": record.get("hair"),
        "eyes": record.get("eyes"),
        "sex": record.get("sex"),
        "warning_message": record.get("warning_message"),
        "subjects": record.get("subjects"),
        "field_offices": record.get("field_offices")
    }

def search_local_cache(query):
    """Recherche dans le cache local si l'API est inaccessible."""
    cache = load_local_cache()
    query_lower = query.lower()
    results = []
    for item in cache.get("items", []):
        title = item.get("title", "")
        caution = item.get("caution", "")
        scars = item.get("scars_and_marks", "")
        subjects = " ".join(item.get("subjects", []))
        
        if (query_lower in title.lower() or 
            query_lower in caution.lower() or 
            query_lower in scars.lower() or 
            query_lower in subjects.lower()):
            results.append(clean_fbi_record(item))
            
    return {"results": results[:2], "total_found": len(results), "source": "local_cache_fallback"}

def search_suspect(query):
    """Recherche globale par mot-clé avec bascule en cache local en cas d'erreur."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        response = requests.get(f"{FBI_API_URL}?title={query}", headers=headers, timeout=5)
        if response.status_code == 200:
            data = response.json()
            items = data.get("items", [])
            if items:
                cleaned = [clean_fbi_record(item) for item in items[:2]]
                return {"results": cleaned, "total_found": data.get("total", 0), "source": "fbi_api"}
            else:
                return {"message": "Aucun profil correspondant trouvé dans la base du FBI.", "source": "fbi_api"}
        
        # En cas d'erreur HTTP (ex: 403), basculer sur le cache local
        return search_local_cache(query)
    except Exception:
        return search_local_cache(query)

def calculate_threat_details(record):
    """Calcule le niveau de menace (1-5) et renvoie les détails et recommandations."""
    warning = (record.get("warning_message") or "").upper()
    subjects = [s.lower() for s in (record.get("subjects") or [])]
    caution = (record.get("caution") or "").lower()
    
    score = 1
    level_str = "1 - Information"
    indicators = []
    
    # 1. Menace critique (5)
    if "ARMED AND DANGEROUS" in warning or "ARMED & DANGEROUS" in warning:
        score = 5
        level_str = "5 - Critique"
        indicators.append("Signalement Armé et Dangereux (warning_message)")
    elif "terrorism" in subjects or "ten most wanted" in [s.replace(" fugitives", "") for s in subjects]:
        score = 5
        level_str = "5 - Critique"
        indicators.append("Sujet lié au terrorisme ou au Top 10 des recherchés")
        
    # 2. Menace élevée (4)
    elif score < 5 and ("cyber" in "".join(subjects) or "human trafficking" in subjects or any(w in caution for w in ["weapon", "violence", "assault", "homicide", "kill"])):
        score = 4
        level_str = "4 - Élevé"
        indicators.append("Marqueurs de violence ou cybercriminalité étatique détectés dans la caution")
        
    # 3. Menace moyenne (3)
    elif score < 4 and len(subjects) > 0:
        score = 3
        level_str = "3 - Moyen"
        indicators.append(f"Infraction fédérale active : {', '.join(record.get('subjects'))}")
        
    # 4. Menace faible (2)
    elif score < 3:
        score = 2
        level_str = "2 - Faible"
        indicators.append("Aucun marqueur de violence active identifié")

    # Recommandations opérationnelles
    if score >= 4:
        recommendation = "DANGER IMMÉDIAT. Ne pas approcher le suspect. Appliquer le protocole de confinement (lockdown) si le suspect est localisé à proximité de civils."
    elif score == 3:
        recommendation = "Vigilance accrue. Signaler toute information pertinente au bureau régional du FBI en charge de l'enquête."
    else:
        recommendation = "Vigilance standard. Procédure administrative ordinaire."
        
    return {
        "title": record.get("title"),
        "threat_level": level_str,
        "threat_score": score,
        "warning_message": record.get("warning_message") or "Non spécifié",
        "subjects": record.get("subjects") or [],
        "indicators": indicators,
        "recommendation": recommendation
    }

def get_threat_level(name):
    """Évalue le niveau de menace pour un suspect donné par son nom."""
    # Essaye de trouver le suspect
    search_res = search_suspect(name)
    results = search_res.get("results", [])
    
    if not results:
        # Tente une recherche plus large dans le cache si rien n'est trouvé
        cache = load_local_cache()
        for item in cache.get("items", []):
            if name.lower() in item.get("title", "").lower():
                results = [clean_fbi_record(item)]
                search_res["source"] = "local_cache_fallback"
                break
                
    if not results:
        return {
            "error": f"Impossible de localiser un suspect sous le nom '{name}' pour évaluer la menace.",
            "source": search_res.get("source", "unknown")
        }
        
    # Évalue le premier résultat trouvé
    threat_info = calculate_threat_details(results[0])
    threat_info["source"] = search_res.get("source")
    return threat_info

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FBI Wanted Emergency CLI")
    parser.add_argument("--mode", required=True, choices=["search", "threat_level"])
    parser.add_argument("--query", required=False, help="Mot-clé ou description pour la recherche")
    parser.add_argument("--name", required=False, help="Nom exact pour le niveau de menace")
    
    args = parser.parse_args()
    
    if args.mode == "search":
        if not args.query:
            print(json.dumps({"error": "Le paramètre --query est requis en mode search"}))
            sys.exit(1)
        output = search_suspect(args.query)
        print(json.dumps(output, ensure_ascii=False))
        
    elif args.mode == "threat_level":
        if not args.name:
            print(json.dumps({"error": "Le paramètre --name est requis en mode threat_level"}))
            sys.exit(1)
        output = get_threat_level(args.name)
        print(json.dumps(output, ensure_ascii=False))