# Universal Motorcycle Trip Speed Planner

React/Vite frontend with a Python Flask REST API, PyMongo, and MongoDB Atlas. Motorcycle specifications and trip calculations are served by the backend; the frontend does not contain a production motorcycle catalogue.

## Local setup

### Backend

Run from the project root in PowerShell:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Set `MONGODB_URI` in `backend\.env` to the private Atlas connection string. The backend reads this file locally; production services use environment variables. Set `MONGODB_DATABASE=motorcycle_trip_planner`, restrict Atlas Network Access to the required hosts, and restart Flask after changing the file.

Start the backend from the project root:

```powershell
python -m backend.app
```

The local server binds to `0.0.0.0` and uses port 5000 unless `PORT` is set. Verify database connectivity at `http://127.0.0.1:5000/api/health`.

### Frontend

```powershell
npm ci
Copy-Item .env.example .env
npm run dev
```

The local frontend defaults to `http://localhost:5000/api`. Change `VITE_API_BASE_URL` in the local `.env` if the Flask API runs elsewhere.

## Motorcycle catalogue and data provenance

The `motorcycles` collection contains ten records verified against official Indian manufacturer sources: Hero Splendor Plus, Honda SP125, Bajaj Pulsar N160, TVS Apache RTR 160 4V, Royal Enfield Hunter 350, Yamaha FZ-S FI Hybrid, Suzuki Gixxer SF 250, KTM 250 Duke, Triumph Speed 400, and Kawasaki W175.

Each record stores its source URL(s), verification status, verification date, and source notes. Only values found in the cited manufacturer materials are populated. Unpublished mileage, top speed, sweet-spot speed, tank capacity, or image URLs remain null; the backend does not infer them. RTO/VAHAN data was not used: its official data-sharing policy describes controlled, application-based API access, and no public authorized technical-specification feed was identified.

If a motorcycle has no numeric manufacturer mileage, trip planning requires the rider to provide `custom_mileage_kmpl`. A marketing claim such as “60+ km/L” is retained as text and is not converted into an invented numeric value.

The catalogue API validates submitted specifications and HTTPS source URLs. Model names are normalized into a unique key; engine capacity is indexed for lookup. A CC lookup that matches multiple models returns a conflict and asks for a model name.

## API

- `GET /api/health` pings MongoDB and returns service/database health.
- `GET /api/bikes` returns the catalogue; `GET /api/bikes/<model-or-cc>` searches by exact model or unique CC.
- `POST /api/plan` resolves the selected motorcycle from MongoDB, calculates three profiles, and saves the trip.
- `POST /api/validate` with `{}` returns validation history. To record actual results, submit a saved `trip_id` and measured fuel/distance/time/cost values.
- `POST /api/bikes` and `PATCH /api/bikes/<id>` require the private `ADMIN_API_KEY` in `X-Admin-Token`.

The planner applies conservative estimates and equipment/condition caps, but it does not know route-specific speed limits. Recommendations are not legal speed instructions; follow posted limits and current conditions.

## Render deployment

The root-level [`render.yaml`](./render.yaml) defines a Flask web service and a Vite static site. The repository root must remain the Render root directory: the backend uses package-relative imports, so `gunicorn app:app` with `backend` as the root directory will fail. The configured start command is:

```text
gunicorn backend.app:app --bind 0.0.0.0:$PORT
```

The backend build command is `pip install -r backend/requirements.txt`; the health check is `/api/health`. Before creating the Blueprint, enter `MONGODB_URI`, `ADMIN_API_KEY`, and `CORS_ORIGINS` as private Render environment values. Set `CORS_ORIGINS` to the exact deployed frontend origin(s), not `*`. The frontend build receives `VITE_API_BASE_URL`; update it if the generated backend service URL differs from the value in `render.yaml`.

Do not deploy until the API's public access and stored trip/validation data have appropriate authentication and authorization. CORS is not an access-control mechanism. Keep Atlas credentials and admin tokens out of GitHub.

## Vercel frontend alternative

Import the repository as a Vite project. Set the production environment variable `VITE_API_BASE_URL` to the deployed Flask API URL ending in `/api`, then rebuild. Production builds fail if this value is missing and do not fall back to localhost. Add the deployed Vercel origin to the Render `CORS_ORIGINS` value and redeploy the backend.

For local development, `.env.example` contains the localhost API URL. For production configuration guidance, copy `.env.production.example` and replace its placeholder with the real API URL; never commit `.env` files.

## GitHub preparation

This workspace may not yet be a Git repository. The ignore rules exclude environment files, Python virtual environments, `node_modules`, and build output while preserving the safe example environment files. Review staged files before committing:

```powershell
git init -b main
git add .
git status --short
git diff --cached --check
git diff --cached
git commit -m "Prepare motorcycle trip planner for deployment"
git remote add origin https://github.com/<YOUR-ACCOUNT>/<YOUR-REPOSITORY>.git
git push -u origin main
```

Replace the remote placeholder with your repository URL. Confirm no secrets or local data are staged. Do not push until you have reviewed the staged diff and explicitly approved the push.

## Checks

```powershell
python -m unittest discover -s backend\tests -v
npm run lint
$env:VITE_API_BASE_URL="https://your-backend.onrender.com/api"; npm run build
```
