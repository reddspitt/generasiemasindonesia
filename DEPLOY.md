# Deployment Guide — GEI

GEI is a full-stack app: **Next.js frontend** (Vercel) + **FastAPI backend** (Render).
Both auto-deploy on every push to `main` via GitHub Actions.

---

## Architecture

```
Browser → Vercel (Next.js, port 443)
              │  proxy /api/* → GEI_API_URL
              ▼
         Render (FastAPI, port 8000)
              │
              ▼
         SQLite database (free tier)
```

The frontend proxies all `/api/*` requests to the backend via the `GEI_API_URL`
environment variable (configured in `next.config.mjs` rewrites).

---

## 1. Frontend → Vercel

### Step 1: Import the repo

1. Go to **vercel.com** → **Add New** → **Import Git Repository**
2. Select **github.com/reddspitt/generasiemasindonesia**
3. Vercel auto-detects Next.js. Configure:
   - **Framework Preset:** Next.js
   - **Root Directory:** `web`
   - **Build Command:** `npm run build`
   - **Output Directory:** (default — leave as is)
4. Click **Deploy**

### Step 2: Get your Vercel credentials

1. Go to **vercel.com/account/tokens** → **Create Token**
2. Copy the token (starts with `vercel_...`)
3. Go to **vercel.com/account/teams** → find your team → copy the **Team ID**
4. In your Vercel project: **Settings → General → Project ID** (copy it)

### Step 3: Add secrets to GitHub

Go to your repo: **Settings → Secrets and variables → Actions → New repository secret**

Add these three:

| Secret | Value |
|---|---|
| `VERCEL_TOKEN` | Your Vercel token |
| `VERCEL_ORG_ID` | Your Vercel team ID |
| `VERCEL_PROJECT_ID` | Your Vercel project ID |

### Step 4: Configure GEI_API_URL

In your Vercel project: **Settings → Environment Variables**, add:

| Key | Value |
|---|---|
| `GEI_API_URL` | Your backend URL (e.g., `https://gei-api.onrender.com`) |

> The backend URL must be set **before** or **at the same time** as the frontend
> deploy — the rewrites are resolved at build time.

---

## 2. Backend → Render

### Step 1: Connect the repo

1. Go to **render.com** → **New** → **Web Service**
2. Click **Connect Git** → select **github.com/reddspitt/generasiemasindonesia**
3. Render will detect the `render.yaml` and auto-fill the config:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Choose the **Free** plan
5. Click **Create Web Service**

Render auto-deploys. Wait for the build to complete (usually 1-2 minutes).

### Step 2: Get your Render credentials

1. Go to **render.com/account/keys** → **Create Key**
2. Copy the API key
3. In your Render web service: **Overview → Service ID** (copy it, e.g., `svc_xxxxxxxx`)

### Step 3: Add secrets to GitHub

Add two more secrets to your repo (**Settings → Secrets → Actions**):

| Secret | Value |
|---|---|
| `RENDER_TOKEN` | Your Render API key |
| `RENDER_SERVICE_ID` | Your Render service ID |

---

## 3. Verify deployment

Once both deploy:

1. **Backend health:** Visit `https://gei-api.onrender.com/health` → should return `{"status":"ok"}`
2. **Frontend:** Visit your Vercel URL → login with `demo@gei.local` / `demo12345`
3. The app should load and API calls should work through the Vercel proxy

---

## 4. Auto-deployment on push

The `.github/workflows/deploy.yml` workflow triggers on every push to `main`:

- **deploy-frontend** → deploys to Vercel (production)
- **deploy-backend** → triggers Render to deploy the updated code

No manual steps needed — push to `main` and both services redeploy automatically.

---

## 5. Optional: PostgreSQL (instead of SQLite)

For production, you can switch from SQLite to PostgreSQL:

1. On Render, create a **PostgreSQL** database (free tier)
2. Copy the connection string
3. Update the `GEI_DATABASE_URL` in your Render web service environment variables:
   ```
   GEI_DATABASE_URL=postgresql+psycopg://user:pass@host:5432/dbname
   ```
4. Redeploy — SQLAlchemy models are portable, so no code changes needed.

---

## Troubleshooting

| Issue | Fix |
|---|---|
| Frontend API calls fail (404/500) | `GEI_API_URL` not set or backend not deployed yet |
| Vercel deploy fails at build | Ensure Root Directory is `web` |
| Render build fails | Check that `backend/requirements.txt` is correct |
| Backend crashes on startup | Check Render logs; may need to create the `data/` directory |
| Push doesn't trigger deploy | Verify secrets are set in GitHub repo settings |
