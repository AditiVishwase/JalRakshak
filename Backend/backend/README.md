# Backend

## Setup

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

## Run

```powershell
python -m uvicorn app.main:app --app-dir backend --reload
```

The API listens on `http://localhost:8000`; interactive API documentation is
available at `http://localhost:8000/docs`. SQLite metadata and acknowledged
alerts are stored in `data/jalrakshak.sqlite3`. Scenario CSVs are initialized at
first startup. Set `JALRAKSHAK_DATA_DIR` to move mutable data outside the source
tree; it defaults to the repository `data/` folder.
Set `JALRAKSHAK_CORS_ORIGINS` to a comma-separated list of allowed frontend
origins when hosting outside the default development URLs.

For local frontend work, `npm run dev` proxies `/api` to port 8000. In
production the root `Dockerfile` builds the frontend and this API serves it. Live sensor
hardware and production authentication are not included.
