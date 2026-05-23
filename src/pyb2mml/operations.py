"""ISA-95 Operations Management Information (Part 4).

The Operations family generalises the older Part 3 *Production* family so
the same shape covers all four MOM activity domains: Production,
Maintenance, Quality, Inventory.

Four parallel object families describe the lifecycle:

    OperationsDefinition   — *what* an operation is. The recipe-aware
                             counterpart of ProcessSegment: ties resource
                             specifications to a specific product/output.
    OperationsCapability   — *what could be done*. Currently-available
                             personnel, equipment, material, physical
                             asset, ready to be committed.
    OperationsSchedule     — *what is planned*. Requests assigned to
                             time slots and resources.
    OperationsPerformance  — *what happened*. Actual values recorded as
                             the schedule is executed.

Inside Schedule and Performance, the four resource types (personnel,
equipment, material, physical asset) appear again as Requirements
(planned) and Actuals (recorded).

A common pattern:

    OperationsDefinition.operations_segment[*].material_specification
        → OperationsSchedule.operations_request[*].segment_requirement[*]
            .material_requirement
        → OperationsPerformance.operations_response[*].segment_response[*]
            .material_actual
"""

from __future__ import annotations

from datetime import datetime

from pyb2mml.enums import (
    EquipmentUse,
    MaterialUse,
    OperationsType,
    PersonnelUse,
    PhysicalAssetUse,
    RequestState,
    ResponseState,
    ScheduleState,
)
from pyb2mml.identity import ISA95Entity, Identifiable, Property
from pyb2mml.primitives import Quantity


# ==========================================================================
# OperationsDefinition — the recipe-aware "what an operation is"
# ==========================================================================


class OperationsMaterialBillItem(Identifiable):
    """One line item in an :class:`OperationsMaterialBill` (a BOM entry)."""

    material_class_id: str | None = None
    material_definition_id: str | None = None
    quantity: Quantity | None = None
    material_use: MaterialUse | None = None
    assembly: list["OperationsMaterialBillItem"] = []


class OperationsMaterialBill(ISA95Entity):
    """A Bill-of-Materials structure attached to an OperationsDefinition."""

    operations_material_bill_item: list[OperationsMaterialBillItem] = []


# ---- OperationsSegment-side specifications --------------------------------
# These mirror the segment-level specifications in process_segment.py but
# are pinned to a specific operation rather than a recipe-independent
# process step.


class OpPersonnelSpecificationProperty(Property):
    pass


class OpPersonnelSpecification(Identifiable):
    personnel_class_id: str | None = None
    person_id: str | None = None
    quantity: Quantity | None = None
    personnel_use: PersonnelUse | None = None
    op_personnel_specification_property: list[OpPersonnelSpecificationProperty] = []


class OpEquipmentSpecificationProperty(Property):
    pass


class OpEquipmentSpecification(Identifiable):
    equipment_class_id: str | None = None
    equipment_id: str | None = None
    quantity: Quantity | None = None
    equipment_use: EquipmentUse | None = None
    op_equipment_specification_property: list[OpEquipmentSpecificationProperty] = []


class OpMaterialSpecificationProperty(Property):
    pass


class OpMaterialSpecification(Identifiable):
    material_class_id: str | None = None
    material_definition_id: str | None = None
    material_lot_id: str | None = None
    quantity: Quantity | None = None
    material_use: MaterialUse | None = None
    op_material_specification_property: list[OpMaterialSpecificationProperty] = []


class OpPhysicalAssetSpecificationProperty(Property):
    pass


class OpPhysicalAssetSpecification(Identifiable):
    physical_asset_class_id: str | None = None
    physical_asset_id: str | None = None
    quantity: Quantity | None = None
    physical_asset_use: PhysicalAssetUse | None = None
    op_physical_asset_specification_property: list[OpPhysicalAssetSpecificationProperty] = []


class OperationsSegment(Identifiable):
    """A segment within an :class:`OperationsDefinition`.

    Like a :class:`~pyb2mml.process_segment.ProcessSegment` but pinned to
    a specific operation — references a process segment for the
    recipe-independent shape, then adds operation-specific resource specs.
    """

    process_segment_id: str | None = None
    """The recipe-independent process segment this operation segment
    realises (may be null for ad-hoc operation segments)."""

    operations_type: OperationsType | None = None
    duration: str | None = None

    personnel_specification: list[OpPersonnelSpecification] = []
    equipment_specification: list[OpEquipmentSpecification] = []
    material_specification: list[OpMaterialSpecification] = []
    physical_asset_specification: list[OpPhysicalAssetSpecification] = []

    parameter: list[Property] = []


class OperationsDefinition(ISA95Entity):
    """The recipe-aware "what an operation is" (ISA-95.00.04 §7)."""

    operations_type: OperationsType | None = None
    definition_type: str | None = None
    operations_material_bill_id: list[str] = []
    bill_of_materials_id: list[str] = []
    bill_of_resources_id: list[str] = []
    operations_segment: list[OperationsSegment] = []
    operations_definition_pattern_id: str | None = None


# ==========================================================================
# OperationsCapability — currently-available capacity
# ==========================================================================


class OpPersonnelCapability(Identifiable):
    personnel_class_id: str | None = None
    person_id: str | None = None
    quantity: Quantity | None = None
    capability_type: str | None = None
    """One of 'Used', 'Unattainable', 'Available', etc."""


class OpEquipmentCapability(Identifiable):
    equipment_class_id: str | None = None
    equipment_id: str | None = None
    quantity: Quantity | None = None
    capability_type: str | None = None


class OpMaterialCapability(Identifiable):
    material_class_id: str | None = None
    material_definition_id: str | None = None
    material_lot_id: str | None = None
    quantity: Quantity | None = None
    capability_type: str | None = None


class OpPhysicalAssetCapability(Identifiable):
    physical_asset_class_id: str | None = None
    physical_asset_id: str | None = None
    quantity: Quantity | None = None
    capability_type: str | None = None


class OperationsCapability(ISA95Entity):
    """Currently-available resources for operations (ISA-95.00.04 §8)."""

    operations_type: OperationsType | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    capability_type: str | None = None

    personnel_capability: list[OpPersonnelCapability] = []
    equipment_capability: list[OpEquipmentCapability] = []
    material_capability: list[OpMaterialCapability] = []
    physical_asset_capability: list[OpPhysicalAssetCapability] = []


# ==========================================================================
# OperationsSchedule — planned work
# ==========================================================================


class PersonnelRequirement(Identifiable):
    personnel_class_id: str | None = None
    person_id: str | None = None
    quantity: Quantity | None = None
    personnel_use: PersonnelUse | None = None


class EquipmentRequirement(Identifiable):
    equipment_class_id: str | None = None
    equipment_id: str | None = None
    quantity: Quantity | None = None
    equipment_use: EquipmentUse | None = None


class MaterialRequirement(Identifiable):
    material_class_id: str | None = None
    material_definition_id: str | None = None
    material_lot_id: str | None = None
    quantity: Quantity | None = None
    material_use: MaterialUse | None = None


class PhysicalAssetRequirement(Identifiable):
    physical_asset_class_id: str | None = None
    physical_asset_id: str | None = None
    quantity: Quantity | None = None
    physical_asset_use: PhysicalAssetUse | None = None


class SegmentRequirement(Identifiable):
    """Requirements for one segment of a scheduled operation."""

    process_segment_id: str | None = None
    operations_segment_id: str | None = None
    earliest_start_time: datetime | None = None
    latest_end_time: datetime | None = None

    personnel_requirement: list[PersonnelRequirement] = []
    equipment_requirement: list[EquipmentRequirement] = []
    material_requirement: list[MaterialRequirement] = []
    physical_asset_requirement: list[PhysicalAssetRequirement] = []
    parameter: list[Property] = []


class OperationsRequest(Identifiable):
    """A single planned operation inside a schedule."""

    operations_definition_id: str | None = None
    operations_type: OperationsType | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    priority: int | None = None
    request_state: RequestState | None = None
    segment_requirement: list[SegmentRequirement] = []


class OperationsSchedule(ISA95Entity):
    """Planned operations (ISA-95.00.04 §9)."""

    operations_type: OperationsType | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    schedule_state: ScheduleState | None = None
    operations_request: list[OperationsRequest] = []


# ==========================================================================
# OperationsPerformance — what actually happened
# ==========================================================================


class PersonnelActual(Identifiable):
    personnel_class_id: str | None = None
    person_id: str | None = None
    quantity: Quantity | None = None
    personnel_use: PersonnelUse | None = None


class EquipmentActual(Identifiable):
    equipment_class_id: str | None = None
    equipment_id: str | None = None
    quantity: Quantity | None = None
    equipment_use: EquipmentUse | None = None


class MaterialActual(Identifiable):
    material_class_id: str | None = None
    material_definition_id: str | None = None
    material_lot_id: str | None = None
    material_sub_lot_id: str | None = None
    quantity: Quantity | None = None
    material_use: MaterialUse | None = None


class PhysicalAssetActual(Identifiable):
    physical_asset_class_id: str | None = None
    physical_asset_id: str | None = None
    quantity: Quantity | None = None
    physical_asset_use: PhysicalAssetUse | None = None


class SegmentResponse(Identifiable):
    """Recorded actuals for one segment of an executed operation."""

    process_segment_id: str | None = None
    operations_segment_id: str | None = None
    actual_start_time: datetime | None = None
    actual_end_time: datetime | None = None

    personnel_actual: list[PersonnelActual] = []
    equipment_actual: list[EquipmentActual] = []
    material_actual: list[MaterialActual] = []
    physical_asset_actual: list[PhysicalAssetActual] = []
    parameter: list[Property] = []


class OperationsResponse(Identifiable):
    """The performance record for one executed :class:`OperationsRequest`."""

    operations_definition_id: str | None = None
    operations_request_id: str | None = None
    operations_type: OperationsType | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    response_state: ResponseState | None = None
    segment_response: list[SegmentResponse] = []


class OperationsPerformance(ISA95Entity):
    """Recorded actuals for executed operations (ISA-95.00.04 §10)."""

    operations_type: OperationsType | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    operations_response: list[OperationsResponse] = []
