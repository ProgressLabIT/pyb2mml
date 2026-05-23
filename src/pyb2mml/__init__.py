"""pyb2mml — Pydantic v2 models for the ISA-95 manufacturing operations standard.

The public surface re-exports every modeled class so user code can write::

    from pyb2mml import MaterialDefinition, MaterialLot, OperationsSchedule

Field aliases for B2MML-conformant JSON round-trip are configured globally
in :mod:`pyb2mml.base` — no per-field decoration is needed.

Sub-packages by ISA-95 domain:

    pyb2mml.personnel        — PersonnelClass, Person, properties
    pyb2mml.equipment        — EquipmentClass, Equipment, properties
    pyb2mml.physical_asset   — PhysicalAssetClass, PhysicalAsset, properties
    pyb2mml.material         — MaterialClass, MaterialDefinition, MaterialLot
    pyb2mml.process_segment  — ProcessSegment + segment specifications
    pyb2mml.operations       — Definition, Capability, Schedule, Performance
    pyb2mml.work             — WorkMaster, WorkDirective, schedules, alerts

Cross-cutting:

    pyb2mml.base             — B2mmlBaseModel + alias generator
    pyb2mml.identity         — Identifiable, Versioned, Property, ISA95Entity
    pyb2mml.primitives       — Quantity, TimeRange, ValueType
    pyb2mml.enums            — HierarchyScope, OperationsType, …

See ``docs/`` for the narrative overview of the model and its rationale.
"""

from __future__ import annotations

from pyb2mml.base import B2mmlBaseModel, to_b2mml_pascal
from pyb2mml.enums import (
    AssemblyRelationship,
    AssemblyType,
    DependencyType,
    EquipmentLevel,
    EquipmentUse,
    HierarchyScope,
    MaterialLotStatus,
    MaterialUse,
    OperationsType,
    PersonnelUse,
    PhysicalAssetUse,
    RequestState,
    ResponseState,
    ScheduleState,
)
from pyb2mml.equipment import (
    Equipment,
    EquipmentAssetMapping,
    EquipmentClass,
    EquipmentClassProperty,
    EquipmentProperty,
)
from pyb2mml.identity import (
    Effective,
    HierarchyScoped,
    ISA95Entity,
    Identifiable,
    Property,
    Versioned,
)
from pyb2mml.material import (
    MaterialClass,
    MaterialClassProperty,
    MaterialDefinition,
    MaterialDefinitionProperty,
    MaterialLot,
    MaterialLotProperty,
    MaterialSubLot,
)
from pyb2mml.operations import (
    EquipmentActual,
    EquipmentRequirement,
    MaterialActual,
    MaterialRequirement,
    OpEquipmentCapability,
    OpEquipmentSpecification,
    OpMaterialCapability,
    OpMaterialSpecification,
    OpPersonnelCapability,
    OpPersonnelSpecification,
    OpPhysicalAssetCapability,
    OpPhysicalAssetSpecification,
    OperationsCapability,
    OperationsDefinition,
    OperationsMaterialBill,
    OperationsMaterialBillItem,
    OperationsPerformance,
    OperationsRequest,
    OperationsResponse,
    OperationsSchedule,
    OperationsSegment,
    PersonnelActual,
    PersonnelRequirement,
    PhysicalAssetActual,
    PhysicalAssetRequirement,
    SegmentRequirement,
    SegmentResponse,
)
from pyb2mml.personnel import (
    Person,
    PersonProperty,
    PersonnelClass,
    PersonnelClassProperty,
)
from pyb2mml.physical_asset import (
    PhysicalAsset,
    PhysicalAssetClass,
    PhysicalAssetClassProperty,
    PhysicalAssetProperty,
)
from pyb2mml.primitives import Quantity, TestSpecificationReference, TimeRange, ValueType
from pyb2mml.process_segment import (
    EquipmentSegmentSpecification,
    EquipmentSegmentSpecificationProperty,
    MaterialSegmentSpecification,
    MaterialSegmentSpecificationProperty,
    PersonnelSegmentSpecification,
    PersonnelSegmentSpecificationProperty,
    PhysicalAssetSegmentSpecification,
    PhysicalAssetSegmentSpecificationProperty,
    ProcessSegment,
    ProcessSegmentDependency,
    ProcessSegmentParameter,
)
from pyb2mml.work import (
    JobOrder,
    WorkAlert,
    WorkAlertDefinition,
    WorkCalendar,
    WorkCalendarDefinition,
    WorkCalendarEntry,
    WorkCapability,
    WorkDirective,
    WorkMaster,
    WorkPerformance,
    WorkRequest,
    WorkResponse,
    WorkSchedule,
)

__version__ = "0.2.0"

__all__ = [
    # base
    "B2mmlBaseModel",
    "to_b2mml_pascal",
    # identity
    "Effective",
    "HierarchyScoped",
    "ISA95Entity",
    "Identifiable",
    "Property",
    "Versioned",
    # primitives
    "Quantity",
    "TestSpecificationReference",
    "TimeRange",
    "ValueType",
    # enums
    "AssemblyRelationship",
    "AssemblyType",
    "DependencyType",
    "EquipmentLevel",
    "EquipmentUse",
    "HierarchyScope",
    "MaterialLotStatus",
    "MaterialUse",
    "OperationsType",
    "PersonnelUse",
    "PhysicalAssetUse",
    "RequestState",
    "ResponseState",
    "ScheduleState",
    # personnel
    "Person",
    "PersonProperty",
    "PersonnelClass",
    "PersonnelClassProperty",
    # equipment
    "Equipment",
    "EquipmentAssetMapping",
    "EquipmentClass",
    "EquipmentClassProperty",
    "EquipmentProperty",
    # physical asset
    "PhysicalAsset",
    "PhysicalAssetClass",
    "PhysicalAssetClassProperty",
    "PhysicalAssetProperty",
    # material
    "MaterialClass",
    "MaterialClassProperty",
    "MaterialDefinition",
    "MaterialDefinitionProperty",
    "MaterialLot",
    "MaterialLotProperty",
    "MaterialSubLot",
    # process segment
    "EquipmentSegmentSpecification",
    "EquipmentSegmentSpecificationProperty",
    "MaterialSegmentSpecification",
    "MaterialSegmentSpecificationProperty",
    "PersonnelSegmentSpecification",
    "PersonnelSegmentSpecificationProperty",
    "PhysicalAssetSegmentSpecification",
    "PhysicalAssetSegmentSpecificationProperty",
    "ProcessSegment",
    "ProcessSegmentDependency",
    "ProcessSegmentParameter",
    # operations
    "EquipmentActual",
    "EquipmentRequirement",
    "MaterialActual",
    "MaterialRequirement",
    "OpEquipmentCapability",
    "OpEquipmentSpecification",
    "OpMaterialCapability",
    "OpMaterialSpecification",
    "OpPersonnelCapability",
    "OpPersonnelSpecification",
    "OpPhysicalAssetCapability",
    "OpPhysicalAssetSpecification",
    "OperationsCapability",
    "OperationsDefinition",
    "OperationsMaterialBill",
    "OperationsMaterialBillItem",
    "OperationsPerformance",
    "OperationsRequest",
    "OperationsResponse",
    "OperationsSchedule",
    "OperationsSegment",
    "PersonnelActual",
    "PersonnelRequirement",
    "PhysicalAssetActual",
    "PhysicalAssetRequirement",
    "SegmentRequirement",
    "SegmentResponse",
    # work
    "JobOrder",
    "WorkAlert",
    "WorkAlertDefinition",
    "WorkCalendar",
    "WorkCalendarDefinition",
    "WorkCalendarEntry",
    "WorkCapability",
    "WorkDirective",
    "WorkMaster",
    "WorkPerformance",
    "WorkRequest",
    "WorkResponse",
    "WorkSchedule",
    # metadata
    "__version__",
]
