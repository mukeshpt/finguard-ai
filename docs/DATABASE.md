# FinGuard AI — Database Schema

Defined via SQLAlchemy 2.0 ORM in `backend/app/db/models.py`. Compatible with **PostgreSQL 16** (production) and **SQLite** (zero-config local development).

## Tables
- **`users`**: `id` (PK), `name`, `email` (unique indexed), `password_hash` (salted scrypt), `role`, `preferred_ai_provider`, `created_at`, `updated_at`.
- **`user_sessions`**: `id` (PK), `user_id` (FK -> `users.id`), `token_jti` (unique indexed), `expires_at`, `revoked`, `created_at`.
- **`investigations`**: `id` (PK), `user_id` (FK -> `users.id`), `title`, `input_type`, `original_content`, `extracted_text`, `source_url`, `source_filename`, `status`, `overall_verdict`, `confidence_score`, `confidence_label`, `analysis_mode`, `is_demo`, `is_saved`, `is_shared`, `share_token`, `summary_json`, `created_at`.
- **`claims`**: `id` (PK), `investigation_id` (FK -> `investigations.id`), `order_index`, `claim_text`, `category`, `verdict`, `confidence_score`, `explanation`, `what_is_accurate`, `what_is_inaccurate`, `missing_context`, `entities_json`, `spans_json`, `math_checks_json`, `manipulation_flags_json`.
- **`evidence`**: `id` (PK), `claim_id` (FK -> `claims.id`), `investigation_id` (FK -> `investigations.id`), `source_title`, `source_url`, `publisher`, `publication_date`, `evidence_type`, `stance_summary`, `extracted_snippet`, `relevance`, `credibility_score`, `credibility_tier`, `is_primary_source`, `is_outdated`, `credibility_breakdown_json`.
- **`reports`**: `id` (PK), `investigation_id` (unique FK -> `investigations.id`), `user_id` (FK -> `users.id`), `report_content` (JSON), `markdown_content`, `is_saved`, `created_at`.
- **`knowledge_documents`**: `id` (PK), `title`, `publisher`, `source_url`, `publication_date`, `jurisdiction`, `category`, `credibility_tier`, `credibility_score`, `is_primary_source`, `content`, `key_facts_json`, `created_at`.

## PostgreSQL & Migration Setup
```bash
createdb finguard_ai
export DATABASE_URL="postgresql+psycopg2://finguard:finguard_dev_password@localhost:5432/finguard_ai"
cd backend
alembic upgrade head
```
Tables also auto-create and regulatory seed records initialize idempotently on FastAPI startup (`lifespan` in `app/main.py`).
