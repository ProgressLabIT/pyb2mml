# Process segments

A `ProcessSegment` is the **product-independent** description of a chunk of manufacturing work. Where an `OperationsDefinition` (next chapter) says "make 50 batches of Widget X by doing these steps with these specific resources", a `ProcessSegment` says only "this plant can do *heating* — here's what kinds of resources it needs and how long it takes".

Process segments are the lowest layer of recipe / route definitions in ISA-95. They are reusable building blocks shared across the recipe products of a plant.

## What lives on a ProcessSegment

```python
class ProcessSegment(ISA95Entity):
    operations_type: OperationsType | None
    definition_type: str | None

    personnel_segment_specification: list[PersonnelSegmentSpecification]
    equipment_segment_specification: list[EquipmentSegmentSpecification]
    material_segment_specification: list[MaterialSegmentSpecification]
    physical_asset_segment_specification: list[PhysicalAssetSegmentSpecification]

    process_segment_parameter: list[ProcessSegmentParameter]

    dependent_process_segment_id: list[str]
    segment_dependency: list[ProcessSegmentDependency]

    process_segment_child: list[str]
    process_segment_pattern_id: str | None
```

There's a lot of structure but it follows three simple ideas.

### 1. Four parallel "segment specifications"

For each of the four resource types, the segment lists the *kinds* of resource it needs (not specific instances):

```python
ProcessSegment(
    id="SEG-HEAT",
    description=["Heat reactor contents to 80°C"],
    operations_type=OperationsType.Production,
    equipment_segment_specification=[
        EquipmentSegmentSpecification(
            id="EQ-REQ-REACTOR",
            equipment_class_id="REACTOR",                              # any reactor will do
            quantity=Quantity(quantity_string=1, unit_of_measure="each"),
            equipment_use=EquipmentUse.Used,
        ),
    ],
    material_segment_specification=[
        MaterialSegmentSpecification(
            id="MAT-REQ-INPUT",
            material_class_id="LIQUID-INPUT",
            quantity=Quantity(quantity_string=100, unit_of_measure="L"),
            material_use=MaterialUse.Consumed,
        ),
    ],
)
```

The four specification types — `PersonnelSegmentSpecification`, `EquipmentSegmentSpecification`, `MaterialSegmentSpecification`, `PhysicalAssetSegmentSpecification` — have identical shapes apart from the resource ID fields. Like the resource quartet, this is deliberate symmetry: get one and you get all four.

You name the *class* of resource (any "REACTOR"), not a specific instance, because the segment is supposed to be reusable. Pinning to specific instances happens at scheduling time — that's what `OperationsSegment` is for.

### 2. Properties on specifications

Each segment specification can itself carry properties — e.g. "the equipment must be able to hold ≥ 200°C". These appear as `*_segment_specification_property: list[Property]` on each specification class, following the same Property pattern documented in [03-property-pattern.md](03-property-pattern.md).

### 3. Dependencies between segments

Process segments rarely stand alone — they're parts of a process flow. ISA-95 captures the temporal/causal links in two ways:

**Shorthand** — a flat list of upstream segment IDs:

```python
ProcessSegment(
    id="SEG-FILL",
    dependent_process_segment_id=["SEG-HEAT", "SEG-MIX"],
)
```

**Rich** — explicit dependency records with a type and ordering factor:

```python
ProcessSegmentDependency(
    id="DEP-001",
    dependency_type=DependencyType.Mandatory,
    dependent_process_segment_id="SEG-HEAT",
    factor="Finish-to-Start",
)
```

`DependencyType` enumerates the standard relationships:

- `Mandatory` — must precede this segment
- `Possible` — may precede
- `PossibleNotRequired` — optional precedence
- `Sequential` — straightforward A-then-B
- `Other`

Use the shorthand for simple linear flows; switch to the rich form when timing or optionality matters.

### Containment

`process_segment_child` carries IDs of sub-segments. Process segments form a containment tree the same way Equipment does: a high-level segment ("Synthesis") can decompose into "Heat", "Mix", "Cool" sub-segments. There's no fixed depth.

## Process segments vs operations segments

Both exist. The difference is:

| | ProcessSegment | OperationsSegment |
| --- | --- | --- |
| Lives where | Standalone, in `ProcessSegment` collections | Inside an `OperationsDefinition.operations_segment` list |
| Names resources by | Class (any reactor) | Specific instance ID (Reactor R-101) is allowed |
| Reusable across products | Yes, that's the point | No, tied to one operation |
| References | None (it's the base) | A `process_segment_id` linking back |

A common workflow:

1. Engineering captures plant capability as `ProcessSegment` records ("we can do heating in any of these unit classes").
2. Recipe development creates `OperationsDefinition` records that name `OperationsSegment` entries each referencing a `ProcessSegment` and adding product-specific resource specs.
3. Scheduling creates `OperationsRequest` records picking specific resource instances and times.
4. Execution emits `OperationsResponse` records with actuals.

See [05-operations.md](05-operations.md) for the operations side.

## Parameters

`process_segment_parameter: list[ProcessSegmentParameter]` lets you attach recipe-style parameters (setpoints, dwell times, target yields) to a segment. `ProcessSegmentParameter` is a `Property` subclass — same recursive shape — so you can express structured parameters too.

```python
ProcessSegment(
    id="SEG-HEAT",
    process_segment_parameter=[
        ProcessSegmentParameter(
            id="TargetTemperature",
            value=Quantity(quantity_string=80, unit_of_measure="°C"),
            property_type="decimal",
        ),
        ProcessSegmentParameter(
            id="RampProfile",
            sub_properties=[
                ProcessSegmentParameter(id="RampRate", value=Quantity(quantity_string=5, unit_of_measure="°C/min")),
                ProcessSegmentParameter(id="HoldTime", value=Quantity(quantity_string=30, unit_of_measure="min")),
            ],
        ),
    ],
)
```
