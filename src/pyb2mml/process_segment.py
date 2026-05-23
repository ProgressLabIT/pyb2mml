"""ISA-95 Process Segment model.

A *process segment* (ISA-95.00.02 §8 / ISA-95.00.04 §6) is a building
block of a manufacturing process: a logical chunk of work that consumes
some resources and produces some result. Process segments are the
*recipe-independent* description of capability — they say "we can do
heating in unit U-101 with these resource requirements" without committing
to which product is being made.

A segment specifies what *kinds* of resources are required (not specific
instances) via four parallel specification objects:

    PersonnelSegmentSpecification
    EquipmentSegmentSpecification
    MaterialSegmentSpecification
    PhysicalAssetSegmentSpecification

Segments may depend on each other (segment B can start only after A
completes) via :class:`ProcessSegmentDependency`.

For the *operation-specific* version of these requirements (e.g. "make
50 batches of product X using process segment seg-heat"), see
:mod:`pyb2mml.operations` and the OperationsSegment family.
"""

from __future__ import annotations

from pyb2mml.enums import DependencyType, EquipmentUse, MaterialUse, OperationsType, PersonnelUse, PhysicalAssetUse
from pyb2mml.identity import ISA95Entity, Identifiable, Property
from pyb2mml.primitives import Quantity


# ---- Segment-level resource specifications ---------------------------------
# These describe required *kinds* of resources, not specific instances.
# Each has a matching Property class for resource-specific attribute specs.


class PersonnelSegmentSpecificationProperty(Property):
    pass


class PersonnelSegmentSpecification(Identifiable):
    personnel_class_id: str | None = None
    person_id: str | None = None
    quantity: Quantity | None = None
    personnel_use: PersonnelUse | None = None
    personnel_segment_specification_property: list[PersonnelSegmentSpecificationProperty] = []


class EquipmentSegmentSpecificationProperty(Property):
    pass


class EquipmentSegmentSpecification(Identifiable):
    equipment_class_id: str | None = None
    equipment_id: str | None = None
    quantity: Quantity | None = None
    equipment_use: EquipmentUse | None = None
    equipment_segment_specification_property: list[EquipmentSegmentSpecificationProperty] = []


class MaterialSegmentSpecificationProperty(Property):
    pass


class MaterialSegmentSpecification(Identifiable):
    material_class_id: str | None = None
    material_definition_id: str | None = None
    material_lot_id: str | None = None
    material_sub_lot_id: str | None = None
    quantity: Quantity | None = None
    material_use: MaterialUse | None = None
    assembly_relationship: str | None = None
    material_segment_specification_property: list[MaterialSegmentSpecificationProperty] = []


class PhysicalAssetSegmentSpecificationProperty(Property):
    pass


class PhysicalAssetSegmentSpecification(Identifiable):
    physical_asset_class_id: str | None = None
    physical_asset_id: str | None = None
    quantity: Quantity | None = None
    physical_asset_use: PhysicalAssetUse | None = None
    physical_asset_segment_specification_property: list[
        PhysicalAssetSegmentSpecificationProperty
    ] = []


# ---- Segment metadata ------------------------------------------------------


class ProcessSegmentParameter(Property):
    """A free parameter of the process segment (setpoint, dwell time, etc.)."""


class ProcessSegmentDependency(Identifiable):
    """Temporal/causal relationship between two process segments."""

    dependency_type: DependencyType | None = None
    dependent_process_segment_id: str | None = None
    factor: str | None = None
    """Free-form ordering / timing factor, e.g. 'Finish-to-Start'."""


# ---- ProcessSegment --------------------------------------------------------


class ProcessSegment(ISA95Entity):
    """A logical chunk of manufacturing work (ISA-95.00.02 §8 / .04 §6).

    A process segment defines *what* can be done — required resources,
    parameters, dependencies — without committing to a specific product
    or schedule.
    """

    operations_type: OperationsType | None = None
    definition_type: str | None = None

    personnel_segment_specification: list[PersonnelSegmentSpecification] = []
    equipment_segment_specification: list[EquipmentSegmentSpecification] = []
    material_segment_specification: list[MaterialSegmentSpecification] = []
    physical_asset_segment_specification: list[PhysicalAssetSegmentSpecification] = []

    process_segment_parameter: list[ProcessSegmentParameter] = []

    dependent_process_segment_id: list[str] = []
    """Segments this one depends on (shorthand for simple DAGs)."""

    segment_dependency: list[ProcessSegmentDependency] = []
    """Rich segment-to-segment dependency records."""

    process_segment_child: list[str] = []
    """Sub-segments. Process segments form a containment tree."""

    process_segment_pattern_id: str | None = None
