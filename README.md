# ⚠️ Archivo educativo — no usar en producción

Este repositorio se publica **tal como quedó**, como parte de la colección
[«Cómo NO usar la IA»](https://github.com/como-no-usar-la-ia): un museo de
anti-patrones sobre lo que ocurre cuando un sistema grande queda en manos de
agentes de IA sin los controles adecuados.

- **No lo uses en producción.** Credenciales, hosts y datos personales fueron
  reemplazados por placeholders, así que lo más probable es que no funcione.
- **Sin soporte ni mantenimiento.** Las ramas y el historial se conservan a propósito.
- Licencia: [AGPL-3.0](LICENSE). Las marcas y los materiales de terceros
  pertenecen a sus dueños.

---

# mtcg-common-tests

Shared test fixtures and utilities for MTCG microservices.

## Installation

```bash
cd packages/mtcg-common-tests
pip install -e ".[dev]"
```

## Usage

### Card Data Builders

```python
from mtcg_common_tests import sample_scryfall_card, make_sample_card, CardBuilder

# Get default sample card
card = sample_scryfall_card()

# Create card with custom name
card = make_sample_card(name="Counterspell", set_code="mma", colors=["U"])

# Use builder pattern
card = (CardBuilder()
        .named("Dark Ritual")
        .from_set("uma")
        .with_rarity("uncommon")
        .with_colors(["B"])
        .with_mana_cost("{B}")
        .build())
```

### Event Envelope Builders

```python
from mtcg_common_tests import (
    make_event_envelope,
    make_ingest_accepted_event,
    make_catalog_resolved_event,
)

# Custom event
event = make_event_envelope(
    "evt.test.v1",
    {"test": "data"},
    tenant_id="tenant-123"
)

# Predefined events
ingest_event = make_ingest_accepted_event(raw_text="Lightning Bolt", quantity=4)
resolved_event = make_catalog_resolved_event(raw_text="Lightning Bolt", quantity=4)
```

### Test UUIDs

```python
from mtcg_common_tests import test_uuid, test_tenant_id

# Get deterministic test UUIDs
uid = test_uuid()
tenant_id = test_tenant_id()
```
