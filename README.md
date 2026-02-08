# Metagraph

**Translate graph queries into standard PostgreSQL SQL. No extensions. No migration. No new database.**

MetaGraph lets you explore your existing PostgreSQL database as a graph. It translates Cypher queries and natural language questions into standard SQL, executes them against your unmodified database, and shows you the generated SQL so you can learn and trust the results.

## Why MetaGraph?

Every PostgreSQL database is already a graph. Foreign keys are edges. Rows are nodes. But SQL makes you think in JOINs instead of relationships. MetaGraph bridges that gap:

```
# Your question
"Which customers purchased products also bought by Alice?"

# MetaGraph generates
MATCH (alice:User {name: 'Alice'})-[:PURCHASED]->(p:Product)<-[:PURCHASED]-(other:User)
RETURN DISTINCT other.name, p.name

# Which becomes
SELECT DISTINCT other.name, p.name
FROM public.users alice
JOIN public.orders o1 ON o1.user_id = alice.id
JOIN public.order_items oi1 ON oi1.order_id = o1.id
JOIN public.products p ON oi1.product_id = p.id
JOIN public.order_items oi2 ON oi2.product_id = p.id
JOIN public.orders o2 ON oi2.order_id = o2.id
JOIN public.users other ON o2.user_id = other.id
WHERE alice.name = $1 AND other.id != alice.id
```

## Quick Start

```bash
# Install
pip install metagraph

# Connect to your database
metagraph connect postgresql://user:pass@localhost:5432/mydb

# Discover your schema as a graph
metagraph discover

# Query with Cypher
metagraph query "MATCH (u:User)-[:PLACED]->(o:Order) WHERE o.total > 100 RETURN u.name, o.total"

# Or ask in plain English
metagraph natural "Which users have placed orders over $100?"

# Launch visual explorer
metagraph explore
```

## How It Works

1. **Connect** — MetaGraph connects to your PostgreSQL database with read-only access
2. **Discover** — Introspects foreign keys and infers relationships, generating a graph schema (`.metagraph/schema.yml`)
3. **Translate** — Cypher queries are parsed (ANTLR4), converted to an intermediate representation, and generated as parameterized SQL
4. **Execute** — Standard SQL runs against your database. No extensions required. No data copied.
5. **Show** — Results displayed alongside the generated SQL for full transparency

## Design Principles

- **Zero installation on your database** — Works with any PostgreSQL 14+ instance, unmodified, read-only
- **Transparency by default** — Every query shows the generated SQL. Trust is built by showing work
- **Security first** — All queries parameterized. LLM never sees your data, only schema metadata. Read-only by design
- **Honest about scope** — Published [compatibility matrix](docs/dx/testing-strategy.md) shows exactly what's supported

## Architecture

GraphFlow follows Clean Architecture with strict layer separation:

```
Adapters (CLI, Web, MCP)
    → Use Cases (TranslateQuery, DiscoverSchema, RunQuery)
        → Domain (Models, Ports, Exceptions)
            ← Infrastructure (PostgreSQL, ANTLR4 Translator, Claude LLM, Schema YAML)
```

See [Architecture Guide](docs/architecture/architecture-guide.md) for the complete specification.

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture Guide](docs/architecture/architecture-guide.md) | Layer boundaries, interfaces, data flows, implementation patterns |
| [Requirements](docs/requirements/) | Feature specifications (M1–M6 must-have, S1–S7 should-have) |
| [DX & Testing Strategy](docs/dx/) | Onboarding flow, 7-layer testing pyramid |
| [Research](docs/research/) | Competitive analysis, use case validation, open-core patterns |
| [Architecture Decision Records](docs/architecture/) | ADR-001 through ADR-004 |

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Runtime | Python 3.12+ | Application runtime |
| Web Framework | FastAPI | REST API + WebSocket for explorer |
| CLI Framework | Typer | Command-line interface |
| PostgreSQL Driver | asyncpg | Async database access |
| Query Parser | ANTLR4 | Cypher grammar parsing |
| LLM Client | Anthropic SDK | Natural language query translation |
| Data Validation | Pydantic v2 | Domain models, config, serialization |

## Development

```bash
git clone https://github.com/<org>/graphflow.git
cd graphflow
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
docker compose up -d postgres
just test
```

See [Development Workflow](docs/architecture/architecture-guide.md#12-development-workflow) for the complete setup guide.

## License

[License details TBD — see ADR-004 for open-core model decision]
