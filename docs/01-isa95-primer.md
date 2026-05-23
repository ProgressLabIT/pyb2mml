# A 10-minute ISA-95 primer

ISA-95 is the international standard (ANSI/ISA-95 ↔ IEC 62264) that defines a vocabulary for the data flowing between *enterprise systems* (the business layer: ERP, PLM, finance) and *manufacturing operations management* (MOM — what older texts call MES). Without a shared vocabulary, every integration is a one-off translation exercise; with one, software from different vendors can describe the same plant in the same words.

The standard has several parts. The ones this library covers:

| Part | Released | Topic | Where in pyb2mml |
| --- | --- | --- | --- |
| Part 1 | 2000 | Models and terminology | terminology only |
| Part 2 | 2018 | Object model attributes — Personnel, Equipment, Physical Asset, Material | the *resource quartet* modules |
| Part 3 | 2013 | Activity models for MOM | implied by Part 4 |
| Part 4 | 2018 (rev 2025 pending) | Objects for MOM — Operations and Work | `operations.py`, `work.py` |
| Part 5 | 2018 | Business-to-Manufacturing transactions | not modeled |
| Part 6 | 2014 | Messages for MOM transactions | not modeled |

Parts 5 and 6 are wire-format concerns (which transactions to send when). They're what B2MML XML primarily encodes. They're useful but not necessary for understanding the durable data shapes.

## The conceptual model — three views

ISA-95 organises the manufacturing world along three orthogonal axes.

### 1. The equipment hierarchy

```
Enterprise
└── Site
    └── Area
        ├── Process Cell                     ← batch processes
        │   └── Unit
        │       └── Equipment Module
        │           └── Control Module
        ├── Production Line                  ← discrete manufacturing
        │   └── Work Cell
        │       └── Equipment Module
        ├── Production Unit                  ← continuous processes
        │   └── Equipment Module
        └── Storage Zone
            └── Storage Unit
```

Every physical thing in the plant fits somewhere in this tree. The level is captured by the `HierarchyScope` and `EquipmentLevel` enums; entities like `EquipmentClass`, `Equipment`, and `MaterialDefinition` carry a `hierarchy_scope` field locating them in this tree.

### 2. The resource quartet

Operations consume four kinds of resource:

| Resource | What it is | Concrete examples |
| --- | --- | --- |
| **Personnel** | People (or roles) doing work | "Plant Operator", "QA Analyst", a named individual |
| **Equipment** | Active machinery performing operations | "Reactor R-101", "Filler Line A" |
| **Physical Asset** | Durable accountable assets | the serial-numbered vessel itself, separate from its role |
| **Material** | The stuff being transformed | "Ethanol 96%", "Lot LOT-2026-W22-001" |

For each resource, ISA-95 defines the same five things: a Class, an Instance, a Class Property, an Instance Property, and Capability Tests. That symmetry is the single most important thing to notice about the standard — and the single biggest reason pyb2mml uses shared base classes. See [02-resource-model.md](02-resource-model.md).

### 3. The activity layers

Time-bound activity is described in three layers:

```
Capability (what could happen)
    →
Schedule (what is planned to happen)
    →
Performance (what actually happened)
```

For each of those, four resource-specific objects appear (Personnel/Equipment/Material/PhysicalAsset Capability, Requirement, Actual). The library follows this structure literally in `operations.py`.

## The two "modes" of an operation

ISA-95 distinguishes *what could be done* from *what is being done*:

- **Process Segment** (Part 2 §8 / Part 4 §6) describes capability in product-agnostic terms — "heating a vessel to 80 °C" — including what kinds of resources are required. It's recipe-independent.
- **Operations Definition** (Part 4 §7) ties a process segment to a specific product or operation — "heat *this* batch of *this* recipe in *this* unit" — adding resource specifications that name particular materials and equipment.

If you find yourself confused about which class to use: process segments are *what your plant can do*; operations definitions are *what your plant is being asked to do*.

## ISA-88 cameo

ISA-95 doesn't replace ISA-88 (the batch-process standard); they're complementary. ISA-88 lives inside the Process Cell level of the hierarchy and adds Recipe-based concepts (Master Recipe, Control Recipe, Procedure, Operation, Phase, Step). MESA's B2MML XSDs include the ISA-88 *BatchML* extension, but this library focuses on ISA-95 itself. If you need ISA-88 batch objects, treat this library as the foundation and add them in a separate module.

## What's NOT in ISA-95

A few things people commonly expect that aren't covered by the standard itself:

- **Sensor data / time-series tags.** ISA-95 references "data values" in Performance records but doesn't define a tag store. Pair with OPC UA / a historian.
- **Workflow / human task assignment.** Implied by Work Directive but the rules engine is yours.
- **Genealogy graphs.** Material lot lineage is implicit in the `assembly_lot` / `material_definition_id` relationships but graph traversal is on you.
- **Real-time control.** Anything inside the Control Module level is delegated to ISA-88 / IEC 61131.

## Where to read the primary sources

- [ANSI/ISA-95.00.01-2010](https://www.isa.org/) — Models and terminology (paid)
- [ANSI/ISA-95.00.02-2018](https://www.isa.org/) — Object model attributes (paid)
- [ANSI/ISA-95.00.04-2018](https://www.isa.org/) — Objects and attributes for MOM (paid)
- [MESA B2MML on GitHub](https://github.com/MESAInternational/B2MML-BatchML) — open-source XML/JSON schema implementation (CC0)

MESA's B2MML JSON schema (`AllSchemas.json`) is the most accessible machine-readable expression of the standard and is what this library uses as a reference. The classes here closely match B2MML's class names; field names are snake_cased Python with automatic PascalCase aliases for B2MML-JSON serialization.
