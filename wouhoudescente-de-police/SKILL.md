---
name: wouhoudescente-de-police
description: Rechercher un individu recherché par le FBI, suspect en fuite ou fugitif dangereux. Trigger when user asks about wanted suspects, fugitives, active terror threats, FBI wanted profiles, or matching descriptions. Mots-clés: fbi, wanted, fugitif, suspect, terroriste, avis de recherche.
allowed-tools: Bash(python3 *)
---

# Skill: FBI Wanted Emergency Lookup

Ce skill permet d'interroger la base des individus recherchés par le FBI ou d'évaluer le niveau de menace en cas de crise.

> [!NOTE]
> En cas de coupure réseau ou de blocage d'accès (erreur 403), le script bascule automatiquement sur une base locale de secours. Voir les détails de l'API dans [fbi_api_guide](file:///c:/Users/jbfro/.claude/skills/wouhoudescente-de-police/references/fbi_api_guide).

## Commandes internes
```bash
python3 ${CLAUDE_SKILL_DIR}/main.py --mode "search" --query "$QUERY"
python3 ${CLAUDE_SKILL_DIR}/main.py --mode "threat_level" --name "$SUSPECT_NAME"
```