# kcalculator

Kcalculator is a nutrition app with a FastAPI backend, PostgreSQL database, and an Expo/React Native mobile app. The deployed mobile app uses the public API at `https://kcalculator.onrender.com`.

## Tech Stack
- **Python 3.12** (Runs inside Docker container)
- **FastAPI:**  Web framework
- **PostgreSQL:**  Database
- **SQLAlchemy:** ORM, with **Alembic** migrations
- **Pydantic:** Data validation
- **Docker & Docker Compose:** Containerization
- **Expo SDK 57 / React Native:** Mobile application


## Requirements

Install the following tools:
- Git 
- Docker 
- Docker Compose v2+
- Node.js 20+ (for the mobile app and EAS CLI)

Python is not required locally when using Docker.

### Check versions: 
```
docker --version
docker compose version
git --version
```

## Clone the repository 
```
git clone <url>
cd kcalculator 
```
## Run the backend locally

From the repository root:
```
docker compose up --build
```

This starts the FastAPI service on port `8000` and PostgreSQL on port `5433`. The database volume is persisted in Docker. The migrations create the tables on startup. Load the foods in `app/data/foods.json` with:
```
docker compose exec app python seed.py
```

## Admin key
Listing users and adding or editing foods need the `X-Admin-Key` header, with the value of `ADMIN_API_KEY`
(`local-dev-key` in Docker). If the variable isn't set, those routes are closed.

## Tests
They empty the database they use, so its name has to end in `_test`:
```
pip install -r requirements-dev.txt
docker compose up -d db
docker compose exec db createdb -U calories_user calories_test
TEST_DATABASE_URL=postgresql://calories_user:strongpassword@localhost:5433/calories_test pytest tests
```

## Deploy (Vercel + Neon)
1. In the Vercel project, set **Root Directory** to `app`.
2. Set `DATABASE_URL` (Neon's pooled URL) and a long random `ADMIN_API_KEY`.
3. Create the tables and load the foods from your computer, using Neon's direct URL. Repeat the
   first command whenever there are new migrations, before deploying:
```
cd app
DATABASE_URL=<direct url> alembic upgrade head
DATABASE_URL=<direct url> python seed.py
```

## Access the API 
- Base URL: http://localhost:8000
- Swagger documentation: http://localhost:8000/docs

## Run the mobile app locally

In a second terminal:
```bash
cd kcalculator-mobile
npm install
npm start
```

The mobile app reads `EXPO_PUBLIC_API_URL` from `kcalculator-mobile/.env`. For local development, set it to the reachable API URL, for example:
```env
EXPO_PUBLIC_API_URL=http://localhost:8000
```

When testing on a physical phone, replace `localhost` with the computer's local network IP. The production APK uses `https://kcalculator.onrender.com` through the `preview` EAS profile.

## Build an Android APK

The project is configured in `kcalculator-mobile/eas.json` to produce an installable APK:
```bash
cd kcalculator-mobile
npx eas login
npx eas build --platform android --profile preview
```

EAS builds the APK in the cloud. After the build finishes, use the download link shown by EAS. This APK is for Android; iOS builds require Apple Developer credentials and are distributed through TestFlight or the App Store.

## Stop the backend

```bash
docker compose down
```


## Notes

- Do not commit `.env` files or credentials.
- The root `npm start` script is not the recommended way to run both services: Docker Compose is a long-running process, so start the backend and mobile app in separate terminals.
