"""
Golden file test fixtures and utilities.

Provides pytest fixtures for loading golden test files and comparing
Cypher-to-SQL translation output against expected results.
"""

from __future__ import annotations

import re
import textwrap
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml

GOLDEN_DIR = Path(__file__).parent


@dataclass
class GoldenTest:
    """Represents a single golden file test case."""

    name: str
    description: str
    schema: str
    cypher: str
    expected_sql: str
    expected_rows: int | None = None
    expected_columns: list[str] | None = None
    tags: list[str] | None = None
    error_expected: str | None = None
    path: Path | None = None

    @classmethod
    def from_yaml(cls, path: Path) -> GoldenTest:
        """Load a golden test from a YAML file."""
        with open(path) as f:
            data = yaml.safe_load(f)

        return cls(
            name=path.stem,
            description=data.get("description", ""),
            schema=data.get("schema", "ecommerce"),
            cypher=textwrap.dedent(data.get("cypher", "")).strip(),
            expected_sql=textwrap.dedent(data.get("sql", "")).strip(),
            expected_rows=data.get("expected_rows"),
            expected_columns=data.get("expected_columns"),
            tags=data.get("tags", []),
            error_expected=data.get("error"),
            path=path,
        )


def normalize_sql(sql: str) -> str:
    """
    Normalize SQL for comparison.

    - Collapse whitespace
    - Uppercase keywords
    - Consistent quoting
    - Remove comments
    """
    # Remove SQL comments
    sql = re.sub(r"--.*$", "", sql, flags=re.MULTILINE)
    sql = re.sub(r"/\*.*?\*/", "", sql, flags=re.DOTALL)

    # Collapse whitespace
    sql = " ".join(sql.split())

    # Uppercase SQL keywords
    keywords = [
        "SELECT",
        "FROM",
        "WHERE",
        "JOIN",
        "LEFT",
        "RIGHT",
        "INNER",
        "OUTER",
        "ON",
        "AND",
        "OR",
        "NOT",
        "IN",
        "IS",
        "NULL",
        "AS",
        "ORDER",
        "BY",
        "GROUP",
        "HAVING",
        "LIMIT",
        "OFFSET",
        "DISTINCT",
        "UNION",
        "EXCEPT",
        "INTERSECT",
        "WITH",
        "RECURSIVE",
        "CASE",
        "WHEN",
        "THEN",
        "ELSE",
        "END",
        "CAST",
        "COUNT",
        "SUM",
        "AVG",
        "MIN",
        "MAX",
        "EXISTS",
        "ANY",
        "ALL",
        "BETWEEN",
        "LIKE",
        "ILIKE",
        "ASC",
        "DESC",
        "NULLS",
        "FIRST",
        "LAST",
        "TRUE",
        "FALSE",
        "COALESCE",
        "NULLIF",
    ]

    for keyword in keywords:
        # Match keyword as whole word (not part of identifier)
        sql = re.sub(
            rf"\b{keyword}\b",
            keyword,
            sql,
            flags=re.IGNORECASE,
        )

    return sql.strip()


def sql_diff(expected: str, actual: str) -> str:
    """Generate a readable diff between expected and actual SQL."""
    expected_norm = normalize_sql(expected)
    actual_norm = normalize_sql(actual)

    if expected_norm == actual_norm:
        return ""

    # Simple line-by-line diff
    expected_lines = expected.strip().split("\n")
    actual_lines = actual.strip().split("\n")

    diff_lines = ["", "Expected SQL:", "─" * 40]
    diff_lines.extend(f"  {line}" for line in expected_lines)
    diff_lines.extend(["", "Actual SQL:", "─" * 40])
    diff_lines.extend(f"  {line}" for line in actual_lines)
    diff_lines.extend(["", "Normalized comparison:", "─" * 40])
    diff_lines.append(f"  Expected: {expected_norm[:100]}...")
    diff_lines.append(f"  Actual:   {actual_norm[:100]}...")

    return "\n".join(diff_lines)


def collect_golden_files(directory: Path | None = None) -> list[Path]:
    """Collect all golden test YAML files."""
    base_dir = directory or GOLDEN_DIR
    return sorted(base_dir.rglob("*.yaml"))


# =============================================================================
# Pytest Fixtures
# =============================================================================


@pytest.fixture(scope="session")
def golden_tests() -> list[GoldenTest]:
    """Load all golden tests."""
    files = collect_golden_files()
    return [GoldenTest.from_yaml(f) for f in files]


@pytest.fixture(scope="session")
def schema_registry_factory():
    """
    Factory to create schema registries for different test schemas.

    Returns a function that takes a schema name and returns a SchemaRegistry.
    """
    from graphflow.infrastructure.schema import SchemaRegistry

    _cache: dict[str, Any] = {}

    def factory(schema_name: str) -> SchemaRegistry:
        if schema_name not in _cache:
            schema_path = GOLDEN_DIR.parent / "fixtures" / "schemas" / f"{schema_name}.sql"
            if not schema_path.exists():
                raise FileNotFoundError(f"Schema file not found: {schema_path}")
            _cache[schema_name] = SchemaRegistry.from_ddl_file(schema_path)
        return _cache[schema_name]

    return factory


@pytest.fixture
def assert_sql_equal():
    """Fixture providing SQL comparison assertion."""

    def _assert(expected: str, actual: str, msg: str = "") -> None:
        expected_norm = normalize_sql(expected)
        actual_norm = normalize_sql(actual)

        if expected_norm != actual_norm:
            diff = sql_diff(expected, actual)
            pytest.fail(f"{msg}\n{diff}" if msg else diff)

    return _assert


# =============================================================================
# Pytest Configuration
# =============================================================================


def pytest_addoption(parser):
    """Add golden test options."""
    parser.addoption(
        "--golden-update",
        action="store_true",
        default=False,
        help="Update golden files with actual output",
    )


def pytest_configure(config):
    """Configure golden test markers."""
    config.addinivalue_line("markers", "golden: mark test as a golden file test")


def pytest_collection_modifyitems(config, items):
    """Add golden marker to tests in golden directory."""
    for item in items:
        if "golden" in str(item.fspath):
            item.add_marker(pytest.mark.golden)
