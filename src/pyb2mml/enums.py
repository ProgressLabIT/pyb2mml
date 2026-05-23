"""Shared enumerations from ISA-95 / B2MML.

Values match B2MML's PascalCase spelling so JSON round-trip with
SAP DM / Plex / Proficy works without translation.
"""

from __future__ import annotations

from enum import Enum


class HierarchyScope(str, Enum):
    """Where in the ISA-95 equipment hierarchy an entity sits.

    ISA-95.00.01 §5 defines this hierarchy. Each level is *contained by*
    the level above it.
    """

    Enterprise = "Enterprise"
    Site = "Site"
    Area = "Area"
    ProcessCell = "ProcessCell"
    Unit = "Unit"
    ProductionLine = "ProductionLine"
    WorkCell = "WorkCell"
    ProductionUnit = "ProductionUnit"
    StorageZone = "StorageZone"
    StorageUnit = "StorageUnit"
    WorkCenter = "WorkCenter"
    WorkUnit = "WorkUnit"
    EquipmentModule = "EquipmentModule"
    ControlModule = "ControlModule"
    Other = "Other"


class EquipmentLevel(str, Enum):
    """ISA-95 equipment-element level (same hierarchy as :class:`HierarchyScope`,
    but typed separately because equipment uses a smaller subset)."""

    Enterprise = "Enterprise"
    Site = "Site"
    Area = "Area"
    ProcessCell = "ProcessCell"
    Unit = "Unit"
    ProductionLine = "ProductionLine"
    WorkCell = "WorkCell"
    ProductionUnit = "ProductionUnit"
    StorageZone = "StorageZone"
    StorageUnit = "StorageUnit"
    WorkCenter = "WorkCenter"
    WorkUnit = "WorkUnit"
    EquipmentModule = "EquipmentModule"
    ControlModule = "ControlModule"
    Other = "Other"


class MaterialUse(str, Enum):
    """How a material is used within a process segment / operations segment.

    From ISA-95.00.04 §6.5.
    """

    Consumed = "Consumed"
    Produced = "Produced"
    Consumable = "Consumable"
    ReturnedFromProduction = "ReturnedFromProduction"
    ConsumedAndReturned = "ConsumedAndReturned"
    Sample = "Sample"
    CarrierForElectronicAssembly = "CarrierForElectronicAssembly"
    Other = "Other"


class EquipmentUse(str, Enum):
    """How equipment is engaged by an operation."""

    Reserved = "Reserved"
    Used = "Used"
    NotUsed = "NotUsed"
    Other = "Other"


class PersonnelUse(str, Enum):
    """How personnel are engaged by an operation."""

    Reserved = "Reserved"
    Used = "Used"
    Other = "Other"


class PhysicalAssetUse(str, Enum):
    """How a physical asset is engaged by an operation."""

    Reserved = "Reserved"
    Used = "Used"
    NotUsed = "NotUsed"
    Other = "Other"


class MaterialLotStatus(str, Enum):
    """Disposition state of a material lot.

    Reflects the typical states from ISA-95 / common QA workflows. Vendors
    may extend; switch to ``str`` if you need open values.
    """

    Available = "Available"
    Reserved = "Reserved"
    OnHold = "OnHold"
    Quarantined = "Quarantined"
    Released = "Released"
    Rejected = "Rejected"
    Consumed = "Consumed"
    Other = "Other"


class OperationsType(str, Enum):
    """The MOM activity category an operation belongs to (ISA-95.00.03 §5)."""

    Production = "Production"
    Maintenance = "Maintenance"
    Quality = "Quality"
    Inventory = "Inventory"
    Mixed = "Mixed"
    Other = "Other"


class ScheduleState(str, Enum):
    """Lifecycle of an operations / work schedule."""

    Forecast = "Forecast"
    Released = "Released"
    Closed = "Closed"
    Cancelled = "Cancelled"
    Other = "Other"


class RequestState(str, Enum):
    """Lifecycle of an operations request inside a schedule."""

    Scheduled = "Scheduled"
    Dispatched = "Dispatched"
    Running = "Running"
    Completed = "Completed"
    Aborted = "Aborted"
    Cancelled = "Cancelled"
    Other = "Other"


class ResponseState(str, Enum):
    """Lifecycle of an operations response in a performance record."""

    NotStarted = "NotStarted"
    InProgress = "InProgress"
    Completed = "Completed"
    Aborted = "Aborted"
    Cancelled = "Cancelled"
    Other = "Other"


class DependencyType(str, Enum):
    """How two process segments are temporally related."""

    Possible = "Possible"
    PossibleNotRequired = "PossibleNotRequired"
    Mandatory = "Mandatory"
    Sequential = "Sequential"
    Other = "Other"


class AssemblyType(str, Enum):
    """Whether an assembly is physically connected or just logically grouped."""

    Physical = "Physical"
    Logical = "Logical"
    Other = "Other"


class AssemblyRelationship(str, Enum):
    """Whether an assembly persists past production."""

    Permanent = "Permanent"
    Transient = "Transient"
    Other = "Other"
