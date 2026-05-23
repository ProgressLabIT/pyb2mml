# Overview

`pyb2mml` is a small Python library that gives you typed, validated, JSON-serializable models for **ISA-95**, the international standard for the integration between enterprise systems (ERP, PLM) and manufacturing operations (MES, MOM, shop floor).

The library has one job: give Python the same first-class ISA-95 vocabulary that Java and .NET shops have had for years through MESA International's **B2MML** schemas, but in idiomatic Python that round-trips cleanly with B2MML-compliant systems.

## What you get

- ~80 carefully named Pydantic v2 classes covering the durable ISA-95 object model (Part 2: resources, Part 4: operations and work).
- Snake_case Python field names that map automatically to the PascalCase names B2MML uses on the wire — so `material.id` round-trips with SAP DM's `"ID"` without writing aliases.
- Shared base classes (`Identifiable`, `Versioned`, `Effective`, `HierarchyScoped`) so the patterns ISA-95 repeats across domains are stated once.
- Recursive `Property` for the typed key-value pattern that appears everywhere in ISA-95.
- One module per ISA-95 domain (`personnel`, `equipment`, `physical_asset`, `material`, `process_segment`, `operations`, `work`), each readable top-to-bottom.

## What you do NOT get (yet)

- **XML codec.** B2MML is also an XML wire format; full XML round-trip with namespace handling is out of scope for v0.2. If you need to talk to SAP MII or other legacy XML interfaces, plan to add a thin adapter layer or wait for a future `pyb2mml[xml]` extra.
- **Full MESA fidelity.** This is the ISA-95 *standard*, not every variant message MESA's B2MML XSDs ship. There are no BOD verb classes (`AcknowledgeMaterialDefinition`, `SyncEquipment`, etc.) — those are wire-protocol envelopes, not part of ISA-95.
- **Auto-generation from schemas.** The classes are hand-curated for clarity. Renames upstream don't propagate automatically.

## Who this is for

- Python teams building MES / MOM / batch execution / shop-floor systems.
- Developers integrating with SAP Digital Manufacturing (REST + JSON), Plex, GE Proficy, Aveva, or other ISA-95-aware platforms over modern APIs.
- Anyone who wants to learn the ISA-95 model by reading well-named classes alongside narrative documentation.

If you need to exchange B2MML XML messages with on-prem SAP MII, Werum PAS-X, or other legacy systems, this library is not enough on its own — but the model classes are the same shape and you can layer XML on top.

## Where to next

- [01-isa95-primer.md](01-isa95-primer.md) — quick primer on what ISA-95 is and how it's organised
- [02-resource-model.md](02-resource-model.md) — Personnel, Equipment, Physical Asset, Material: the four-way symmetry
- [03-property-pattern.md](03-property-pattern.md) — the universal Property pattern
- [04-process-segments.md](04-process-segments.md) — process segments and segment specifications
- [05-operations.md](05-operations.md) — Operations Definition / Schedule / Performance / Capability
- [06-work.md](06-work.md) — Work Master / Directive / Schedule / Performance
- [07-extending.md](07-extending.md) — subclassing, validators, vendor extensions
