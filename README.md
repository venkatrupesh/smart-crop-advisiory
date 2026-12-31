# Smart Crop Advisory

A web-based agricultural exploration project using soil and crop suitability checks, weather requests and location-based water-resource lookup.

**Stack:** HTML · JavaScript · CSS · Flask · SQLAlchemy · scikit-learn · Chart.js

## Code map

- `index.html`, `predict.html`, `soil_db.html` — frontend workflows
- `backend/app.py` — Flask API, soil/crop logic and external data lookups
- `backend/seed_crops.py`, `backend/seed_soils.py` — database seed scripts
- `backend/init_db.py` — database initialization
- [TODO.md](TODO.md) — development notes

## Development status

An earlier agriculture prototype; the backend includes generated training data and rule-based scoring. Results are illustrative, not field-validated agricultural recommendations. Weather and map-related features depend on valid external services. A reproducible dependency manifest and environment-variable template should be added before distributing a setup package.

See [AgriRagx](https://github.com/venkatrupesh/AgriRagx) for a related project.
