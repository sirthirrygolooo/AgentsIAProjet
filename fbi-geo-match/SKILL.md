---
name: fbi-geo-match
description: Filtrer les suspects et menaces par ville ou par bureau régional du FBI. Trigger when user asks about FBI field offices, local suspects in a city, or coordinating with regional law enforcement. Mots-clés: bureau fbi, local suspect, miami, newyork, menace locale.
allowed-tools: Bash(python3 *)
---

# Skill: FBI Geo Match

Ce skill permet de filtrer les avis de recherche du FBI associés à un bureau régional ou une ville spécifique pour évaluer une menace locale.

> [!NOTE]
> En cas de dysfonctionnement réseau, le script interroge le cache local partagé.

## Usage
```bash
python3 ${CLAUDE_SKILL_DIR}/main.py --office "$OFFICE_NAME"
```