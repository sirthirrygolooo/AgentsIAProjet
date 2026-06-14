# Documentation Technique - FBI Wanted API (v1)

Ce guide interne recense le fonctionnement réel de l'API REST du FBI afin de permettre au script CLI de formater correctement les requêtes en cas d'alerte ou de recherche de suspect.

---

## 1. Endpoint Principal & Authentification
* **Base URL** : `https://api.fbi.gov/wanted/v1/list`
* **Authentification** : Aucune (API publique en accès libre).
* **Format de réponse** : `application/json`

---

## 2. Paramètres de Requête (Query Parameters)
Pour filtrer directement à la source et minimiser le transfert réseau, l'API accepte les arguments suivants en méthode `GET` :

| Paramètre | Type | Description | Exemple |
| :--- | :--- | :--- | :--- |
| `title` | String | Recherche par nom de l'individu ou alias. | `?title=John` |
| `field_offices`| String | Filtre par le bureau du FBI en charge de l'enquête. | `?field_offices=miami` |
| `page` | Integer| Index de page pour la pagination (commence à 1). | `?page=2` |
| `sort_on` | String | Champ sur lequel trier les résultats. | `?sort_on=publication` |
| `sort_order` | String | Ordre du tri (`asc` ou `desc`). | `?sort_order=desc` |

---

## 3. Structure d'un Enregistrement (JSON Payload Schema)
L'objet racine renvoie un dictionnaire contenant deux métadonnées cruciales pour la pagination :
* `total` (Integer) : Le nombre total d'individus correspondant au filtre dans toute la base.
* `items` (Array) : Liste des objets suspects.

### Champs prioritaires pour la gestion de crise :
Voici la liste des clés exploitables par le script `main.py` pour isoler les marqueurs de danger :

* **`title`** : Nom de l'individu (ou intitulé de l'avis de recherche).
* **`warning_message`** : Alerte de sécurité critique (ex: *"SHOULD BE CONSIDERED ARMED AND DANGEROUS"*).
* **`subjects`** : Liste (Array) des catégories de crimes associés (ex: `["Terrorism"]`, `["Cyber's Most Wanted"]`).
* **`caution`** : Paragraphe textuel décrivant pourquoi l'individu est recherché et son passif violent.
* **`scars_and_marks`** : Signes distinctifs (tatouages, cicatrices) pour l'identification visuelle rapide.
* **`hair`** / **`eyes`** / **`sex`** / **`race`** : Caractéristiques morphologiques de base.
* **`dates_of_birth_used`** : Liste des dates de naissance ou alias temporels utilisés.
* **`images`** : Tableau d'objets contenant les URLs des photos (`original`, `large`, `thumb`).

---

## 4. Limites de l'API & Gestion des Risques
* **Taille de page par défaut** : L'API renvoie nativement un maximum de **20 résultats par page**.
* **Rate Limiting (Limitation de débit)** : Bien que publique, l'API applique un blocage temporaire d'IP (HTTP 429) si le client dépasse un seuil de requêtes trop agressif. 
    * *Règle opérationnelle en urgence* : Ne bouclez jamais sur plus de 3 pages consécutives (`page=3` max) sans implémenter un court délai d'attente (sleep) afin de garantir la disponibilité du service pour l'opérateur de terminal.