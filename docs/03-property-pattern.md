# The Property pattern

ISA-95 has a single, universal idea for attaching typed key-value attributes to anything: the `Property`. It shows up on every resource Class and Instance, on every Process Segment, on every Operations Segment. Get this one shape right and most of the library makes immediate sense.

## The base shape

`pyb2mml.identity.Property` is the root of every `*Property` class in the library:

```python
class Property(Identifiable):
    value: str | Quantity | None = None
    property_type: ValueType | str | None = None      # 'string', 'decimal', 'dateTime', …
    sub_properties: list["Property"] = []
```

Fields:

- **`id`** and **`description`** — inherited from `Identifiable`. The property name and free-text description.
- **`value`** — either a plain string or a `Quantity` for numeric values with a unit of measure. A property *value* is intentionally simple; richer payloads belong in `sub_properties`.
- **`property_type`** — conventional label for how to interpret `value` (`"string"`, `"decimal"`, `"dateTime"`, `"integer"`, `"boolean"`, `"duration"`, etc.). Open string type, so vendor extensions pass through.
- **`sub_properties`** — recursive. A property can contain child properties. This is how ISA-95 expresses structured / nested attributes without inventing new types.

## Three modes of use

Properties are used in three slightly different ways across the standard. The class hierarchy makes the role explicit.

### 1. Class-level *property definitions*

A `PersonnelClassProperty`, `EquipmentClassProperty`, etc. lives on a Class. It defines the *shape* of an attribute — what name it goes by, what type its values should be, and (optionally) what default applies. It typically has no `value` (or a default value) because it's a definition, not a measurement.

```python
PersonnelClassProperty(
    id="Certification",
    description=["Required certification for class members"],
    property_type="string",
)
```

### 2. Instance-level *property values*

A `PersonProperty`, `EquipmentProperty`, etc. lives on an Instance. It's a *value*. Crucially, it carries a back-pointer to the class-level definition so consumers know what kind of value it is.

```python
PersonProperty(
    id="Certification",
    value="ISA-Cert-Operator-L2",
    personnel_class_property_id="Certification",  # back-link
)
```

The back-link field is the only thing that differs between the four resources' Property subclasses:

| Resource | Instance-property back-link field |
| --- | --- |
| Personnel | `personnel_class_property_id` |
| Equipment | `equipment_class_property_id` |
| Physical Asset | `physical_asset_class_property_id` |
| Material | `material_class_property_id` (on definition props), `material_definition_property_id` (on lot props) |

### 3. Operational *parameters*

Process segments, operations segments, segment requirements, and segment responses all carry a `parameter: list[Property]` field. Here, properties act as free key-value parameters of the operation — setpoints, dwell times, recipe variables. They don't necessarily link back to a class-level definition.

```python
SegmentRequirement(
    id="REQ-001-SEG-HEAT",
    process_segment_id="SEG-HEAT",
    parameter=[
        Property(id="TargetTemperature", value=Quantity(quantity_string=80, unit_of_measure="°C")),
        Property(id="DwellTime", value=Quantity(quantity_string=30, unit_of_measure="min")),
    ],
)
```

## Recursive structure

`sub_properties` makes the model arbitrarily deep without proliferating types:

```python
Property(
    id="Composition",
    sub_properties=[
        Property(id="WaterContent", value="3.2", property_type="decimal"),
        Property(id="DryMatter", value="96.8", property_type="decimal"),
        Property(
            id="Impurities",
            sub_properties=[
                Property(id="Iron", value="0.005", property_type="decimal"),
                Property(id="Sulfur", value="0.001", property_type="decimal"),
            ],
        ),
    ],
)
```

This is how ISA-95 represents anything ad-hoc: composition breakdowns, hierarchical setpoint schedules, nested QA result trees. Three rules in practice:

1. **One property = one value.** If you need multiple values, use `sub_properties`, not a list.
2. **The leaves carry the type.** Inner nodes are organisational; leaf nodes carry `value` + `property_type`.
3. **The hierarchy is meaningful.** Don't flatten just to avoid nesting — the structure is the data.

## Pydantic v2 self-referential support

`sub_properties: list["Property"]` is a recursive forward reference. Pydantic v2 resolves it transparently on first use thanks to the `from __future__ import annotations` at the top of `identity.py`. You can construct trees of any depth without explicit `model_rebuild()` calls.

## A consistency note: Class Properties don't (strictly) have values

In strict ISA-95, a class-level property is a *definition* and shouldn't carry a runtime value. The shared `Property` base allows `value` on every subclass, including class-level ones. This is a deliberate choice: defaults, expected values, and reference ranges all naturally fit on the class side, and being too strict makes simple use cases verbose. If you want stricter semantics, add a validator:

```python
from pydantic import field_validator
from pyb2mml import PersonnelClassProperty

class StrictPersonnelClassProperty(PersonnelClassProperty):
    @field_validator("value")
    @classmethod
    def class_props_have_no_runtime_value(cls, v):
        if v is not None:
            raise ValueError("Class-level properties must not carry runtime values")
        return v
```

See [07-extending.md](07-extending.md) for more on subclassing.
