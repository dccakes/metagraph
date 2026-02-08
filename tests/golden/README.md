# Golden File Tests

Golden file tests verify that Cypher-to-SQL translation produces correct, stable output.

## Format

Each golden test is a YAML file with the following structure:

```yaml
# Human-readable description
description: "Simple node match with property return"

# The schema context for this test
schema: ecommerce  # References tests/fixtures/schemas/ecommerce.sql

# Input: Cypher query
cypher: |
  MATCH (c:Customer)
  RETURN c.name, c.email

# Expected output: SQL query
sql: |
  SELECT
    "customers"."name",
    "customers"."email"
  FROM "customers"

# Optional: Expected result when executed against seed data
# Useful for verifying semantic correctness, not just syntactic
expected_rows: 5
expected_columns: ["name", "email"]

# Optional: Tags for filtering tests
tags:
  - basic
  - match
  - properties
```

## Directory Structure

```
tests/golden/
├── README.md           # This file
├── conftest.py         # Pytest fixtures for golden tests
├── test_golden.py      # Test runner
│
├── basic/              # Basic MATCH patterns
│   ├── 001_simple_node_match.yaml
│   ├── 002_node_with_label.yaml
│   └── ...
│
├── relationships/      # Relationship patterns
│   ├── 010_single_hop.yaml
│   ├── 011_multi_hop.yaml
│   └── ...
│
├── filters/            # WHERE clauses
│   ├── 020_equality.yaml
│   ├── 021_comparison.yaml
│   └── ...
│
├── aggregations/       # COUNT, SUM, etc.
│   ├── 030_count.yaml
│   ├── 031_sum_avg.yaml
│   └── ...
│
├── paths/              # Variable-length paths
│   ├── 040_bounded_path.yaml
│   ├── 041_shortest_path.yaml
│   └── ...
│
└── errors/             # Expected error cases
    ├── 090_unsupported_feature.yaml
    └── ...
```

## Running Golden Tests

```bash
# Run all golden tests
pytest tests/golden -v

# Run specific category
pytest tests/golden/basic -v

# Update golden files (when intentionally changing output)
pytest tests/golden --golden-update

# Run with verbose diff on failure
pytest tests/golden -v --tb=long
```

## Adding New Tests

1. Create a new `.yaml` file in the appropriate directory
2. Follow the naming convention: `NNN_descriptive_name.yaml`
3. Include all required fields: `description`, `schema`, `cypher`, `sql`
4. Run the test to verify it passes
5. Commit both the test file and any schema changes

## SQL Normalization

Before comparison, SQL is normalized:
- Whitespace collapsed
- Keywords uppercased
- Identifiers quoted consistently
- Comments removed

This allows golden files to be readable while still matching generated output.

## Schema References

Available schemas for testing:

| Schema | Description | Tables |
|--------|-------------|--------|
| `ecommerce` | E-commerce with customers, orders, products | 6 tables |
| `blog` | Simple blog with users, posts, comments | 3 tables |
| `social` | Social network with users, follows, posts | 4 tables |
| `hr` | HR system with employees, departments (self-ref) | 3 tables |
| `minimal` | Minimal schema for edge cases | 2 tables |
