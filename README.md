# UK Geodata Property Explorer

Fullstack application for exploring England & Wales property data. Built for home buyers to research areas, view property transactions, compare locations, and explore census/demographic data.

## Architecture

```
backend/   - FastAPI REST API (Python 3.12+)
frontend/  - Next.js 15 web app (React 19, TypeScript)
```

**Database**: Supabase (PostgreSQL + PostGIS) hosted, accessed via PostgREST over HTTPS.

## Tech Stack

### Backend
- **FastAPI** with layered architecture: routers → services → repositories
- **PostgREST** (Supabase) for all database access (no direct Postgres connection)
- **httpx** async client for REST API calls
- 22 API endpoints across 8 routers (Health, Postcodes, Properties, Transactions, EPC, Boundaries, Census, Search)
- 13 server-side RPC functions for complex queries (fuzzy search, spatial lookups, aggregations)

### Frontend
- **Next.js 15** App Router with React 19
- **TanStack React Query** for data fetching and caching
- **Mapbox GL JS** (via react-map-gl) for interactive maps
- **Recharts** for data visualisation (price trends, EPC distributions)
- **Tailwind CSS** for styling

### Database (Supabase)
- 7 tables: postcodes, properties, transactions, epc_certificates, boundaries, census_metrics, data_sync_log
- PostGIS extensions for geography/geometry columns and spatial queries
- Row Level Security (RLS) enabled on all tables

## Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- Supabase project with PostGIS enabled

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[ingestion]"

# Create .env from the example below
cp .env.example .env  # then fill in your Supabase credentials

# Run the API server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

API docs available at `http://localhost:8001/docs`

**Environment variables** (backend/.env):
```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key
SUPABASE_DB_HOST=db.your-project.supabase.co
SUPABASE_DB_PORT=5432
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres
SUPABASE_DB_PASSWORD=your-password
```

### Frontend

```bash
cd frontend
npm install

# Create .env.local
echo "NEXT_PUBLIC_API_URL=http://localhost:8001" > .env.local
echo "NEXT_PUBLIC_MAPBOX_TOKEN=your-mapbox-token" >> .env.local

npm run dev
```

App available at `http://localhost:3000`

### Data Ingestion

Ingestion scripts load data from CSV/GeoJSON files into Supabase via PostgREST:

```bash
cd backend

# Postcodes (~1.58M active E&W postcodes, ~20 min)
python -m app.ingestion.postcode_csv /path/to/Postcode_Codes.csv

# Boundaries - regions and local authority districts
python -m app.ingestion.boundary_loader /path/to/Regions.geojson --type region
python -m app.ingestion.boundary_loader /path/to/lad.geojson --type lad

# Census metrics (37 indicators across 6 categories)
python -m app.ingestion.census_csv /path/to/census/
```

**Data sources:**
- [ONSPD](https://geoportal.statistics.gov.uk/datasets/ons-postcode-directory) - Postcode directory
- [ONS Open Geography Portal](https://geoportal.statistics.gov.uk/) - Boundary GeoJSON files
- [Subnational Indicators Explorer](https://www.ons.gov.uk/peoplepopulationandcommunity/wellbeing/articles/subnationalindicatorsexplorer/2022-01-06) - Census/demographic metrics

## Current Data Status

| Dataset | Records | Status |
|---------|---------|--------|
| Postcodes | 1,578,006 | Loaded |
| Boundaries (regions) | 9 | Loaded |
| Boundaries (LADs) | 308 | Loaded |
| Census metrics | 95,940 (37 metrics, 6 categories) | Loaded |
| Properties | 0 | Pending - Land Registry ingestion |
| Transactions | 0 | Pending - Land Registry ingestion |
| EPC Certificates | 0 | Pending - EPC ingestion |

## What's Done

- [x] Database schema: all 7 tables, indexes, views, RLS policies, 13 RPC functions
- [x] FastAPI backend: complete layered architecture, 22 endpoints, Swagger docs
- [x] Next.js frontend: 5 routes, interactive map, search, charts, area profiles, property comparison
- [x] Data ingestion pipeline: PostgREST-based scripts with retry logic
- [x] Postcodes, boundaries, and census data fully ingested
- [x] All API endpoints tested and returning real data

## What's Left To Do

- [ ] **Land Registry ingestion** - Rewrite `land_registry_csv.py` to use PostgREST (29.4M transaction records from pp-complete.csv)
- [ ] **EPC ingestion** - Rewrite `epc_csv.py` to use PostgREST (millions of certificates across 348 folders)
- [ ] **UPRN matcher** - Rewrite `uprn_matcher.py` to link properties to UPRNs and coordinates
- [ ] **Live data API clients** - EPC API integration, Land Registry price paid API
- [ ] **Frontend polish** - Loading states, error handling edge cases, mobile responsiveness
- [ ] **Security hardening** - Fix mutable search_path warnings on RPC functions, review SECURITY DEFINER views
- [ ] **Performance** - Query optimisation once property/transaction data is loaded
- [ ] **Deployment** - CI/CD pipeline, environment config, production build

## Project Structure

```
backend/
  app/
    config.py           # Pydantic settings from .env
    main.py             # FastAPI app + CORS + router mounting
    database.py         # Singleton SupabaseRestClient
    supabase_rest.py    # Async httpx wrapper for PostgREST
    routers/            # 8 API route modules
    services/           # Business logic layer
    repositories/       # Data access layer (PostgREST queries)
    models/             # Pydantic data models
    schemas/            # API request/response schemas
    ingestion/          # Data loading scripts + sync REST client
    external/           # External API clients (EPC, Land Registry)
    utils/              # Address parsing, geo helpers, pagination

frontend/
  src/
    app/                # Next.js App Router pages
    components/         # React components (charts, map, search, UI)
    hooks/              # Custom React hooks for data fetching
    lib/                # API client, types, formatters, constants
    providers/          # React Query provider
```
