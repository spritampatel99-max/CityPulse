# CityPulse config

- `api-keys.env` — **default holder for ALL API keys/secrets**. Open it and paste your keys.
- `api-keys.local.env` — your real secrets (create it by copying `api-keys.env`). **Gitignored, never commit.**

The backend auto-loads these on startup (see `backend/config/settings.py`): `backend/.env` -> `config/api-keys.env` -> `config/api-keys.local.env` (local overrides placeholders).

After editing keys, restart the backend. Verify (no secrets shown): `GET http://localhost:8000/api/v1/config/status/`.
