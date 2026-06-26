# We Have Food At Home

_Everyone deserves a seat at the table_

A food scarcity visualization and donation platform.

## Project Overview

We Have Food At Home is a web application that combines data visualization with civic engagement. It ingests publicly available food scarcity datasets, renders an interactive heatmap over a map of the United States, and helps users discover nearby donation resources for the communities that need them most.

## Social Mission

By making food insecurity data tangible and visual, the app bridges the gap between awareness and action. Anyone should be able to see where hunger is most severe and immediately find a place to donate.

## Core Objectives

- Visualize food scarcity density across the United States using real datasets.
- Allow users to explore metrics for specific regions through an interactive sidebar.
- Surface nearby food banks, pantries, and donation resources as map pins.
- Provide direct links to resource websites to lower the barrier to donation.

## Key Features

1. Heat map visualization: color-coded density layer over a US map showing food scarcity concentration.
2. Region click interaction: clicking a heatmap zone opens a sidebar with detailed scarcity metrics.
3. Donation resource pins: nearby food banks and pantries appear as clickable map pins.
4. Resource deep links: each pin links directly to the resource website.
5. Responsive layout: sidebar and map layout works on desktop and tablet.

## Technology Stack

### Frontend

| Technology | Purpose | Why It Was Chosen |
| --- | --- | --- |
| React | UI component framework | Industry standard with a large ecosystem; component model suits the map and sidebar layout cleanly. |
| TypeScript | Type-safe JavaScript | Catches data-shape bugs early, especially when working with complex GeoJSON and API responses. |
| Vite | Build tool and dev server | Fast hot reload and modern ESM bundling; faster than Create React App for day-to-day development. |
| Tailwind CSS | Utility-first styling | Rapid UI iteration without context switching; ideal for responsive sidebar and map layouts. |
| React Query | Server-state management | Handles async data fetching, caching, and loading/error states with minimal boilerplate. |

### Mapping and Visualization

| Technology | Purpose | Why It Was Chosen |
| --- | --- | --- |
| Mapbox GL JS | Interactive base map | Best-in-class vector tiles, built-in heatmap layer support, and smooth WebGL rendering at scale. |
| react-map-gl | React wrapper for Mapbox | Declarative Mapbox integration; handles map lifecycle and event management idiomatically in React. |
| deck.gl (optional) | Advanced heatmap layer | `HeatmapLayer` can replace the Mapbox heatmap if more visual control is needed. |
| Turf.js | Geospatial utilities | Point-in-polygon checks, bounding boxes, and nearest-neighbor lookups for finding resources near a click. |
| D3.js (scales only) | Data scaling and color | `scaleSequential` and color interpolators map raw scarcity scores to heatmap intensities. |

### Backend and API

| Technology | Purpose | Why It Was Chosen |
| --- | --- | --- |
| Node.js + Express | REST API server | Lightweight, fast to prototype, and consistent with frontend JavaScript/TypeScript skill set. |
| TypeScript | Type-safe backend | Shared types between frontend and backend reduce integration bugs. |
| PostgreSQL + PostGIS | Geospatial database | PostGIS enables `ST_DWithin` radius queries for nearby resources, which is more performant than computing distances in application code. |
| Prisma ORM | Database access layer | Type-safe queries with auto-generated client; migrations keep the schema version-controlled. |
| Redis (optional) | Response caching | Cache heatmap tile data and resource lookups to keep map interactions snappy. |

### Data and ETL

| Technology | Purpose | Why It Was Chosen |
| --- | --- | --- |
| USDA Food Environment Atlas | Primary scarcity dataset | Free, county-level food access indicators published by the USDA; the most authoritative US food scarcity source. |
| Feeding America API/Data | Food bank locations | Provides verified locations of food banks across the US with contact info and website URLs. |
| US Census TIGER/Line | County GeoJSON shapes | Official county boundary shapefiles for rendering county polygons and associating metrics to geography. |
| Python + Pandas | ETL scripts | Parse and normalize CSV/Excel datasets, geocode addresses, and load into PostgreSQL. |
| node-csv / fast-csv | CSV parsing in Node | Alternative for lightweight CSV processing directly in the Node pipeline. |

### Infrastructure and Tooling

| Technology | Purpose | Why It Was Chosen |
| --- | --- | --- |
| Docker + Docker Compose | Local dev environment | Single command spins up Postgres, Redis, API, and client; reduces environment drift. |
| GitHub Actions | CI/CD pipeline | Run tests, lint, and type checks on every pull request; deploy to staging automatically. |
| Render / Railway | Cloud deployment | Simple git-push deployment for Node + Postgres without the overhead of AWS/GCP configuration. |
| Vercel | Frontend hosting | Zero-config React/Vite deployment with global CDN and preview URLs per branch. |
| ESLint + Prettier | Code quality | Enforced code style and linting across frontend and backend. |
| Vitest + Testing Library | Unit and integration tests | Vite-native test runner; Testing Library for component tests. |

## System Architecture

The system follows a three-tier architecture: a React SPA served via CDN, a REST API backed by Express, and a PostgreSQL/PostGIS database. The ETL pipeline is a separate offline process that ingests raw datasets and populates the database.

```text
Client (React SPA) -> REST API (Express/Node) -> PostgreSQL + PostGIS
                              ^
                              |
                 ETL Pipeline (Python/Node)
                 runs offline on data updates
```

## Component Breakdown

### React Frontend (SPA)

- `MapView`: renders the Mapbox GL map canvas, heatmap layer, and resource pins.
- `HeatmapLayer`: configures Mapbox heatmap paint properties from dataset weights.
- `ResourcePins`: renders GeoJSON point markers for nearby food banks and pantries.
- `MetricsSidebar`: opens on region click and displays county-level food scarcity metrics.
- `useMapData`: fetches heatmap GeoJSON from the API via React Query.
- `useRegionMetrics`: fetches sidebar data for a clicked county FIPS code.
- `useNearbyResources`: fetches resource pins given latitude, longitude, and radius.

### REST API (Express)

- `GET /api/heatmap`: returns GeoJSON `FeatureCollection` of counties with scarcity scores.
- `GET /api/county/:fips`: returns detailed metrics for a specific county.
- `GET /api/resources?lat=&lng=&radius=`: returns nearby resources within radius using PostGIS.
- Middleware: CORS, rate limiting via `express-rate-limit`, and request logging via `morgan`.

### Database Schema (PostgreSQL + PostGIS)

Three core tables drive the application:

| Table | Key Columns |
| --- | --- |
| `counties` | `fips` (PK), `name`, `state`, `geometry` (PostGIS), `food_insecurity_rate`, `low_access_pct`, `snap_pct`, `child_poverty_rate`, `median_income`, `updated_at` |
| `resources` | `id` (PK), `name`, `type`, `address`, `phone`, `hours`, `website_url`, `location` (PostGIS point), `county_fips` |
| `heatmap_cache` | `county_fips` (PK), `weight` (normalized 0-1 scarcity score), `computed_at` |

### ETL Pipeline

1. Download USDA Food Environment Atlas Excel/CSV files.
2. Parse and normalize county-level indicators with Python/Pandas.
3. Download US Census TIGER/Line county boundary shapefiles.
4. Join scarcity metrics to county GeoJSON by FIPS code.
5. Geocode food bank addresses using the Census Geocoder or Nominatim.
6. Load counties and resources into PostgreSQL via psycopg2 or Prisma seeds.
7. Compute normalized heatmap weights and populate `heatmap_cache`.

## User Flow and Interaction Design

### Primary User Journey

1. User opens the app; full-screen US map loads with heatmap overlay.
2. Heatmap renders county polygons colored by food scarcity density from green to red.
3. User hovers over a region; tooltip shows county name and insecurity rate.
4. User clicks a heatmap region; sidebar slides in with detailed county metrics.
5. Map simultaneously renders nearby resource pins within about 25 miles of the click.
6. User clicks a resource pin; popup shows name, type, address, hours, and website link.
7. User clicks the website link; resource website opens in a new tab.
8. User closes sidebar or clicks elsewhere; pins clear and map returns to heatmap-only view.

### Sidebar Metrics Panel

When a county is selected, the sidebar displays:

- County name and state.
- Food insecurity rate as a percentage of population.
- Low food access percentage, meaning percentage living more than 1 mile from a grocery store.
- SNAP participation rate.
- Child poverty rate.
- Median household income.
- Number of nearby resources found.

### Map Pin Popup

Each resource pin popup displays:

- Organization name and type badge: Food Bank, Pantry, or Meal Program.
- Address.
- Phone number, if available.
- Operating hours, if available.
- "Visit Website" button linking to the organization's site.

## Data Sources

### Food Scarcity Data

| Source | URL / Notes |
| --- | --- |
| USDA Food Environment Atlas | <https://www.ers.usda.gov/data-products/food-environment-atlas/> |
| Feeding America Map the Meal Gap | <https://map.feedingamerica.org/> |
| USDA Food Access Research Atlas | <https://www.ers.usda.gov/data-products/food-access-research-atlas/> |
| US Census ACS | <https://data.census.gov/> |

### Resource Location Data

| Source | Notes |
| --- | --- |
| Feeding America Food Bank Locator | API or partner data request; most complete verified food bank dataset. |
| USDA SNAP Retailer Locator | <https://www.fns.usda.gov/snap/retailer-locator>; authorized SNAP retailers. |
| FindHelp.org / Aunt Bertha API | Comprehensive social services API including food pantries; free tier available. |
| Google Places API | Fallback for discovering local food pantries by keyword search near a coordinate. |

### Geographic Data

| Source | Notes |
| --- | --- |
| US Census TIGER/Line Shapefiles | County polygons for all 50 states; free from <https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html>. |
| US Census Geocoder | Free geocoding API for converting addresses to latitude/longitude coordinates. |

## Development Workflow

### Suggested Phase Plan

| Phase | Goals and Deliverables |
| --- | --- |
| Phase 1: Data Foundation (Week 1-2) | Download and explore USDA datasets. Write Python ETL scripts. Stand up Postgres + PostGIS locally with Docker. Load county geometries and scarcity scores. Validate data quality. |
| Phase 2: API Layer (Week 2-3) | Scaffold Express + TypeScript API. Implement the three core endpoints. Write PostGIS queries for radius-based resource lookup. Add basic tests with Vitest. |
| Phase 3: Map and Heatmap (Week 3-4) | Set up React + Vite + react-map-gl. Render base Mapbox map. Add heatmap layer from `/api/heatmap` GeoJSON. Wire county click to FIPS extraction. |
| Phase 4: Sidebar and Pins (Week 4-5) | Build `MetricsSidebar`. Fetch and display county metrics on click. Render resource pins on the map. Build pin popup with website link. |
| Phase 5: Polish and Deploy (Week 5-6) | Add loading skeletons and error states. Complete mobile/tablet responsive pass. Deploy API to Render/Railway and frontend to Vercel. Wire CI/CD with GitHub Actions. |

### Repository Structure

```text
we-have-food-at-home/
  apps/
    client/              React + Vite frontend
    api/                 Express + TypeScript backend
  packages/
    shared-types/        Shared TypeScript interfaces
  etl/                   Python ETL scripts and data pipeline
  data/                  Raw datasets (gitignored) and processed GeoJSON
  docker-compose.yml     Postgres + Redis + API + client
  .github/workflows/     CI/CD pipelines
```

### Environment Variables

| Variable | Description |
| --- | --- |
| `MAPBOX_ACCESS_TOKEN` | Mapbox public token for map rendering on the frontend. |
| `DATABASE_URL` | PostgreSQL connection string with PostGIS for the backend. |
| `REDIS_URL` | Redis connection URL for caching, optional. |
| `FINDHELP_API_KEY` | API key for FindHelp.org resource data, if used. |
| `GOOGLE_PLACES_API_KEY` | Google Places key for resource discovery fallback, if used. |
| `PORT` | API server port, default `3001`. |
| `CORS_ORIGIN` | Allowed origin for CORS; set to the frontend URL in production. |

## Skills and Portfolio Value

### Technical Skills Demonstrated

| Skill | How This Project Demonstrates It |
| --- | --- |
| Full-stack development | End-to-end ownership: database schema, REST API, and React frontend. |
| Geospatial engineering | PostGIS, GeoJSON, Mapbox GL JS, heatmap layers, and radius queries. |
| Data engineering / ETL | Ingesting, cleaning, and transforming real government datasets with Python. |
| TypeScript | Type-safe full-stack development with shared types across client and server. |
| API design | RESTful endpoints, query parameters, and JSON response shaping. |
| Performance optimization | Pre-computed heatmap weights, PostGIS spatial indexing, and Redis caching. |
| CI/CD and DevOps | Docker Compose, GitHub Actions, and cloud deployment. |
| UX/interaction design | Map click interactions, sidebar panels, and popup overlays. |

### Social Impact Narrative

Beyond technical skill, this project tells a story for interviews and portfolio review. It applies engineering to a real, measurable problem: food insecurity. The app does not just visualize that data; it creates a path to action by surfacing donation resources. This distinguishes the project from typical CRUD apps and resonates with mission-driven engineering teams.

## Future Enhancements

- User accounts: save favorite resources and set a home region for persistent alerts.
- Trend view: toggle between years to see how food insecurity has changed over time.
- Resource submission form: let community members submit new food pantry locations.
- Volunteer/event integration: show food drive events near the user's location.
- Accessibility audit: WCAG 2.1 AA compliance for map and sidebar interactions.
- Mobile app: React Native version using the same API backend.
- Notification system: email or push alerts when a watched region's metrics worsen.

## Key References and Links

| Resource | URL |
| --- | --- |
| Mapbox GL JS Docs | <https://docs.mapbox.com/mapbox-gl-js/> |
| react-map-gl | <https://visgl.github.io/react-map-gl/> |
| PostGIS Documentation | <https://postgis.net/documentation/> |
| USDA Food Environment Atlas | <https://www.ers.usda.gov/data-products/food-environment-atlas/> |
| Feeding America | <https://www.feedingamerica.org/> |
| US Census TIGER/Line | <https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html> |
| FindHelp.org API | <https://company.findhelp.com/api/> |
| Prisma ORM | <https://www.prisma.io/docs/> |
| Turf.js | <https://turfjs.org/> |
| deck.gl HeatmapLayer | <https://deck.gl/docs/api-reference/aggregation-layers/heatmap-layer> |

## Phase Notes

- Phase 1 reference: `WHFAH - Phase 1 - Data & Environment Setup`.
