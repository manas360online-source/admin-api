# Admin API Platform (Minimal)

This is a minimal example project that implements the Admin API requirements you provided.
It uses FastAPI and SQLite for simplicity and includes a tiny static frontend.

## Features implemented
- GET /api/v1/admin/users
- GET /api/v1/admin/users/:id
- PATCH /api/v1/admin/therapists/:id/verify
- GET /api/v1/admin/metrics
- GET /api/v1/admin/subscriptions
- Simple RBAC simulation via header `X-Role: admin`
- Seeded SQLite database (backend/app.db)

## How to run (Linux / Mac / WSL / Git Bash on Windows)
1. Ensure Python 3.11+ is installed.
2. Open terminal in `backend/` folder.
3. Create a virtual env and activate:
   python -m venv .venv
   source .venv/bin/activate   # or .venv\\Scripts\\activate on Windows (PowerShell)
4. Install dependencies:
   pip install -r requirements.txt
5. Start the server:
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
6. Open http://localhost:8000 in your browser.

## Notes
- This project is intentionally minimal so you can extend it:
  - Replace SQLite with Postgres for production.
  - Add JWT authentication and proper RBAC.
  - Add tests and CI.
