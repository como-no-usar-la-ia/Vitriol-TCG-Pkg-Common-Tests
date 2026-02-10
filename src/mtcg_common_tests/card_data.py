"""Shared test card data for MTCG microservices.

This module provides reusable card data fixtures to eliminate "magic values"
like "Lightning Bolt" that are duplicated across test suites.
"""

import uuid
from datetime import date
from typing import Any


def sample_scryfall_card(**overrides: Any) -> dict:
    """Sample Scryfall API response for a card.

    This provides a realistic card fixture that can be customized
    with overrides to avoid hardcoded values in tests.

    Args:
        **overrides: Fields to override in the default card data

    Returns:
        Dictionary representing a Scryfall card response

    Example:
        # Get default card
        card = sample_scryfall_card()

        # Customize specific fields
        card = sample_scryfall_card(name="Dark Ritual", set_name="Ultimate Mastery")
    """
    default_card = {
        "id": str(uuid.uuid4()),
        "oracle_id": str(uuid.uuid4()),
        "name": "Lightning Bolt",
        "set": "m10",
        "set_name": "Magic 2010",
        "collector_number": "146",
        "rarity": "common",
        "type_line": "Instant",
        "oracle_text": "Lightning Bolt deals 3 damage to any target.",
        "mana_cost": "{R}",
        "cmc": 1.0,
        "colors": ["R"],
        "color_identity": ["R"],
        "keywords": [],
        "layout": "normal",
        "released_at": "2009-07-17",
        "reprint": False,
        "digital": False,
        "image_uris": {
            "small": "https://example.com/small.jpg",
            "normal": "https://example.com/normal.jpg",
            "large": "https://example.com/large.jpg",
        },
        "prices": {"usd": "1.50"},
        "artist": "Christopher Moeller",
    }
    default_card.update(overrides)
    return default_card


def sample_double_faced_card(**overrides: Any) -> dict:
    """Sample Scryfall API response for a double-faced card.

    Args:
        **overrides: Fields to override in the default card data

    Returns:
        Dictionary representing a double-faced Scryfall card
    """
    default_card = {
        "id": str(uuid.uuid4()),
        "oracle_id": str(uuid.uuid4()),
        "name": "Delver of Secrets // Insectile Aberration",
        "set": "isd",
        "set_name": "Innistrad",
        "collector_number": "51",
        "rarity": "common",
        "layout": "transform",
        "cmc": 1.0,
        "colors": ["U"],
        "color_identity": ["U"],
        "keywords": ["Transform"],
        "released_at": "2011-09-30",
        "reprint": False,
        "digital": False,
        "card_faces": [
            {
                "name": "Delver of Secrets",
                "type_line": "Creature — Human Wizard",
                "oracle_text": "At the beginning of your upkeep, look at the top card of your library. You may reveal that card. If an instant or sorcery card is revealed this way, transform Delver of Secrets.",
                "mana_cost": "{U}",
                "oracle_id": str(uuid.uuid4()),
                "image_uris": {
                    "small": "https://example.com/delver_small.jpg",
                    "normal": "https://example.com/delver_normal.jpg",
                    "large": "https://example.com/delver_large.jpg",
                },
            },
            {
                "name": "Insectile Aberration",
                "type_line": "Creature — Human Insect",
                "oracle_text": "Flying",
                "mana_cost": "",
                "oracle_id": str(uuid.uuid4()),
                "image_uris": {
                    "small": "https://example.com/aberration_small.jpg",
                    "normal": "https://example.com/aberration_normal.jpg",
                    "large": "https://example.com/aberration_large.jpg",
                },
            },
        ],
    }
    default_card.update(overrides)
    return default_card


def make_sample_card(
    name: str = "Test Card",
    set_code: str = "test",
    rarity: str = "common",
    colors: list[str] | None = None,
    **kwargs: Any,
) -> dict:
    """Create a sample card with custom parameters.

    This is a convenience function for creating cards with specific
    attributes without needing to remember the full Scryfall schema.

    Args:
        name: Card name
        set_code: Set code (e.g., "m10", "neo")
        rarity: Card rarity (common, uncommon, rare, mythic)
        colors: List of colors (W, U, B, R, G, C)
        **kwargs: Additional Scryfall fields to override

    Returns:
        Dictionary representing a Scryfall card
    """
    return sample_scryfall_card(
        name=name,
        set=set_code,
        set_name=set_code.upper(),
        rarity=rarity,
        colors=colors or [],
        color_identity=colors or [],
        **kwargs,
    )


class CardBuilder:
    """Builder for creating test card data.

    Provides a fluent interface for building test cards with
    various attributes.

    Example:
        card = (CardBuilder()
                .named("Counterspell")
                .from_set("mma")
                .with_rarity("uncommon")
                .with_colors(["U"])
                .with_type("Instant")
                .build())
    """

    def __init__(self) -> None:
        """Initialize builder with defaults."""
        self._data: dict[str, Any] = {
            "id": str(uuid.uuid4()),
            "oracle_id": str(uuid.uuid4()),
            "layout": "normal",
            "released_at": "2020-01-01",
            "reprint": False,
            "digital": False,
        }

    def named(self, name: str) -> "CardBuilder":
        """Set card name."""
        self._data["name"] = name
        return self

    def from_set(self, set_code: str, set_name: str | None = None) -> "CardBuilder":
        """Set set information."""
        self._data["set"] = set_code
        self._data["set_name"] = set_name or set_code.upper()
        self._data["collector_number"] = "1"
        return self

    def with_rarity(self, rarity: str) -> "CardBuilder":
        """Set card rarity."""
        self._data["rarity"] = rarity
        return self

    def with_colors(self, colors: list[str]) -> "CardBuilder":
        """Set card colors."""
        self._data["colors"] = colors
        self._data["color_identity"] = colors
        return self

    def with_type(self, type_line: str) -> "CardBuilder":
        """Set type line."""
        self._data["type_line"] = type_line
        return self

    def with_text(self, oracle_text: str) -> "CardBuilder":
        """Set oracle text."""
        self._data["oracle_text"] = oracle_text
        return self

    def with_mana_cost(self, mana_cost: str, cmc: float | None = None) -> "CardBuilder":
        """Set mana cost."""
        self._data["mana_cost"] = mana_cost
        self._data["cmc"] = cmc if cmc is not None else len(mana_cost.replace("{", "").replace("}", ""))
        return self

    def double_faced(self) -> "CardBuilder":
        """Make card double-faced."""
        self._data["layout"] = "transform"
        self._data["keywords"] = ["Transform"]
        return self

    def build(self) -> dict:
        """Build the card dictionary.

        Returns:
            Complete card data dictionary
        """
        # Fill in required fields if not set
        if "name" not in self._data:
            self._data["name"] = "Test Card"
        if "set" not in self._data:
            self._data["set"] = "test"
        if "rarity" not in self._data:
            self._data["rarity"] = "common"
        if "colors" not in self._data:
            self._data["colors"] = []
        if "color_identity" not in self._data:
            self._data["color_identity"] = []

        return dict(self._data)
