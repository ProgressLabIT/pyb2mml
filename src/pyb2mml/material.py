"""ISA-95 Material model.

ISA-95.00.02 §7 defines four material objects organized in a three-level
hierarchy plus their property definitions:

    MaterialClass        — a family of materials with shared properties
                           (e.g. "Solvent", "Active Ingredient").
    MaterialDefinition   — a specific material specification within a
                           class (e.g. "Solvent A: ethanol 96%").
    MaterialLot          — a discrete physical quantity of a material
                           definition produced or received at a point
                           in time (carries traceability identity).
    MaterialSubLot       — a sub-quantity of a lot that has been
                           separated for tracking (e.g. moved to a
                           specific storage bin).

Each level has a matching Property type; instance-level properties
reference the class-level definition via ``*_property_id``.

Materials may also form *assemblies* — a structured grouping of
sub-materials (kit, BOM, pallet). The ``assembly_*`` fields capture this.
"""

from __future__ import annotations

from pyb2mml.enums import AssemblyRelationship, AssemblyType, MaterialLotStatus
from pyb2mml.identity import ISA95Entity, Identifiable, Property
from pyb2mml.primitives import Quantity


class MaterialClassProperty(Property):
    """Property defined at the :class:`MaterialClass` level."""


class MaterialDefinitionProperty(Property):
    """Property defined at the :class:`MaterialDefinition` level.

    Links to a :class:`MaterialClassProperty` if the definition refines
    a class-level property.
    """

    material_class_property_id: str | None = None


class MaterialLotProperty(Property):
    """Property value attached to a specific :class:`MaterialLot`."""

    material_definition_property_id: str | None = None


class MaterialSubLot(Identifiable):
    """A sub-portion of a :class:`MaterialLot` separated for tracking
    (storage relocation, sampling, partial issue).

    Sub-lots can nest recursively (a sub-lot can have its own sub-lots),
    which is how lot splits across multiple locations are represented.
    """

    quantity: Quantity | None = None
    storage_location: str | None = None
    status: MaterialLotStatus | str | None = None
    material_sub_lot: list["MaterialSubLot"] = []


class MaterialClass(ISA95Entity):
    """A family of materials sharing properties (ISA-95.00.02 §7.2)."""

    material_class_base_id: str | None = None
    material_class_property: list[MaterialClassProperty] = []
    assembly_type: AssemblyType | None = None
    assembly_relationship: AssemblyRelationship | None = None
    test_specification_id: list[str] = []


class MaterialDefinition(ISA95Entity):
    """A specific material specification (ISA-95.00.02 §7.3).

    Examples: "Ethanol 96%", "Stainless steel sheet 304, 2mm",
    "Active ingredient X". A ``MaterialDefinition`` is the *what*; a
    :class:`MaterialLot` is a specific instance produced or received.
    """

    material_class_id: list[str] = []
    material_definition_property: list[MaterialDefinitionProperty] = []

    assembly_definition: list["MaterialDefinition"] = []
    """Sub-definitions forming an assembly (e.g. a kit specification)."""

    assembly_type: AssemblyType | None = None
    assembly_relationship: AssemblyRelationship | None = None
    material_lot_source_id: list[str] = []
    test_specification_id: list[str] = []


class MaterialLot(ISA95Entity):
    """A discrete physical quantity of a material (ISA-95.00.02 §7.4).

    Carries the traceability identity (lot number, expiry, etc.) used
    by QA, recalls, and genealogy in regulated industries.
    """

    material_definition_id: str | None = None
    quantity: Quantity | None = None
    status: MaterialLotStatus | str | None = None
    disposition: str | None = None
    storage_location: str | None = None

    material_lot_property: list[MaterialLotProperty] = []
    material_sub_lot: list[MaterialSubLot] = []

    assembly_lot: list[str] = []
    """IDs of constituent lots that form this assembled lot."""

    assembly_sub_lot: list[str] = []
    """IDs of constituent sub-lots that form this assembled lot."""

    assembly_type: AssemblyType | None = None
    assembly_relationship: AssemblyRelationship | None = None
    test_specification_id: list[str] = []
