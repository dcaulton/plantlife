# Plantlife / Yard Biome Monitoring — Context & Practices

**Last updated:** 2026-12-20  
**Repo:** https://github.com/dcaulton/plantlife  
**Related:** Sound Detection project (BirdNET + Perch, Neo4j taxonomy, Postgres, homelab)

This document keeps future conversations (Grok + local agents) aligned on goals, stack, decisions, and working practices for the plant monitoring side of the yard biome work.

## 1. Goals & Philosophy

- **Ultimate goal:** Characterize and celebrate the whole front-yard biome (plants, animals, insects, microbes, phenology, interactions).
- **Current focus:** Plant phenocams and plant monitoring as the next high-leverage addition after sound detection.
- **Philosophy (inherited from plantlife README):**
  - Botany-led and input-first.
  - Source-of-truth data model that supports long-term restoration tracking.
  - Multitenant-friendly but primarily for personal yard use.
  - Prefer durable, queryable data over flashy features.
  - Local-first / homelab deployment.
- **Integration intent:** Plant observations, phenology events, and image-derived metrics should feed the same Neo4j taxonomy graph and narrative/summary systems used by the sound-detection pipeline where it makes sense.

## 2. Tech Stack (aligned with sound-detection preferences)

| Layer              | Choice                                      | Notes |
|--------------------|---------------------------------------------|-------|
| Language           | Python                                      | Primary |
| API / Services     | FastAPI + Pydantic v2                       | Existing plantlife structure |
| Relational DB      | Postgres + PostGIS + pgvector               | Spatial + embeddings |
| Graph DB           | Neo4j                                       | Shared taxonomy (Taxon, PARENT_OF, etc.) |
| Migrations         | Alembic                                     | |
| Task / background  | (Future) Celery + Redis or similar         | For image processing jobs |
| Frontend (early)   | Streamlit or HTMX + FastAPI                 | Keep lightweight |
| Packaging / tooling| uv, ruff, mypy, pre-commit, pytest          | |
| Deployment         | docker-compose (dev), MicroK8s / ArgoCD (homelab) | Same pattern as sound-detection |
| Image storage      | Local PVC / object storage or filesystem    | Prefer local |

**Existing plantlife layout to preserve/extend:**
- `src/plantlife/` (main.py, config, db/, models/, schemas/, api/, services/, utils/)
- Alembic, tests, docker-compose.yml, Makefile, pyproject.toml

We can gut and rebuild pieces, but prefer to keep the overall architecture and shared databases.

## 3. Plant Phenocams — High-Level Approach

### What we want
- Fixed or semi-fixed cameras capturing consistent views of the yard / key zones over seasons.
- Time-series of images suitable for:
  - Visual phenology (leaf-out, flowering, senescence, growth).
  - Greenness / vegetation indices (GCC, GLI, etc. from RGB).
  - Automated plant detection / ID (where feasible).
  - Correlation with sound detections, weather, soil sensors.
- Outputs that can become structured observations linked to sites/zones/taxa.

### Practical starting points
- **Cameras:** Raspberry Pi Camera (or HQ), ESP32-CAM, existing IP/security cameras with RTSP, or dedicated time-lapse cams. Prefer something that can run locally and push images to the homelab.
- **Capture cadence:** Daily midday (or consistent solar time) for seasonal phenology; higher frequency for specific events (flowering, emergence).
- **Consistency matters more than perfection:** Fixed FOV, minimize auto white-balance / aggressive processing, note weather/illumination.
- **Processing pipeline (target):**
  1. Ingest images (timestamp, camera/site/zone metadata).
  2. Optional: stabilize / register frames.
  3. Compute simple indices (GCC, etc.) on ROIs.
  4. Optional vision models for detection/classification.
  5. Store images + derived metrics as observations.
  6. Link to Neo4j taxa where possible.
- **Open references:** PhenoCam network practices, GCC time series, open rotating/panoramic systems (e.g. VegTrack360 style) if multi-angle is wanted later.

### Near-term scope (recommended)
1. Define Site / Zone / Camera models (extend existing if present).
2. Simple image ingest endpoint or folder watcher.
3. Basic daily capture script or integration with an existing camera.
4. Store + display time series (even without fancy CV first).
5. Later: ROI greenness curves, plant ID experiments, narrative integration.

## 4. Data Model Principles

- Sites and Zones as first-class (yard has multiple zones).
- Observations are timestamped, source-attributed, and can be image-backed or metric-backed.
- Taxonomy lives in Neo4j (shared with sound project where practical); Postgres holds transactional/spatial data and embeddings.
- Prefer explicit links over free-text when possible.
- Keep raw images; derive features on demand or via background jobs.

## 5. Working Practices (for Grok + local agents)

- **Repo as source of truth:** Code, schemas, and this document live in `plantlife`.
- **This document:** Update it when major decisions are made. Treat it as the alignment artifact.
- **Division of labor:**
  - Grok: architecture discussion, schema design, research, drafting code/docs, reviewing approaches.
  - Local agents: implementation, testing, running migrations, deploying, iterating on real data.
- **Style:**
  - Prefer clear, typed Python (Pydantic models, SQLAlchemy 2.0).
  - Small, focused services.
  - Document non-obvious decisions in code comments or ADRs if the project grows.
- **Database:** Coordinate schema changes carefully; both projects may share Neo4j taxonomy nodes.
- **Homelab:** Follow existing patterns (ArgoCD app-of-apps style if used, Traefik, etc.).
- **Secrets:** Never commit credentials. Use .env / sealed secrets.

## 6. Open Questions / Next Decisions

- Exact camera hardware and mounting for first phenocam.
- Whether to start with pure RGB greenness indices or also experiment with plant detection models early.
- How tightly to couple plantlife services with the existing sound-detection services vs. keep them separate but sharing DBs.
- Image storage location and retention policy.
- First zone(s) of the yard to instrument.

## 7. Related Projects & References

- Sound Detection: BiomeSummaryService, grading/filtering, Neo4j taxonomy from GBIF/iNaturalist, SpeciesSiteProximity, homelab deployment.
- PhenoCam network literature (GCC, consistent midday imaging).
- Open hardware examples: PiCam-style systems, ESP32-CAM time-lapse, rotating platforms if multi-view is desired later.

---

*Update this file in the repo when decisions solidify. Point future chats at it (or paste relevant sections) to stay aligned.*
