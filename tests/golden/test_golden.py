"""
Golden file test runner.

Runs all golden tests by loading YAML files and comparing
Cypher-to-SQL translation against expected output.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from .conftest import GoldenTest, collect_golden_files, normalize_sql, sql_diff


def load_test_cases() -> list[GoldenTest]:
    """Load all golden test cases for parametrization."""
    golden_dir = Path(__file__).parent
    files = collect_golden_files(golden_dir)
    return [GoldenTest.from_yaml(f) for f in files if f.name != "README.md"]


# Parametrize with all golden test files
GOLDEN_TESTS = load_test_cases()


@pytest.mark.golden
@pytest.mark.parametrize(
    "test_case",
    GOLDEN_TESTS,
    ids=[t.name for t in GOLDEN_TESTS],
)
def test_cypher_to_sql_translation(test_case: GoldenTest, schema_registry_factory):
    """
    Test that Cypher translates to expected SQL.

    Each test case loads from a YAML file containing:
    - cypher: Input Cypher query
    - sql: Expected SQL output
    - schema: Which test schema to use
    """
    # Skip if we don't have the translator yet
    pytest.importorskip("graphflow.infrastructure.translator")

    from graphflow.infrastructure.translator import CypherTranslator

    # Load schema for this test
    schema_registry = schema_registry_factory(test_case.schema)

    # Create translator
    translator = CypherTranslator(schema_registry)

    if test_case.error_expected:
        # This test expects an error
        with pytest.raises(Exception) as exc_info:
            translator.translate(test_case.cypher)
        assert test_case.error_expected in str(exc_info.value)
    else:
        # Normal translation test
        result = translator.translate(test_case.cypher)

        # Compare normalized SQL
        expected_norm = normalize_sql(test_case.expected_sql)
        actual_norm = normalize_sql(result.sql)

        if expected_norm != actual_norm:
            diff = sql_diff(test_case.expected_sql, result.sql)
            pytest.fail(
                f"SQL mismatch for {test_case.name}\n"
                f"Description: {test_case.description}\n"
                f"Cypher: {test_case.cypher}\n"
                f"{diff}"
            )


@pytest.mark.golden
@pytest.mark.integration
@pytest.mark.parametrize(
    "test_case",
    [t for t in GOLDEN_TESTS if t.expected_rows is not None],
    ids=[t.name for t in GOLDEN_TESTS if t.expected_rows is not None],
)
def test_sql_execution_correctness(test_case: GoldenTest, test_db, schema_registry_factory):
    """
    Test that generated SQL returns expected results when executed.

    Only runs for test cases that specify expected_rows or expected_columns.
    Requires a real PostgreSQL connection (integration test).
    """
    pytest.importorskip("graphflow.infrastructure.translator")
    pytest.importorskip("asyncpg")

    from graphflow.infrastructure.translator import CypherTranslator

    schema_registry = schema_registry_factory(test_case.schema)
    translator = CypherTranslator(schema_registry)

    result = translator.translate(test_case.cypher)

    # Execute the SQL
    import pandas as pd

    df = pd.read_sql(result.sql, test_db)

    # Check row count
    if test_case.expected_rows is not None:
        assert len(df) == test_case.expected_rows, (
            f"Expected {test_case.expected_rows} rows, got {len(df)}"
        )

    # Check columns
    if test_case.expected_columns is not None:
        assert list(df.columns) == test_case.expected_columns, (
            f"Expected columns {test_case.expected_columns}, got {list(df.columns)}"
        )


# =============================================================================
# Test Discovery Verification
# =============================================================================


def test_golden_files_exist():
    """Verify that golden test files exist and are loadable."""
    tests = load_test_cases()
    assert len(tests) >= 10, f"Expected at least 10 golden tests, found {len(tests)}"


def test_all_golden_files_have_required_fields():
    """Verify all golden files have required fields."""
    tests = load_test_cases()
    for test in tests:
        assert test.cypher, f"{test.name} missing 'cypher' field"
        assert test.expected_sql or test.error_expected, (
            f"{test.name} missing 'sql' or 'error' field"
        )
        assert test.schema, f"{test.name} missing 'schema' field"
