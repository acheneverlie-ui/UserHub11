# UserHub — FastAPI

## Run locally

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload
```

Open http://127.0.0.1:8000

## Deploy on Render

1. Push the contents of this folder to the root of your GitHub repository.
2. In Render, create a new **Blueprint** and select that repository, or create a **Web Service**.
3. Use these settings:
   - Runtime: Python
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Create a PostgreSQL database in Render.
5. Copy its **Internal Database URL** into the web service environment variable named `DATABASE_URL`.
6. Deploy.

The app supports Render PostgreSQL through `DATABASE_URL`. If `DATABASE_URL` is not set, it uses a local SQLite file for local development. A local SQLite file on a standard Render web service is not durable across service replacement/redeployments, so use PostgreSQL for deployed data.
