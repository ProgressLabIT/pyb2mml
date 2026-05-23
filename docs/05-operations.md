# Operations — definition, capability, schedule, performance

`pyb2mml.operations` is the largest module in the library because the Operations family covers the full lifecycle of doing work: defining what an operation is, declaring what your plant can do, scheduling work, and recording what happened. ISA-95 Part 4 spends most of its pages here for good reason — this is where the business value of MES/MOM lives.

There are **four parallel families**, each anchored to one of the lifecycle stages:

```
OperationsDefinition       what an operation is        (recipe + steps)
OperationsCapability       what could happen now       (currently-available capacity)
OperationsSchedule         what is planned             (requests assigned to time slots)
OperationsPerformance      what actually happened      (actuals captured during execution)
```

Inside Schedule and Performance, the resource quartet appears once more — as Requirements (planned) and Actuals (recorded).

## OperationsDefinition

The recipe-aware "what an operation is".

```python
OperationsDefinition(
    id="OP-MAKE-WIDGET",
    operations_type=OperationsType.Production,
    operations_segment=[
        OperationsSegment(
            id="OPSEG-HEAT",
            process_segment_id="SEG-HEAT",         # link to reusable capability
            operations_type=OperationsType.Production,
            material_specification=[
                OpMaterialSpecification(
                    id="MAT-INPUT",
                    material_definition_id="ETHANOL-96",   # this specific input
                    quantity=Quantity(quantity_string=100, unit_of_measure="L"),
                    material_use=MaterialUse.Consumed,
                ),
            ],
            equipment_specification=[
                OpEquipmentSpecification(
                    id="EQ-REACTOR",
                    equipment_class_id="REACTOR",          # any reactor of this class
                    quantity=Quantity(quantity_string=1, unit_of_measure="each"),
                    equipment_use=EquipmentUse.Used,
                ),
            ],
        ),
    ],
    operations_material_bill_id=["BOM-WIDGET-v3"],
)
```

The crucial bit: `OperationsSegment.process_segment_id` points back to a recipe-independent `ProcessSegment`. The operations segment then adds *operation-specific* resource specifications. So you get reuse where it makes sense and specificity where it doesn't.

### The four resource specification classes

Inside an `OperationsSegment`, four specification lists mirror the four resources:

```
personnel_specification: list[OpPersonnelSpecification]
equipment_specification: list[OpEquipmentSpecification]
material_specification: list[OpMaterialSpecification]
physical_asset_specification: list[OpPhysicalAssetSpecification]
```

Each `Op*Specification` carries:

- ID of the resource (or its class) being specified
- A `Quantity` describing how much is needed
- A use enum (`MaterialUse`, `EquipmentUse`, `PersonnelUse`, `PhysicalAssetUse`)
- A property list for extra attributes

These match the `*SegmentSpecification` types in `process_segment.py` very closely — the difference is intent: the operations versions can name specific resource instances while process segments stay generic.

## OperationsCapability

What could happen right now. Useful for finite-capacity scheduling and dispatch decisions.

```python
OperationsCapability(
    id="CAP-2026-W22",
    operations_type=OperationsType.Production,
    start_time=datetime(2026, 5, 25, 0, 0),
    end_time=datetime(2026, 5, 31, 23, 59),
    capability_type="Available",
    equipment_capability=[
        OpEquipmentCapability(
            id="CAP-R-101",
            equipment_id="R-101",
            quantity=Quantity(quantity_string=160, unit_of_measure="h"),  # available hours
            capability_type="Available",
        ),
    ],
    material_capability=[
        OpMaterialCapability(
            id="CAP-WIDGET-STOCK",
            material_definition_id="WIDGET",
            quantity=Quantity(quantity_string=500, unit_of_measure="each"),
            capability_type="Available",
        ),
    ],
)
```

The `capability_type` field carries the standard B2MML values: `Available`, `Used`, `Unattainable`, `Committed`, etc. It's a string rather than an enum so vendor-specific labels (which are common) pass through cleanly.

## OperationsSchedule

What is planned. A schedule contains one or more `OperationsRequest` entries — each a specific instance of an operation to be performed.

```python
OperationsSchedule(
    id="SCHED-2026-W22",
    operations_type=OperationsType.Production,
    start_time=datetime(2026, 5, 25, 0, 0),
    end_time=datetime(2026, 5, 31, 23, 59),
    schedule_state=ScheduleState.Released,
    operations_request=[
        OperationsRequest(
            id="REQ-001",
            operations_definition_id="OP-MAKE-WIDGET",     # what to make
            start_time=datetime(2026, 5, 25, 8, 0),
            end_time=datetime(2026, 5, 25, 16, 0),
            priority=1,
            request_state=RequestState.Scheduled,
            segment_requirement=[
                SegmentRequirement(
                    id="REQ-001-HEAT",
                    process_segment_id="SEG-HEAT",
                    earliest_start_time=datetime(2026, 5, 25, 8, 0),
                    latest_end_time=datetime(2026, 5, 25, 12, 0),
                    equipment_requirement=[
                        EquipmentRequirement(
                            id="EQ-REQ-R101",
                            equipment_id="R-101",     # specifically R-101 for this request
                            quantity=Quantity(quantity_string=1, unit_of_measure="each"),
                        ),
                    ],
                ),
            ],
        ),
    ],
)
```

Note how `EquipmentRequirement` names a specific instance (`equipment_id="R-101"`) where the `OperationsDefinition` named only a class. This is the schedule pinning resources down.

`ScheduleState` enumerates `Forecast`, `Released`, `Closed`, `Cancelled`, `Other` — the lifecycle of a schedule from draft through release to archival. `RequestState` enumerates the lifecycle of an individual request inside a schedule: `Scheduled`, `Dispatched`, `Running`, `Completed`, `Aborted`, `Cancelled`, `Other`.

## OperationsPerformance

What actually happened. Mirror image of OperationsSchedule:

```python
OperationsPerformance(
    id="PERF-2026-W22",
    operations_type=OperationsType.Production,
    start_time=datetime(2026, 5, 25, 0, 0),
    end_time=datetime(2026, 5, 31, 23, 59),
    operations_response=[
        OperationsResponse(
            id="RESP-001",
            operations_request_id="REQ-001",        # which request this is the response to
            operations_definition_id="OP-MAKE-WIDGET",
            start_time=datetime(2026, 5, 25, 8, 12),  # actual start, slightly late
            end_time=datetime(2026, 5, 25, 15, 47),
            response_state=ResponseState.Completed,
            segment_response=[
                SegmentResponse(
                    id="RESP-001-HEAT",
                    process_segment_id="SEG-HEAT",
                    actual_start_time=datetime(2026, 5, 25, 8, 12),
                    actual_end_time=datetime(2026, 5, 25, 11, 03),
                    material_actual=[
                        MaterialActual(
                            id="MAT-ACT-INPUT",
                            material_lot_id="LOT-2026-1234",   # which lot was actually consumed
                            quantity=Quantity(quantity_string=98.4, unit_of_measure="L"),
                            material_use=MaterialUse.Consumed,
                        ),
                    ],
                ),
            ],
        ),
    ],
)
```

The plan/actual symmetry is exact: where the schedule has Requirements, the performance has Actuals. The same four resource types repeat as `PersonnelActual`, `EquipmentActual`, `MaterialActual`, `PhysicalAssetActual`.

`ResponseState`: `NotStarted`, `InProgress`, `Completed`, `Aborted`, `Cancelled`, `Other`.

## The trace through the family

A complete production run touches all four:

```
OperationsDefinition  ←─────── reference: what to do, how
        ↓
OperationsCapability   ←────── reference: what we can do now
        ↓
OperationsSchedule
   .operations_request[i].operations_definition_id ──→ OperationsDefinition
                       .segment_requirement[j]
                            (equipment_requirement, material_requirement, …)
        ↓
OperationsPerformance
   .operations_response[i].operations_request_id ──→ OperationsRequest
                        .segment_response[j]
                            (equipment_actual, material_actual, …)
```

If you're building a small MES, you'll often store `OperationsDefinition` in one table, `OperationsCapability` snapshots periodically, `OperationsSchedule` rows per planning horizon, and append-only `OperationsPerformance` records for traceability. The model maps cleanly to that table layout because each top-level class has a stable `id`.

## OperationsMaterialBill

A Bill of Materials structure attached to an OperationsDefinition. Simple shape:

```python
OperationsMaterialBill(
    id="BOM-WIDGET-v3",
    operations_material_bill_item=[
        OperationsMaterialBillItem(
            id="LINE-1",
            material_definition_id="ETHANOL-96",
            quantity=Quantity(quantity_string=100, unit_of_measure="L"),
            material_use=MaterialUse.Consumed,
        ),
        OperationsMaterialBillItem(
            id="LINE-2",
            material_class_id="STABILIZER",
            quantity=Quantity(quantity_string=2, unit_of_measure="kg"),
            material_use=MaterialUse.Consumed,
            assembly=[
                # assemblies can be nested for kit-of-kits
            ],
        ),
    ],
)
```

The `OperationsDefinition.operations_material_bill_id` field references one or more bills by ID. This separation lets multiple operations share the same bill, and lets you version bills independently of operations.

## Operations and Work

Operations is the *analytical* layer — definitions, capabilities, schedules, and performance records you query and aggregate. **Work** (the next chapter) is the *dispatch* layer — what the shop floor app actually shows operators. The two are intentionally separate; see [06-work.md](06-work.md).
