"""Shared test fixtures and utilities for MTCG microservices."""

from mtcg_common_tests.nats import (
    cleanup_nats_streams,
    get_stream_message_count,
    integration_batch_id,
    integration_event_data,
    integration_tenant_id,
    integration_user_id,
    nats_client,
    nats_js,
    nats_subscription,
    publish_test_event,
    purge_stream,
    setup_nats_streams,
    verify_nats_running,
    wait_for_message,
)

__all__ = [
    "verify_nats_running",
    "setup_nats_streams",
    "nats_client",
    "nats_js",
    "nats_subscription",
    "integration_event_data",
    "cleanup_nats_streams",
    "integration_tenant_id",
    "integration_user_id",
    "integration_batch_id",
    "publish_test_event",
    "wait_for_message",
    "purge_stream",
    "get_stream_message_count",
]
