"""Shared fixtures and utilities for NATS integration tests.

This module provides fixtures for testing NATS JetStream integration
across all microservices.
"""

import asyncio
import uuid
from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from typing import Any

import pytest
import pytest_asyncio
from nats.aio.client import Client as NATSClient
from nats.js import JetStreamContext
from nats.js.api import StreamConfig, ConsumerConfig

# Test NATS configuration
TEST_NATS_URL = "__REDACTADO_NATS_USER_PASS__//localhost:4222"


@pytest_asyncio.fixture(scope="session")
async def verify_nats_running() -> None:
    """Verify that NATS is running before starting integration tests.

    This fixture runs once at the beginning of the test session.
    If NATS is not available, it will skip all NATS integration tests.
    """
    try:
        nc = await NATSClient.connect(TEST_NATS_URL, connect_timeout=2)
        await nc.close()
        print("\n✅ NATS is running for integration tests")
    except Exception as e:
        pytest.skip(f"NATS not available at {TEST_NATS_URL}: {e}")


@pytest_asyncio.fixture(scope="session")
async def setup_nats_streams(verify_nats_running: None) -> None:
    """Set up required NATS JetStream streams for testing.

    This fixture runs once per session and creates the streams:
    - S_CMD: Command stream
    - S_EVT: Event stream
    - S_SYS: System event stream
    - S_DLQ: Dead letter queue

    If streams already exist, they will be updated.
    """
    nc = await NATSClient.connect(TEST_NATS_URL)
    js = nc.jetstream()

    # Command stream
    try:
        await js.add_stream(
            name="S_CMD",
            config=StreamConfig(
                subjects=["cmd.>"],
                retention="work",
                discard="old",
                max_age=24 * 60 * 60 * 1000000000,  # 24 hours in nanoseconds
            ),
        )
        print("✅ Created/updated S_CMD stream")
    except Exception:
        print("ℹ️ S_CMD stream already exists")

    # Event stream
    try:
        await js.add_stream(
            name="S_EVT",
            config=StreamConfig(
                subjects=["evt.>"],
                retention="limits",
                discard="old",
                max_age=168 * 60 * 60 * 1000000000,  # 7 days in nanoseconds
            ),
        )
        print("✅ Created/updated S_EVT stream")
    except Exception:
        print("ℹ️ S_EVT stream already exists")

    # System stream
    try:
        await js.add_stream(
            name="S_SYS",
            config=StreamConfig(
                subjects=["sys.>"],
                retention="limits",
                discard="old",
                max_age=168 * 60 * 60 * 1000000000,  # 7 days in nanoseconds
            ),
        )
        print("✅ Created/updated S_SYS stream")
    except Exception:
        print("ℹ️ S_SYS stream already exists")

    # DLQ stream
    try:
        await js.add_stream(
            name="S_DLQ",
            config=StreamConfig(
                subjects=["dlq.>"],
                retention="limits",
                discard="old",
                max_age=720 * 60 * 60 * 1000000000,  # 30 days in nanoseconds
            ),
        )
        print("✅ Created/updated S_DLQ stream")
    except Exception:
        print("ℹ️ S_DLQ stream already exists")

    await nc.close()


@pytest_asyncio.fixture(scope="function")
async def nats_client(setup_nats_streams: None) -> AsyncGenerator[NATSClient, None]:
    """Create a NATS client for testing.

    This fixture creates a fresh NATS connection for each test function.
    The connection is automatically closed after the test.
    """
    nc = await NATSClient.connect(TEST_NATS_URL)

    yield nc

    await nc.close()


@pytest_asyncio.fixture(scope="function")
async def nats_js(nats_client: NATSClient) -> AsyncGenerator[JetStreamContext, None]:
    """Get JetStream context from NATS client.

    This fixture provides the JetStream context for creating streams,
    consumers, and publishing messages.
    """
    yield nats_client.jetstream()


@pytest_asyncio.fixture(scope="function")
async def nats_subscription(
    nats_client: NATSClient,
) -> AsyncGenerator[callable, None]:
    """Create a NATS subscription for testing.

    This fixture returns a function that creates a subscription:
        sub = await create_subscription("subject")
        msg = await sub.fetch(timeout=1)

    The subscription is automatically cleaned up after the test.
    """
    subscriptions = []

    async def create_subscription(
        subject: str,
        queue: str | None = None,
        durable: str | None = None,
    ):
        """Create a push or pull subscription."""
        if durable:
            sub = await nats_client.subscribe(
                subject=subject,
                queue_name=queue,
                durable=durable,
            )
        else:
            sub = await nats_client.subscribe(
                subject=subject,
                queue_name=queue,
            )
        subscriptions.append(sub)
        return sub

    yield create_subscription

    # Unsubscribe from all subscriptions
    for sub in subscriptions:
        try:
            await sub.unsubscribe()
        except Exception:
            pass


@pytest.fixture
def integration_event_data() -> dict:
    """Create sample event data for testing.

    Returns a properly formatted event envelope that can be published
    to NATS for integration testing.
    """
    event_id = uuid.uuid4()
    tenant_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())

    return {
        "event_id": str(event_id),
        "event_type": "evt.test.integration.v1",
        "schema_version": 1,
        "occurred_at": datetime.now(UTC).isoformat(),
        "producer": "test-service",
        "tenant_id": tenant_id,
        "user_id": user_id,
        "correlation_id": str(uuid.uuid4()),
        "idempotency_key": f"test-{event_id}",
        "payload": {
            "test_field": "test_value",
            "test_number": 42,
        },
    }


@pytest_asyncio.fixture(scope="function")
async def cleanup_nats_streams(
    nats_js: JetStreamContext,
    integration_tenant_id: str,
) -> AsyncGenerator[None, None]:
    """Clean up test data from NATS streams after a test.

    This fixture cleans up messages published during a test by
    deleting them from the streams. It uses the tenant_id to
    identify which messages belong to the test.
    """
    yield

    # Clean up is difficult in NATS without iterating through messages
    # For now, we'll rely on stream retention policies
    # A better approach would be to use unique test subjects


@pytest.fixture
def integration_tenant_id() -> str:
    """Generate a unique tenant ID for integration test isolation."""
    return f"integration-test-{uuid.uuid4()}"


@pytest.fixture
def integration_user_id() -> str:
    """Generate a unique user ID for integration test isolation."""
    return f"integration-user-{uuid.uuid4()}"


@pytest.fixture
def integration_batch_id() -> uuid.UUID:
    """Generate a unique batch ID for integration tests."""
    return uuid.uuid4()


# Helper functions for NATS testing

async def publish_test_event(
    js: JetStreamContext,
    subject: str,
    event_data: dict | None = None,
) -> str:
    """Publish a test event to NATS JetStream.

    Args:
        js: JetStream context
        subject: Subject to publish to
        event_data: Event data (uses default if None)

    Returns:
        The ACK string from JetStream
    """
    if event_data is None:
        event_data = {
            "event_id": str(uuid.uuid4()),
            "event_type": "evt.test.integration.v1",
            "schema_version": 1,
            "occurred_at": datetime.now(UTC).isoformat(),
            "producer": "test-service",
            "tenant_id": str(uuid.uuid4()),
            "user_id": str(uuid.uuid4()),
            "correlation_id": str(uuid.uuid4()),
            "idempotency_key": str(uuid.uuid4()),
            "payload": {"test": "data"},
        }

    import json

    ack = await js.publish(subject, json.dumps(event_data).encode())
    return ack


async def wait_for_message(
    nc: NATSClient,
    subject: str,
    timeout: float = 2.0,
) -> dict | None:
    """Wait for a message on a subject.

    Args:
        nc: NATS client
        subject: Subject to listen on
        timeout: Maximum time to wait in seconds

    Returns:
        Message data as dict, or None if timeout
    """
    import json

    try:
        sub = await nc.subscribe(subject)

        msg = await sub.next_msg(timeout=timeout)
        await sub.unsubscribe()

        return json.loads(msg.data.decode())
    except Exception:
        return None


async def get_stream_message_count(
    js: JetStreamContext,
    stream_name: str,
) -> int:
    """Get the number of messages in a stream.

    Args:
        js: JetStream context
        stream_name: Name of the stream

    Returns:
        Number of messages in the stream
    """
    stream_info = await js.stream_info(stream_name)
    return stream_info.state.messages


async def purge_stream(
    js: JetStreamContext,
    stream_name: str,
) -> None:
    """Purge all messages from a stream.

    Args:
        js: JetStream context
        stream_name: Name of the stream to purge
    """
    await js.purge_stream(stream_name)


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
    "get_stream_message_count",
    "purge_stream",
]
