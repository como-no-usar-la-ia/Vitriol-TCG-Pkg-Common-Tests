"""NATS helper functions for integration tests.

This module provides reusable helper functions for NATS JetStream
integration testing across MTCG microservices.
"""

import json
import uuid
from typing import Any

from nats.js import JetStreamContext


async def get_stream_message_count(js: JetStreamContext, stream_name: str) -> int:
    """Get the number of messages in a NATS stream.

    Args:
        js: JetStream context
        stream_name: Name of the stream (e.g., "S_EVT", "S_CMD")

    Returns:
        Number of messages in the stream
    """
    try:
        stream_info = await js.stream_info(stream_name)
        return stream_info.state.messages
    except Exception:
        return 0


async def purge_stream(js: JetStreamContext, stream_name: str) -> None:
    """Purge all messages from a NATS stream.

    Args:
        js: JetStream context
        stream_name: Name of the stream to purge
    """
    try:
        await js.stream_info(stream_name)  # Verify stream exists
        await js.purge_stream(stream_name)
    except Exception:
        pass  # Stream may not exist


async def publish_test_event(
    js: JetStreamContext,
    subject: str,
    event: dict[str, Any],
) -> Any:
    """Publish a test event to NATS JetStream.

    Args:
        js: JetStream context
        subject: Subject to publish to (e.g., "evt.catalog.resolved.v1")
        event: Event data to publish

    Returns:
        ACK from NATS
    """
    return await js.publish(subject, json.dumps(event).encode())


def integration_tenant_id() -> uuid.UUID:
    """Generate a deterministic integration test tenant ID.

    Returns:
        A UUID for integration tests
    """
    return uuid.uuid4()


def integration_user_id() -> str:
    """Generate a deterministic integration test user ID.

    Returns:
        A unique user ID string for integration tests
    """
    return f"integration-user-{uuid.uuid4()}"


def integration_batch_id() -> uuid.UUID:
    """Generate a deterministic integration test batch ID.

    Returns:
        A UUID for integration test batches
    """
    return uuid.uuid4()
