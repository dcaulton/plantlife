# Plantlife

**A purpose-built, long-term restoration tracking and knowledge system for active prairie and savanna renaturalization at the scale of one serious person’s yard.**

Plantlife is **not** a generic plant inventory app with some LLM features bolted on. It is a deeply considered source-of-truth system designed around the real work of converting and stewarding a 10-zone front yard into functioning prairie/savanna in the Chicago region.

Botany leads. Weather, fauna (sound), hives, and drone imagery are supporting characters. The system must feel like a deep botanical journal and decision-support tool first — one that rewards being outside, makes years of observations queryable, and protects the integrity of your data for decades.

## Core Philosophy

- **Botany leads** — Species, phenology, health, work history, and ecological relationships are the primary domain. Everything else supports this.
- **Input must feel like field work** — Visual yard map, drag-and-drop placement, photo points, quick logging of real events (weed pulls, sightings, storm damage, recovery). Forms are the minimum, not the experience.
- **Source of truth** — Years of Obsidian notes, field observations, indicator metrics, work history, and photos live here in structured, queryable, exportable form. No more scattered notes.
- **Multitenant from day one** — Every record belongs cleanly to a `Site`. This protects the data model, enables clean per-site export/backup/deletion, and future-proofs for SaaS or collaboration.
- **Deliberate over fast** — We are carefully shaping something that can grow with your restoration work for many years and potentially become specialized income. No vibe-coding a mediocre tool.
- **Loosely coupled with Weathervane** — Plantlife owns the plant domain deeply. It reuses weather history, can correlate with fauna observations, and feeds rich botanical subsections into Weathervane reports. It does not duplicate or tightly entangle.
- **Input-first right now** — High-quality data capture, spatial context, work logging, and smart import before fancy output, education modes, or advanced RAG.

The goal: a system that makes your prairie restoration work **more observable, more learnable, and more defensible** over time — and that stands out as a serious, portfolio-quality project.

## Current Status (Alpha Focus)

We are deliberately **input-first**. Alpha goal: a working system into which you can put real data from your yard and Obsidian notes, see it stored meaningfully, retrieve basic value, and export cleanly — without over-building output or deep intelligence yet.

### Priority Focus Areas for Alpha
1. Site, Zone, and Location model (multitenant foundation + visual map + 10 zones)
2. Observation and Event core (species tracking, year planted, categorical health, JSONB metrics/notes, work log events)
3. Photo points (structured + exemplar image management)
4. iNaturalist read-only pull + native/endemic status checks (Chicago prairie context)
5. Smart Obsidian import pipeline (LLM-assisted parsing → staging/review → commit)
6. Graph relationships (starter taxonomy, observation→taxon, observation→zone, provenance, site status)
7. Basic RAG ingestion (your PDFs/books into pgvector with good metadata)
8. Export/backup (site-aware structured Postgres + Neo4j graph dump)
9. Minimal usable retrieval (queries for “what’s in Zone 4?”, recent events, plants with indicator notes, etc.)
10. Local-first operation (runs on your existing 5080 homelab; Colab for heavy LLM tasks)

We stay out of advanced phenology modeling, full Weathervane report generation, and deep RAG until the input foundations and real data are flowing reliably.

## Tech Stack (Aligned with Your Homelab & Preferences)

| Area              | Choice                          | Notes |
|-------------------|---------------------------------|-------|
| Backend           | FastAPI + Pydantic v2           | Async-friendly, excellent DX, auto OpenAPI |
| Database          | Postgres + PostGIS + pgvector   | Structured observations, JSONB flexibility, spatial + vector in one DB |
| Graph             | Neo4j + neo4j driver            | Taxonomy hierarchy, ecological relationships, provenance, site status |
| Migrations        | Alembic                         | Explicit control, works great with SQLAlchemy 2.0 |
| LLM / Parsing     | LangChain (light) or direct     | Primarily for Obsidian import staging + later grounded RAG |
| Background        | Celery + Redis (future)         | Import jobs, embedding generation |
| Frontend (early)  | Streamlit or HTMX + FastAPI     | Fast iteration for internal review UIs and dashboards |
| Deployment        | Your MicroK8s (existing)        | Separate deployment; docker-compose for local dev |
| Testing           | pytest + testcontainers         | Critical for data integrity and migration safety |
| Quality           | ruff + mypy + pre-commit        | Clean, consistent, type-safe from the start |

Everything is designed to run locally on your homelab hardware first.

## Project Structure (High-Level)

```
plantlife/
├── src/plantlife/          # Source root (src layout)
│   ├── __init__.py
│   ├── main.py             # FastAPI application entrypoint
│   ├── config.py           # Pydantic Settings + env loading
│   ├── db/
│   │   ├── postgres.py     # SQLAlchemy engine, session, PostGIS/pgvector setup
│   │   └── neo4j.py        # Neo4j driver / context
│   ├── models/             # SQLAlchemy ORM models (Site, Zone, Observation, Event, PhotoPoint, Taxon, ...)
│   ├── schemas/            # Pydantic v2 request/response models
│   ├── api/                # FastAPI routers (v1)
│   ├── services/           # Business logic, import pipelines, queries
│   ├── utils/              # Shared helpers (provenance, review status, spatial, logging)
│   └── ...
├── alembic/                # Database migrations (Postgres)
├── tests/                  # pytest (unit + integration with testcontainers)
├── docker-compose.yml      # Local dev: postgres (postgis+pgvector) + neo4j (+ redis later)
├── Makefile                # Common developer commands
├── pyproject.toml          # Dependencies, ruff, mypy, pytest config, uv support
├── .pre-commit-config.yaml
├── .github/workflows/ci.yml
├── README.md
├── .env.example
└── data/                   # Gitignored; local media, exports, staging
```

## Quickstart (Development)

### 1. Prerequisites
- Python 3.12+
- Docker + Docker Compose (for local databases)
- uv (recommended) or pip
- Git

### 2. Clone & Setup
```bash
git clone https://github.com/dcaulton/plantlife.git
cd plantlife

# Recommended: use uv
uv sync --dev

# Or with pip
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 3. Start Local Databases
```bash
cp .env.example .env
# Edit .env with your preferred passwords if desired (defaults are fine for local dev)

make db-up
# or
docker compose up -d
```

This starts:
- Postgres 16 + PostGIS + pgvector on port 5432
- Neo4j 5.x on ports 7474 (HTTP) and 7687 (Bolt)

### 4. Run Migrations (once)
```bash
make migrate
# or
alembic upgrade head
```

### 5. Run the API (dev)
```bash
make run
# or
uv run uvicorn src.plantlife.main:app --reload --port 8000
```

Visit http://localhost:8000/docs for interactive OpenAPI UI.

### 6. Quality Checks
```bash
make lint          # ruff check + format check
make format        # ruff format --fix
make typecheck     # mypy
make test          # pytest (will use testcontainers for integration when written)
pre-commit install # once, then hooks run on commit
```

See `Makefile` for all available targets.

## Docker Compose Services

- **postgres**: PostGIS + pgvector enabled. Data persisted in `postgres_data/` volume.
- **neo4j**: Community edition with APOC plugin available (uncomment if needed later). Data in `neo4j_data/`.
- Future: `redis` for Celery, `plantlife-api` service for containerized runs.

## Data Model Philosophy (Preview)

- **Site** is the multitenant root. One Site = one physical restoration area (your yard). Carries name, estimated lat/long, visual map (hand-drawn → later orthophoto), zone definitions, metadata.
- Every major entity (`Observation`, `WorkEvent`, `PhotoPoint`, `Zone` contents, etc.) belongs to exactly one `Site`.
- **Taxon** backbone (initially seeded or imported) lives in Postgres + mirrored/expanded in Neo4j for rich relationships (taxonomy hierarchy, ecological interactions, phenology, provenance).
- Flexible **JSONB** columns for indicator metrics, notes, and future schema evolution without constant migrations.
- **PhotoPoint** + exemplar images enable consistent long-term visual monitoring from fixed locations.
- Provenance and review status tracked on imported/reviewed records (especially from Obsidian/iNaturalist).

Full schema and relationships defined in Phase 0/1 (see roadmap below).

## Roadmap (Alpha)

**Phase 0: Foundations (Current)**
- Project structure, tooling, docker-compose, env, quality gates
- Core database layer (Postgres + PostGIS + pgvector + Neo4j connections)
- Basic Site + Zone models + migrations
- Single-site default behavior with clean multitenant design

**Phase 1: Input Core**
- Observation, WorkEvent, Taxon, PhotoPoint CRUD + services
- iNaturalist read-only import + native status helper
- Smart Obsidian import (staging area + human review workflow)
- Media handling + exemplar logic
- Provenance + review status

**Phase 2: Retrieval & Usability**
- Useful SQL + Cypher queries
- Simple internal dashboard / exploration UI
- Site-aware export + backup (Postgres dump + Neo4j graph export)

**Phase 3: Polish & Integration Prep**
- RAG document ingestion pipeline (good chunking + metadata)
- Light LLM-assisted features (grounded in your PDFs + schema)
- Cleanup for long-term maintainability + future Weathervane loose coupling

We do **not** build advanced output, forecasting, or deep RAG until real data is flowing and the source of truth is solid.

## Backup & Longevity

- Structured export of Postgres (including JSONB) + full Neo4j graph dump is first-class and site-aware.
- RAG vector store is intentionally **not** backed up — it is rebuildable from your original PDFs/books.
- This protects the durable botanical record from day one.

## Contributing / Development Notes

This is a personal-but-serious system that may one day support others doing similar high-quality restoration work. Design decisions prioritize:

- Data integrity and reviewability over speed of entry
- Spatial + visual context as first-class citizens
- Human-in-the-loop for any LLM-assisted import
- Clean separation between ephemeral (RAG) and durable (structured + graph) layers
- Local-first operation on existing homelab hardware

When in doubt, ask: “Does this make the prairie restoration work more observable, learnable, and defensible over 10+ years?”

## License & Contact

Currently all rights reserved (Dave Caulton). This is a living personal infrastructure project that may evolve into something shareable.

For questions or collaboration on the vision: dcaulton@gmail.com

---

*Plantlife — because your prairie deserves a proper journal, not another spreadsheet.*
