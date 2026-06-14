---
name: emergency-weather
description: Consulter la météo d'urgence en zone d'intervention. Trigger when user asks about current weather, storm alerts, meteorological risks, or wind conditions in an intervention area. Mots-clés: météo, vigilance, vent, pluie, storm, weather, open-meteo, vigilance météo.
allowed-tools: Bash(python3 *)
---

# Skill: Emergency Weather Alert

Ce skill permet d'obtenir en temps réel les conditions météorologiques d'une zone d'intervention via l'API publique Open-Meteo pour évaluer les contraintes opérationnelles en situation d'urgence.

## Usage
```bash
python3 ${CLAUDE_SKILL_DIR}/main.py --city "$CITY_NAME"
python3 ${CLAUDE_SKILL_DIR}/main.py --lat "$LATITUDE" --lon "$LONGITUDE"
```
