"""Shared test fixtures for MTCG microservices.

This module provides reusable fixture functions to eliminate duplication
between Catalog and Library test suites.
"""

import uuid
from datetime import UTC, datetime
from typing import Any

from mtcg_events.envelope import EventEnvelope


def test_uuid() -> uuid.UUID:
    """Generate a deterministic test UUID.

    Uses namespace UUID for reproducibility while being unique per test run.
    This is better than fixed UUIDs for test isolation.

    Returns:
        A UUID v5 in the DNS namespace
    """
    return uuid.uuid5(uuid.NAMESPACE_DNS, "test.mtcg.local")


def test_tenant_id() -> uuid.UUID:
    """Generate a deterministic test tenant UUID.

    Returns:
        A UUID v5 for the test tenant
    """
    return uuid.uuid5(uuid.NAMESPACE_DNS, "test-tenant.mtcg.local")


def make_event_envelope(
    event_type: str,
    payload: dict[str, Any],
    tenant_id: str | None = None,
    user_id: str = "test-user",
    **kwargs: Any,
) -> EventEnvelope:
    """Create an event envelope for testing.

    Args:
        event_type: Event type (e.g., "evt.catalog.resolved.v1")
        payload: Event payload data
        tenant_id: Tenant ID (uses test tenant if not provided)
        user_id: User ID (defaults to "test-user")
        **kwargs: Additional envelope fields to override

    Returns:
        EventEnvelope instance

    Example:
        envelope = make_event_envelope(
            "evt.test.v1",
            {"test": "data"},
            tenant_id="tenant-123"
        )
    """
    return EventEnvelope(
        event_id=uuid.uuid4(),
        event_type=event_type,
        schema_version=1,
        occurred_at=datetime.now(UTC),
        producer="test-service",
        tenant_id=tenant_id or str(test_tenant_id()),
        user_id=user_id,
        correlation_id=uuid.uuid4(),
        idempotency_key=uuid.uuid4(),
        payload=payload,
        **kwargs,
    )


def make_ingest_accepted_event(
    raw_text: str = "Lightning Bolt",
    quantity: int = 1,
    tenant_id: str | None = None,
    user_id: str = "test-user",
) -> EventEnvelope:
    """Create an ingest accepted event for testing.

    Args:
        raw_text: Raw card text to ingest
        quantity: Quantity of cards
        tenant_id: Tenant ID
        user_id: User ID

    Returns:
        EventEnvelope for evt.ingest.accepted.v1
    """
    return make_event_envelope(
        "evt.ingest.accepted.v1",
        {
            "batch_id": str(uuid.uuid4()),
            "items": [
                {
                    "raw_text": raw_text,
                    "quantity": quantity,
                }
            ],
        },
        tenant_id=tenant_id,
        user_id=user_id,
    )


def make_catalog_resolved_event(
    raw_text: str = "Lightning Bolt",
    quantity: int = 1,
    card: dict | None = None,
    tenant_id: str | None = None,
    user_id: str = "test-user",
) -> EventEnvelope:
    """Create a catalog resolved event for testing.

    Args:
        raw_text: Original raw text
        quantity: Quantity of cards
        card: Resolved card data (uses default if not provided)
        tenant_id: Tenant ID
        user_id: User ID

    Returns:
        EventEnvelope for evt.catalog.resolved.v1
    """
    default_card = {
        "catalog_card_id": str(uuid.uuid4()),
        "name": raw_text,
        "set_code": "test",
        "set_name": "Test Set",
        "collector_number": "1",
        "tcg": "mtg",
        "rarity": "common",
        "image_uri": "https://example.com/card.jpg",
    }

    return make_event_envelope(
        "evt.catalog.resolved.v1",
        {
            "batch_id": str(uuid.uuid4()),
            "item_index": 0,
            "raw_text": raw_text,
            "quantity": quantity,
            "card": card or default_card,
            "resolved_at": datetime.now(UTC).isoformat(),
        },
        tenant_id=tenant_id,
        user_id=user_id,
    )
