# Système d'alarme IoT (ESP32 ↔ FastAPI)

Projet scolaire (module *Systèmes embarqués – IoT*) : un système d'alarme où un
**ESP32** communique avec un **serveur backend FastAPI** en HTTP + JSON.

> **État actuel : phase 4.2 — laboratoire réseau.**
> Seul le transport HTTP/JSON entre l'ESP32 et le serveur est testé.
> Il n'y a **aucune** authentification, persistance, action physique ni donnée réelle.
> **Ne pas exposer le serveur en dehors d'un réseau local de confiance.**

---

## Structure du dépôt

```
.
├── README.md
├── .gitignore
└── backend/                    # Serveur FastAPI (Python 3.12+ ; développé en 3.14)
    ├── app/
    │   ├── __init__.py
    │   └── main.py             # L'application FastAPI : modèles + routes
    ├── tests/
    │   └── test_main.py        # Tests unittest (sans ESP32, sans réseau)
    ├── requirements.txt        # fastapi, uvicorn
    └── requirements-dev.txt    # + httpx (requis par TestClient)
```

Le code du firmware ESP32 n'est pas encore dans ce dépôt.

## API actuelle

| Méthode | Route                 | Rôle                                                   |
|---------|-----------------------|--------------------------------------------------------|
| GET     | `/health`             | Vérifie que le serveur tourne → `{"status":"ok","service":"alarme-iot-lab"}` |
| POST    | `/api/v1/_lab/echo`   | Renvoie ce que l'ESP32 envoie, avec un accusé de réception et l'heure UTC du serveur |

Exemple de requête `echo` :

```json
{ "device_id": "esp32-lab", "sequence": 7, "message": "ping" }
```

Règles de validation (sinon **422**) :

- `device_id` : 1 à 32 caractères `[a-zA-Z0-9_-]`
- `sequence` : entier entre 0 et 2 147 483 647
- `message` : 1 à 64 caractères
- **aucun champ supplémentaire accepté** (`extra="forbid"`), pour éviter que
  l'ESP32 envoie des données non prévues (ex. un UID de badge)

Réponse :

```json
{
  "ack": true,
  "device_id": "esp32-lab",
  "sequence": 7,
  "received_message": "ping",
  "server_time_utc": "2026-12-10T12:00:00+00:00"
}
```

La route `_lab/echo` est volontairement **hors du contrat OpenAPI de la phase 2** :
c'est une route temporaire de test qui disparaîtra.

## Lancer le backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements-dev.txt

# Serveur accessible depuis l'ESP32 sur le réseau local
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Documentation interactive : <http://localhost:8000/docs>

## Lancer les tests

```bash
cd backend
python -m unittest discover -s tests
```

Les tests utilisent `fastapi.testclient.TestClient` : pas besoin d'ESP32 ni de réseau.

## Principes à respecter

- Pas de stockage, pas de commande physique et **pas de log du corps des requêtes**
  tant qu'on est en phase laboratoire.
- Toute nouvelle donnée échangée doit être déclarée explicitement dans un modèle
  Pydantic (garder `extra="forbid"`).
- Ne jamais committer de secrets (identifiants Wi-Fi de l'ESP32, tokens…) :
  utiliser `.env` / `secrets.h`, déjà ignorés par Git.
- Le dossier `.venv/` n'est pas versionné : chacun recrée le sien.

## Feuille de route (à compléter)

- [x] Phase 4.2 : transport HTTP/JSON ESP32 ↔ FastAPI (route echo)
- [ ] Ajouter le firmware ESP32 dans un dossier `firmware/`
- [ ] Authentification des appareils
- [ ] Persistance des événements d'alarme
- [ ] Remplacer la route `_lab/echo` par les routes du contrat OpenAPI
