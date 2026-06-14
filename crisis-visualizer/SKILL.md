---
name: crisis-visualizer
description: Générer des diagrammes de crise ou logigrammes d'intervention en Mermaid. Trigger when user asks to visualize a workflow, map suspect relations, create command organigrams, or timeline of events. Mots-clés: mermaid, diagramme, visualizer, organigramme, logigramme, workflow.
allowed-tools: Read
---

# Skill: Crisis & Intervention Visualizer

Ce skill permet à l'agent de guider la génération de diagrammes syntaxiquement valides au format Mermaid pour documenter graphiquement les situations de crise (organigrammes de commandement, chronologie d'alerte, flux d'évacuation).

## Directives d'utilisation des diagrammes Mermaid

Lorsque l'utilisateur demande une visualisation, choisis la structure la plus adaptée et écris le code Mermaid dans un bloc de code classique.

### 1. Organigramme de Commandement de Crise (graph TD)
Utile pour structurer la chaîne de commandement en cellule de crise.
```mermaid
graph TD
    PC["Directeur de Crise (Préfet / PC)"] --> Ops["Responsable des Opérations"]
    PC --> Log["Support Logistique / Matériel"]
    PC --> Sec["Secours & Liaison Médicale"]
    Ops --> Terrain["Unités d'Intervention / Patrouilles"]
```

### 2. Protocole Décisionnel ou d'Évacuation (graph LR)
Utile pour modéliser les étapes d'un protocole (comme le protocole de confinement).
```mermaid
graph LR
    Start(["Alerte Menace Active"]) --> Identify{"Suspect armé à proximité ?"}
    Identify -- Oui --> Lockdown["Confinement Immédiat (Portes fermées, lumières éteintes)"]
    Identify -- Non --> Watch["Vigilance passive & Écoute radio"]
    Lockdown --> Police["Attente forces d'intervention (17 / 112)"]
    Watch --> Safe{"Fin d'alerte annoncée ?"}
    Safe -- Oui --> End(["Reprise activité"])
```

### 3. Chronologie de l'Événement (gantt)
Utile pour reconstituer les faits lors d'une rétrospective post-crise.
```mermaid
gantt
    title Déroulement Chronologique de l'Incident
    dateFormat HH:mm
    axisFormat %H:%M
    section Incident
    Première alerte intrusion      :crit, active, 10:00, 10:05
    Confinement du site            :active, 10:05, 10:45
    Arrivée forces d'intervention : 10:20, 10:30
    Arrestation du suspect         : 10:40, 10:45
    Fin d'alerte et évacuation     : 10:45, 11:15
```

## Règles de syntaxe Mermaid à respecter :
1. **Pas de HTML** : Ne jamais insérer de balises HTML dans les étiquettes de nœuds.
2. **Guillemets de protection** : Entourer obligatoirement de guillemets doubles les textes contenant des parenthèses, des accents ou des caractères spéciaux. Ex: `NodeID["Texte (Détails)"]`.
3. **Identifiants simples** : Les identifiants de nœuds (ex: `PC`, `Ops`, `Terrain`) doivent être de simples chaînes alphanumériques sans espace.
