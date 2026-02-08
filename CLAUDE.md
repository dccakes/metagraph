# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**GraphFlow / MetaGraph** — translates Cypher graph queries and natural language questions into standard PostgreSQL SQL. No extensions, no migration, no new database. Connects to existing PostgreSQL databases, introspects foreign keys as graph edges, and generates parameterized SQL from Cypher via an ANTLR4-based translator pipeline.

The project is in early development (Phase 1). The directory scaffold and domain models exist, but most implementation files are empty `__init__.py` stubs.

## Commands

```bash
# Setup
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
docker compose up -d postgres    # Dev PostgreSQL (localhost:5432, user: graphflow, pass: graphflow_dev, db: graphflow_dev)

# Testing (via just task runner)
just test                        # Unit tests only: pytest tests/unit/ -x -q
just test-all                    # Full suite: pytest tests/ -x --timeout=60
just test-golden                 # Golden file translator tests
just test-security               # SQL injection/safety tests
just test-integration            # Integration tests (requires Docker PG)
just test-coverage               # Coverage report for unit + golden tests

# Single test file/function
pytest tests/unit/domain/test_models.py -x -q
pytest tests/unit/use_cases/test_run_query.py::test_run_query_returns_results -x -q

# Code quality
just lint                        # ruff check + ruff format --check + mypy
just format                      # Auto-fix formatting and lint issues
just imports                     # Verify architectural layer constraints (import-linter)
just check                       # lint + imports + test (full pre-commit check)

# ANTLR4 parser regeneration (only when Cypher.g4 grammar changes)
just generate-parser
```

## Architecture

Clean Architecture with four layers. **The dependency rule is strictly enforced via import-linter** (configured in `pyproject.toml`).

```
Adapters (CLI/Typer, Web/FastAPI, MCP/FastMCP)
    → Use Cases (connect, discover_schema, translate_query, run_query, natural_language)
        → Domain (models, ports as Protocol classes, exceptions)
            ← Infrastructure (postgres/asyncpg, translator/ANTLR4, llm/Anthropic, schema/YAML)
```

Package structure under `src/graphflow/`:

| Directory | Layer | May Import From | Never Import From |
|-----------|-------|-----------------|-------------------|
| `domain/` | 1 (innermost) | pydantic, stdlib only | use_cases, infrastructure, adapters, config |
| `use_cases/` | 2 | domain | infrastructure, adapters, config |
| `infrastructure/` | 3 | domain, external libs | use_cases, adapters, config |
| `adapters/` | 4 (outermost) | use_cases, domain, config | infrastructure (never directly) |
| `config/` | composition root | all layers (wiring only) | — |

**Critical rule:** Adapters never import infrastructure directly. They call use cases, which depend on domain ports (Protocol interfaces), which infrastructure implements. `config/container.py` is the only place that wires concrete implementations to ports.

### Translator Pipeline

The Cypher-to-SQL translator (`infrastructure/translator/`) follows a three-phase pipeline:
1. **Parse** — ANTLR4 grammar (`parser/Cypher.g4`) → parse tree (syntax validation only)
2. **Visit** — `visitors/cypher_visitor.py` walks AST → intermediate representation (`visitors/ir.py`)
3. **Generate** — `generator/sql_generator.py` converts IR → parameterized SQL with schema-qualified table names

### Key Design Patterns

- **Port/Adapter:** Every external system is accessed through a Protocol interface in `domain/ports/`. Implementations live in `infrastructure/`.
- **Use case pattern:** Each use case has a single `async execute()` method. Ports are injected via constructor. Returns domain models only.
- **All domain models are immutable** (`frozen=True` Pydantic BaseModel).
- **Async by default:** All port methods and use case execute methods are async.
- **Parameterization:** All user-supplied values become query parameters (`$1`, `$2`...). Table/column names come exclusively from SchemaRegistry. Never string-interpolate user input into SQL.

## Test Organization

| Directory | Purpose | Speed |
|-----------|---------|-------|
| `tests/unit/domain/` | Domain model validation | <1ms each |
| `tests/unit/use_cases/` | Use cases with mocked ports (AsyncMock) | <5ms each |
| `tests/golden/` | Cypher→SQL golden file tests | <10ms each |
| `tests/property/` | Hypothesis property-based tests | <50ms each |
| `tests/security/` | SQL injection vectors | <10ms each |
| `tests/integration/` | Real PostgreSQL via Docker | <200ms each |
| `tests/performance/` | Regression benchmarks (100k+ rows) | <30s each |

Pytest markers: `integration`, `golden`, `security`, `performance`, `slow`. Async mode is `auto` (pytest-asyncio).

## Code Standards

- **Python 3.12+**, ruff for lint/format (line-length=100), mypy strict mode
- Max 300 lines per file, max 40 lines per function
- f-strings only (no `%` or `.format()`)
- `from __future__ import annotations` for forward references
- Import order: stdlib → third-party → graphflow domain → local relative
- CLI entrypoint: `graphflow` (mapped to `src/graphflow/adapters/cli/main:app`)
- Config via env vars with `GRAPHFLOW_` prefix or `.env` file (Pydantic Settings)

## Reference Documentation

- Full architecture spec: `architecture-guide.md` (root) or `docs/architecture/architecture-guide.md`
- Requirements: `docs/requirements/` (M1–M6 must-have, S1–S7 should-have)
- ADRs: `docs/architecture/ADR-*.md`
- Testing strategy: `docs/dx/testing-strategy.md`
