"""MTCG Common Tests - Shared test fixtures for MTCG microservices."""

__version__ = "0.1.0"

from mtcg_common_tests.card_data import (
    sample_scryfall_card,
    sample_double_faced_card,
    make_sample_card,
    CardBuilder,
)
from mtcg_common_tests.fixtures import (
    test_uuid,
    test_tenant_id,
    make_event_envelope,
)
from mtcg_common_tests.nats_helpers import (
    integration_tenant_id,
    integration_user_id,
    integration_batch_id,
    get_stream_message_count,
    purge_stream,
    publish_test_event,
)

__all__ = [
    # Card data
    "sample_scryfall_card",
    "sample_double_faced_card",
    "make_sample_card",
    "CardBuilder",
    # Fixtures
    "test_uuid",
    "test_tenant_id",
    "make_event_envelope",
    # NATS helpers
    "integration_tenant_id",
    "integration_user_id",
    "integration_batch_id",
    "get_stream_message_count",
    "purge_stream",
    "publish_test_event",
]
