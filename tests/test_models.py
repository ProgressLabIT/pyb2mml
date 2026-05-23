"""Smoke tests covering the four parallel resource domains, process
segments, operations, and work.

The shape of these tests is intentionally repetitive — they prove the
ISA-95 resource symmetry holds in the Python model.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

import pytest

from pyb2mml import (
    Equipment,
    EquipmentClass,
    EquipmentLevel,
    EquipmentRequirement,
    HierarchyScope,
    MaterialDefinition,
    MaterialDefinitionProperty,
    MaterialLot,
    MaterialLotStatus,
    MaterialSubLot,
    OperationsDefinition,
    OperationsPerformance,
    OperationsRequest,
    OperationsResponse,
    OperationsSchedule,
    OperationsSegment,
    OperationsType,
    Person,
    PersonnelClass,
    PhysicalAsset,
    PhysicalAssetClass,
    ProcessSegment,
    Quantity,
    RequestState,
    ResponseState,
    ScheduleState,
    SegmentRequirement,
    SegmentResponse,
    WorkDirective,
    WorkMaster,
    WorkSchedule,
)


# ---- Resource quartet (personnel / equipment / physical_asset / material) ----


def test_personnel_class_and_person() -> None:
    cls = PersonnelClass(id="OPERATOR", description=["Plant operator"])
    p = Person(
        id="P-001",
        person_name="Ada Lovelace",
        personnel_class_id=[cls.id],
        hierarchy_scope=HierarchyScope.Site,
    )
    assert p.personnel_class_id == ["OPERATOR"]


def test_equipment_class_and_instance() -> None:
    cls = EquipmentClass(id="REACTOR", equipment_level=EquipmentLevel.Unit)
    eq = Equipment(
        id="R-101",
        equipment_class_id=[cls.id],
        equipment_level=EquipmentLevel.Unit,
        physical_asset_id=["ASSET-9001"],
    )
    assert eq.equipment_class_id == ["REACTOR"]
    assert eq.equipment_level is EquipmentLevel.Unit


def test_physical_asset_class_and_instance() -> None:
    cls = PhysicalAssetClass(id="REACTOR-VESSEL")
    asset = PhysicalAsset(id="ASSET-9001", physical_asset_class_id=[cls.id])
    assert asset.physical_asset_class_id == ["REACTOR-VESSEL"]


def test_material_full_hierarchy() -> None:
    md = MaterialDefinition(
        id="WIDGET",
        description=["Standard widget v2"],
        material_class_id=["FINISHED-GOODS"],
        material_definition_property=[
            MaterialDefinitionProperty(id="Density", value="7.85", property_type="decimal"),
        ],
    )
    lot = MaterialLot(
        id="LOT-001",
        material_definition_id=md.id,
        quantity=Quantity(quantity_string=Decimal("100"), unit_of_measure="kg"),
        status=MaterialLotStatus.Released,
        material_sub_lot=[
            MaterialSubLot(
                id="LOT-001-A",
                quantity=Quantity(quantity_string=Decimal("60"), unit_of_measure="kg"),
                storage_location="BIN-12",
            ),
            MaterialSubLot(
                id="LOT-001-B",
                quantity=Quantity(quantity_string=Decimal("40"), unit_of_measure="kg"),
                storage_location="BIN-7",
            ),
        ],
    )
    assert lot.material_definition_id == md.id
    assert sum(sl.quantity.quantity_string for sl in lot.material_sub_lot) == Decimal("100")


# ---- Process Segment ----


def test_process_segment_with_specs() -> None:
    seg = ProcessSegment(
        id="SEG-HEAT",
        description=["Heat reactor contents to 80°C"],
        operations_type=OperationsType.Production,
    )
    assert seg.operations_type is OperationsType.Production
    # Should accept empty resource specs by default
    assert seg.equipment_segment_specification == []


# ---- Operations (def, schedule, performance) ----


def test_operations_definition_to_performance_chain() -> None:
    op_def = OperationsDefinition(
        id="OP-MAKE-WIDGET",
        operations_type=OperationsType.Production,
        operations_segment=[
            OperationsSegment(
                id="OPSEG-HEAT", process_segment_id="SEG-HEAT", operations_type=OperationsType.Production
            )
        ],
    )

    sched = OperationsSchedule(
        id="SCHED-2026-W22",
        operations_type=OperationsType.Production,
        schedule_state=ScheduleState.Released,
        operations_request=[
            OperationsRequest(
                id="REQ-001",
                operations_definition_id=op_def.id,
                start_time=datetime(2026, 5, 25, 8, 0),
                end_time=datetime(2026, 5, 25, 16, 0),
                priority=1,
                request_state=RequestState.Scheduled,
                segment_requirement=[
                    SegmentRequirement(
                        id="REQ-001-SEG-HEAT",
                        process_segment_id="SEG-HEAT",
                        equipment_requirement=[
                            EquipmentRequirement(
                                id="EQ-REQ-R101",
                                equipment_id="R-101",
                                quantity=Quantity(quantity_string=Decimal("1"), unit_of_measure="each"),
                            )
                        ],
                    )
                ],
            )
        ],
    )

    perf = OperationsPerformance(
        id="PERF-2026-W22",
        operations_type=OperationsType.Production,
        operations_response=[
            OperationsResponse(
                id="RESP-001",
                operations_request_id="REQ-001",
                operations_definition_id=op_def.id,
                start_time=datetime(2026, 5, 25, 8, 12),
                end_time=datetime(2026, 5, 25, 15, 47),
                response_state=ResponseState.Completed,
                segment_response=[
                    SegmentResponse(
                        id="RESP-001-SEG-HEAT",
                        process_segment_id="SEG-HEAT",
                        actual_start_time=datetime(2026, 5, 25, 8, 12),
                        actual_end_time=datetime(2026, 5, 25, 15, 47),
                    )
                ],
            )
        ],
    )

    # Schedule and performance both target the same OperationsDefinition
    assert sched.operations_request[0].operations_definition_id == op_def.id
    assert perf.operations_response[0].operations_definition_id == op_def.id


# ---- Work ----


def test_work_master_and_schedule() -> None:
    master = WorkMaster(
        id="WM-MAKE-WIDGET",
        operations_type=OperationsType.Production,
        operations_definition_id="OP-MAKE-WIDGET",
    )
    sched = WorkSchedule(
        id="WS-2026-W22",
        schedule_state=ScheduleState.Released,
    )
    assert master.operations_definition_id == "OP-MAKE-WIDGET"
    assert sched.schedule_state is ScheduleState.Released


def test_work_directive_carries_job_orders() -> None:
    directive = WorkDirective(
        id="WD-001",
        work_master_id="WM-MAKE-WIDGET",
        operations_type=OperationsType.Production,
    )
    assert directive.work_master_id == "WM-MAKE-WIDGET"


# ---- B2MML-JSON round-trip on a SAP-DM-shaped payload ----


def test_sap_dm_shaped_material_lot_roundtrip() -> None:
    incoming = {
        "ID": "LOT-XYZ",
        "Description": ["Inbound from SAP DM"],
        "MaterialDefinitionID": "GADGET",
        "Quantity": {"QuantityString": "12.5", "UnitOfMeasure": "kg", "DataType": "decimal"},
        "Status": "Released",
        "MaterialSubLot": [
            {
                "ID": "LOT-XYZ-A",
                "Quantity": {"QuantityString": "5.0", "UnitOfMeasure": "kg"},
                "StorageLocation": "BIN-7",
            }
        ],
    }
    lot = MaterialLot.model_validate(incoming)
    assert lot.id == "LOT-XYZ"
    assert lot.material_definition_id == "GADGET"
    assert lot.quantity.unit_of_measure == "kg"
    assert lot.material_sub_lot[0].storage_location == "BIN-7"

    # Round-trip: dump (by_alias) should re-produce the canonical shape.
    dumped = lot.model_dump(by_alias=True, exclude_none=True, exclude_defaults=True)
    assert dumped["ID"] == "LOT-XYZ"
    assert dumped["MaterialDefinitionID"] == "GADGET"
    assert dumped["Quantity"]["UnitOfMeasure"] == "kg"
    assert dumped["MaterialSubLot"][0]["StorageLocation"] == "BIN-7"


# ---- Shared base classes ----


@pytest.mark.parametrize(
    "model_cls",
    [PersonnelClass, EquipmentClass, PhysicalAssetClass, MaterialDefinition, ProcessSegment, OperationsDefinition, WorkMaster],
)
def test_isa95_entity_carries_lifecycle_fields(model_cls) -> None:
    """Every top-level domain entity should expose the shared lifecycle fields."""
    instance = model_cls(id="X")
    # Identifiable
    assert instance.id == "X"
    assert instance.description == []
    # Versioned
    assert instance.version is None
    assert instance.published_date is None
    # Effective
    assert instance.effective_start_date is None
    assert instance.effective_end_date is None
    # HierarchyScoped
    assert instance.hierarchy_scope is None
