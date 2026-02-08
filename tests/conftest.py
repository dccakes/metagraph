"""Shared test fixtures for GraphFlow test suite."""

from __future__ import annotations

import pytest

from graphflow.domain.models.schema import (
    NodeDefinition,
    Property,
    PropertyType,
    RelationshipDefinition,
    RelationshipSource,
    SchemaDefinition,
)


@pytest.fixture
def ecommerce_schema() -> SchemaDefinition:
    """Standard e-commerce schema used across test suites.

    Tables: users, orders, order_items, products, reviews
    All in public schema.
    """
    return SchemaDefinition(
        nodes={
            "User": NodeDefinition(
                label="User",
                pg_schema="public",
                pg_table="users",
                properties=[
                    Property(name="id", property_type=PropertyType.INTEGER, is_primary_key=True, nullable=False),
                    Property(name="name", property_type=PropertyType.STRING, nullable=False),
                    Property(name="email", property_type=PropertyType.STRING, nullable=False),
                    Property(name="created_at", property_type=PropertyType.DATETIME),
                ],
            ),
            "Order": NodeDefinition(
                label="Order",
                pg_schema="public",
                pg_table="orders",
                properties=[
                    Property(name="id", property_type=PropertyType.INTEGER, is_primary_key=True, nullable=False),
                    Property(name="user_id", property_type=PropertyType.INTEGER, is_foreign_key=True, nullable=False),
                    Property(name="total", property_type=PropertyType.FLOAT, nullable=False),
                    Property(name="status", property_type=PropertyType.STRING),
                    Property(name="created_at", property_type=PropertyType.DATETIME),
                ],
            ),
            "Product": NodeDefinition(
                label="Product",
                pg_schema="public",
                pg_table="products",
                properties=[
                    Property(name="id", property_type=PropertyType.INTEGER, is_primary_key=True, nullable=False),
                    Property(name="name", property_type=PropertyType.STRING, nullable=False),
                    Property(name="price", property_type=PropertyType.FLOAT, nullable=False),
                    Property(name="category", property_type=PropertyType.STRING),
                ],
            ),
            "OrderItem": NodeDefinition(
                label="OrderItem",
                pg_schema="public",
                pg_table="order_items",
                properties=[
                    Property(name="id", property_type=PropertyType.INTEGER, is_primary_key=True, nullable=False),
                    Property(name="order_id", property_type=PropertyType.INTEGER, is_foreign_key=True, nullable=False),
                    Property(name="product_id", property_type=PropertyType.INTEGER, is_foreign_key=True, nullable=False),
                    Property(name="quantity", property_type=PropertyType.INTEGER, nullable=False),
                ],
            ),
            "Review": NodeDefinition(
                label="Review",
                pg_schema="public",
                pg_table="reviews",
                properties=[
                    Property(name="id", property_type=PropertyType.INTEGER, is_primary_key=True, nullable=False),
                    Property(name="user_id", property_type=PropertyType.INTEGER, is_foreign_key=True, nullable=False),
                    Property(name="product_id", property_type=PropertyType.INTEGER, is_foreign_key=True, nullable=False),
                    Property(name="rating", property_type=PropertyType.INTEGER, nullable=False),
                    Property(name="text", property_type=PropertyType.STRING),
                ],
            ),
        },
        relationships=[
            RelationshipDefinition(
                rel_type="PLACED",
                from_node="User",
                to_node="Order",
                from_column="user_id",
                to_column="id",
                source=RelationshipSource.FOREIGN_KEY,
            ),
            RelationshipDefinition(
                rel_type="CONTAINS",
                from_node="Order",
                to_node="OrderItem",
                from_column="id",
                to_column="order_id",
                source=RelationshipSource.FOREIGN_KEY,
            ),
            RelationshipDefinition(
                rel_type="IS_PRODUCT",
                from_node="OrderItem",
                to_node="Product",
                from_column="product_id",
                to_column="id",
                source=RelationshipSource.FOREIGN_KEY,
            ),
            RelationshipDefinition(
                rel_type="REVIEWED",
                from_node="User",
                to_node="Review",
                from_column="id",
                to_column="user_id",
                source=RelationshipSource.FOREIGN_KEY,
            ),
            RelationshipDefinition(
                rel_type="REVIEWS_PRODUCT",
                from_node="Review",
                to_node="Product",
                from_column="product_id",
                to_column="id",
                source=RelationshipSource.FOREIGN_KEY,
            ),
        ],
        pg_schemas=["public"],
        pg_version="16.2",
        database_name="graphflow_dev",
    )
