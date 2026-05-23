# The resource quartet

The single most important insight about ISA-95 is that it treats four kinds of resource — **Personnel**, **Equipment**, **Physical Asset**, **Material** — in *almost exactly the same way*. Once you see the pattern in one of them, the other three are mechanical.

`pyb2mml` makes that symmetry explicit through shared base classes. This doc walks the pattern with Personnel as the example, then summarises the variations for the other three.

## The five-object pattern

For each resource type, ISA-95 defines five things:

| ISA-95 concept | Personnel | Equipment | Physical Asset | Material |
| --- | --- | --- | --- | --- |
| **Class** | `PersonnelClass` | `EquipmentClass` | `PhysicalAssetClass` | `MaterialClass` |
| **Instance** | `Person` | `Equipment` | `PhysicalAsset` | `MaterialDefinition` (+ `MaterialLot`, `MaterialSubLot`) |
| **Class Property** | `PersonnelClassProperty` | `EquipmentClassProperty` | `PhysicalAssetClassProperty` | `MaterialClassProperty` |
| **Instance Property** | `PersonProperty` | `EquipmentProperty` | `PhysicalAssetProperty` | `MaterialDefinitionProperty`, `MaterialLotProperty` |
| **Test spec / result** | qualification tests | capability tests | capability tests | QA tests |

Materials are the odd one out — they have *three* instance levels (Definition → Lot → SubLot) reflecting the difference between "ethanol 96% as a spec" vs "this 200-litre drum of ethanol that arrived yesterday" vs "the 5 litres I drew off this morning". Personnel, Equipment, and Physical Asset all have a single instance level.

## The pattern walked through — Personnel

### Class

```python
from pyb2mml import PersonnelClass, PersonnelClassProperty

operator = PersonnelClass(
    id="OPERATOR",
    description=["Plant operator certified for batch operations"],
    personnel_class_property=[
        PersonnelClassProperty(id="Certification", property_type="string"),
        PersonnelClassProperty(id="ShiftPattern", property_type="string"),
    ],
)
```

A `PersonnelClass` describes the *kind* of person ("Plant Operator", "QA Analyst") and what attributes everyone in that class has slots for (the `PersonnelClassProperty` list). The properties don't have values at the class level — they're property *definitions*.

### Instance

```python
from pyb2mml import Person, PersonProperty

ada = Person(
    id="P-001",
    person_name="Ada Lovelace",
    personnel_class_id=["OPERATOR"],
    person_property=[
        PersonProperty(
            id="Certification",
            value="ISA-Cert-Operator-L2",
            personnel_class_property_id="Certification",
        ),
        PersonProperty(
            id="ShiftPattern",
            value="Days",
            personnel_class_property_id="ShiftPattern",
        ),
    ],
)
```

A `Person` is a specific individual (or named role) belonging to one or more classes. The `person_property` list carries the *actual values* for the properties the class defined. The `personnel_class_property_id` field links each instance value back to the class-level definition that gave it meaning.

### Why the link matters

You can read a `Person` on its own — it has values. But you can only *validate* those values against expected types or ranges by walking back to the `PersonnelClass` and finding the matching `PersonnelClassProperty`. This is the standard's separation of *what should be there* from *what is there*.

## Multi-class membership

`personnel_class_id` is a `list[str]` — a person can belong to multiple classes simultaneously. `Person("Ada", personnel_class_id=["OPERATOR", "FIRST_AIDER"])` is normal. ISA-95 explicitly supports this for personnel, equipment, and material.

## Variations across the four resources

The five-object pattern is *almost* identical for each resource. The honest differences:

### Personnel

```
PersonnelClass            ←─ class
    ↓ contains
Person                    ←─ instance
```

Persons have no children. People are atomic.

### Equipment

```
EquipmentClass            ←─ class
    ↓ contains
Equipment                 ←─ instance, with equipment_level
    ↓ contains (equipment_child)
Equipment (sub-element)   ←─ nested
```

Equipment forms a tree mirroring the hierarchy: a Unit contains EquipmentModules, an Area contains Production Lines, etc. `Equipment.equipment_child` carries the IDs of contained equipment. The `equipment_level` field (an `EquipmentLevel` enum) marks where each Equipment sits in the hierarchy.

Equipment also points to a Physical Asset via `physical_asset_id`. See the next variation.

### Physical Asset

```
PhysicalAssetClass        ←─ class
    ↓ contains
PhysicalAsset             ←─ instance
    ↑ referenced by
Equipment.physical_asset_id ←─ binding
```

Physical Asset answers a different question than Equipment: not *what role does this thing play in production* but *what is this thing, accountably, in our asset register*. The same physical reactor vessel is the same `PhysicalAsset` whether you're using it as "Reactor R-101" today or "Reactor R-102" next month — but it might be a different `Equipment` instance depending on which role it's currently fulfilling. The `EquipmentAssetMapping` records the binding when it matters.

In smaller plants you often don't bother distinguishing them and store the same ID in both fields. ISA-95 lets you collapse the distinction; it just gives you the structure if you ever need it.

### Material

```
MaterialClass             ←─ class
    ↓ contains
MaterialDefinition        ←─ instance — the spec
    ↓ produces
MaterialLot               ←─ a discrete physical quantity, e.g. "this 200-L drum"
    ↓ splits into
MaterialSubLot            ←─ a sub-quantity tracked separately
    ↺ can nest recursively
```

Materials are the only resource with the Definition → Lot → SubLot extra hierarchy. This is what powers genealogy and recall workflows. A `MaterialLot.material_definition_id` points up to its spec; a `MaterialSubLot.material_sub_lot` can recursively contain other sub-lots representing further splits.

`MaterialLot.assembly_lot` and `MaterialLot.assembly_sub_lot` carry IDs of constituent lots when this lot is itself an *assembly* (a kit, a BOM-rolled-up output). Combined with `assembly_type` and `assembly_relationship` (Physical vs Logical, Permanent vs Transient), this is how the standard expresses bills of materials.

## Reading the pattern in pyb2mml

If you open `personnel.py` and `equipment.py` side by side, you'll see they are remarkably similar:

- Each defines a Class with `*_class_base_id`, a property list, child IDs, and test specification IDs.
- Each defines an Instance with `*_class_id: list[str]` referencing classes, a property list, and (for Equipment / PhysicalAsset / Material) child IDs.
- Each defines two Property subclasses (Class Property + Instance Property) extending the shared `Property` base.

The only fields that vary are the ones that make sense for the specific resource — `equipment_level` on Equipment, `person_name` on Person, `quantity` on MaterialLot, the assembly_* family on Material.

This symmetry is why the library is small. ISA-95 is structurally compact even though it covers a lot of conceptual ground.

## Capability tests

Each resource type has a notion of capability test — "can this person weld?", "can this equipment hold 200 °C?". In ISA-95 these are first-class `*CapabilityTestSpecification` and `*CapabilityTestResult` objects. The current library models these as simple `test_specification_id: list[str]` fields on each Class and Instance, treating the test catalogue as external to the library's core. If you need first-class test objects, subclass — see [07-extending.md](07-extending.md).
