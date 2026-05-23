"""Lightweight value types shared across the ISA-95 model.

These are deliberately small. ISA-95's full Quantity / Measure types
carry many attributes (currency, language, list-agency, …) that are
rarely set in practice and complicate the API. The shapes here cover
the 95% case; users with stricter needs can subclass.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import Field

from pyb2mml.base import B2mmlBaseModel


#: Conventional ``ValueType`` strings used by B2MML / ISA-95 properties.
#: Open type ``str`` is also accepted for vendor extensions.
ValueType = Literal[
    "string",
    "decimal",
    "integer",
    "boolean",
    "dateTime",
    "date",
    "duration",
    "anyURI",
    "Other",
]


class Quantity(B2mmlBaseModel):
    """A numeric value with an optional unit of measure.

    B2MML's underlying ``QuantityType`` carries a richer attribute set
    (currency code, list-agency, language); use :class:`pydantic.BaseModel`
    subclasses if you need it. This shape is enough for production code.
    """

    quantity_string: Decimal = Field(description="The numeric value as a decimal.")
    unit_of_measure: str | None = Field(default=None, description="UOM symbol, e.g. 'kg', 'L', 'each'.")
    data_type: ValueType | str = Field(default="decimal", description="ValueType label.")


class TimeRange(B2mmlBaseModel):
    """An (optional) start/end pair. Convenience aggregate, not a B2MML type itself."""

    start: datetime | None = None
    end: datetime | None = None


class TestSpecificationReference(B2mmlBaseModel):
    """A pointer from an entity (class or instance) to a test specification.

    Used widely: ``PersonnelClass.test_specification_id``,
    ``MaterialDefinition.test_specification_id``, etc. Modeled here as a
    structured ref so callers can extend with revision/timestamp metadata.
    For a bare string ID, use ``str`` directly on the parent field.
    """

    id: str
    version: str | None = None
