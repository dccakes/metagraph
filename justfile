# GraphFlow task runner
# Install: https://github.com/casey/just

default:
    @just --list

# ── Testing ──

test:
    pytest tests/unit/ -x -q

test-all:
    pytest tests/ -x --timeout=60

test-golden:
    pytest tests/golden/ -x -q

test-security:
    pytest tests/security/ -x -q

test-property:
    pytest tests/property/ -x -q

test-integration:
    pytest tests/integration/ -x --timeout=30

test-performance:
    pytest tests/performance/ -x --timeout=120

test-coverage:
    coverage run -m pytest tests/unit/ tests/golden/ -x -q
    coverage report --show-missing
    coverage html

# ── Code Quality ──

lint:
    ruff check src/ tests/
    ruff format --check src/ tests/
    mypy src/graphflow/

format:
    ruff format src/ tests/
    ruff check --fix src/ tests/

imports:
    lint-imports

check: lint imports test
    @echo "✅ All checks passed"

# ── Development ──

dev-db:
    docker compose up -d postgres

dev-db-stop:
    docker compose down

dev-db-reset:
    docker compose down -v
    docker compose up -d postgres

generate-parser:
    cd src/graphflow/infrastructure/translator/parser && \
    antlr4 -Dlanguage=Python3 -visitor -no-listener Cypher.g4 -o generated/

# ── Cleanup ──

clean:
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
    find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
    find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
    find . -type d -name .ruff_cache -exec rm -rf {} + 2>/dev/null || true
    find . -type d -name htmlcov -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name .coverage -delete 2>/dev/null || true
