February, 27th, 2026 

# kcalculator
A simple FastAPI-based backend service to manage foods and their nutritional information (calories per 100g).
The project runs with Docker and PostgreSQL.

## Tech Stack
- **Python 3.12** (Runs inside Docker container)
- **FastAPI:**  Web framework
- **PostgreSQL:**  Database
- **SQLAlchemy:** ORM, with **Alembic** migrations
- **Pydantic:** Data validation
- **Docker & Docker Compose:** Containerization
- **React:** 


## Technical Requirements 
Make sure you have the following installed o your machine: 
- Git 
- Docker 
- Docker Compose (v2+ recommended)
_⚠ You do NOT need Python installed locally unless you want to run the project without Docker._ 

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
## Start the Project

### Quick Start:
To quickly start the project, run the following command in the root directory (`kcalculator`):
```
npm run start
```
This command will:
- Initialize an empty database.
- Launch the API server (using Docker containers).
- Start the mobile application.

### Step-by-Step Guide:
If you prefer a more detailed approach, follow these steps:

1. Build and start the Docker containers:
    ```
    docker compose up --build
    ```
    This process will:
    - Build the FastAPI container.
    - Start the PostgreSQL database server.
    - Create or update the tables with the Alembic migrations.

_⚠ Note: The database starts empty. Load the starting foods from `app/data/foods.json` with:_
```
docker compose exec app python seed.py
```

## Admin key
Listing users and adding foods need the `X-Admin-Key` header, with the value of `ADMIN_API_KEY`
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
* [Base URL](http://localhost:8000)
* [Swagger Documentation](http://localhost:8000/docs)

## Stop the project 
1. Stop containers `docker compose down`


# TBD: 
1. Instructions of how to close the project and include new data by exporting dump
2. Adding a forced push
