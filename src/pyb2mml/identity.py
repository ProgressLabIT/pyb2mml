"""Shared identity, lifecycle, and property bases for ISA-95 entities.

ISA-95 entities repeat the same handful of fields across every domain
(personnel, equipment, material, physical asset, process segment,
operations, work). Instead of declaring those fields on every concrete
class, this module defines them as small reusable bases. Concrete classes
combine them via multiple inheritance — Pydantic v2 merges fields and
configs across BaseModel parents.

The composition:

    Identifiable        id, description
    Versioned           version, published_date
    Effective           effective_start_date, effective_end_date
    HierarchyScoped     hierarchy_scope
    --------------------------------------------------------------
    ISA95Entity         all of the above

Most ISA-95 entities are :class:`ISA95Entity` plus their domain-specific
fields. Where an entity doesn't need lifecycle/effectivity (e.g. a
:class:`Property` value, a quantity), it inherits from a narrower base.

:class:`Property` is the base for every ``*Property`` class in the
library (``MaterialDefinitionProperty``, ``EquipmentProperty``, etc.).
ISA-95's property pattern is recursive: a property can have child
properties, modeled here via the ``sub_properties`` field.
"""

from __future__ import annotations

from datetime import datetime

from pyb2mml.base import B2mmlBaseModel
from pyb2mml.enums import HierarchyScope
from pyb2mml.primitives import Quantity, ValueType


class Identifiable(B2mmlBaseModel):
    """Anything in the ISA-95 model with a stable identifier."""

    id: str
    """Stable identifier. Convention is human-readable, e.g. ``'WIDGET-001'``."""

    description: list[str] = []
    """One or more (optionally multilingual) free-text descriptions."""


class Versioned(B2mmlBaseModel):
    """Mixin for entities with a published version."""

    version: str | None = None
    published_date: datetime | None = None


class Effective(B2mmlBaseModel):
    """Mixin for entities that are valid for a time window."""

    effective_start_date: datetime | None = None
    effective_end_date: datetime | None = None


class HierarchyScoped(B2mmlBaseModel):
    """Mixin for entities placed somewhere in the ISA-95 equipment hierarchy."""

    hierarchy_scope: HierarchyScope | None = None


class ISA95Entity(Identifiable, Versioned, Effective, HierarchyScoped):
    """Combined base for the typical ISA-95 entity.

    Equivalent to ``Identifiable + Versioned + Effective + HierarchyScoped``.
    Most concrete classes (Person, MaterialDefinition, Equipment,
    ProcessSegment, OperationsDefinition, …) extend this.
    """


class Property(Identifiable):
    """ISA-95 Property — a typed, named value attached to a class or instance.

    The same shape is reused for both *class properties* (defined at the
    class level, e.g. ``PersonnelClassProperty``) and *instance properties*
    (a value on a specific instance, e.g. ``PersonProperty``). Per-domain
    subclasses add a reference back to the class-level property so an
    instance value can be linked to its definition.
    """

    value: str | Quantity | None = None
    """Either a free-form string (with optional ``value_type``) or a
    :class:`~pyb2mml.primitives.Quantity` for numeric+UOM values."""

    property_type: ValueType | str | None = None
    """Conventional ValueType label (``'decimal'``, ``'string'``, …).
    Open type so vendor-specific values pass through unchanged."""

    sub_properties: list["Property"] = []
    """Nested properties. ISA-95's property pattern is recursive."""


# Pydantic v2 resolves the ``"Property"`` forward ref automatically on
# first validation; no explicit ``model_rebuild()`` needed here.
