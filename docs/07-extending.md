# Extending the models

`pyb2mml` is deliberately a foundation, not a finished MOM system. You'll often need to add:

- Plant-specific or vendor-specific fields
- Validators that enforce business rules
- Property subclasses with stronger typing
- New domain modules (e.g. ISA-88 batch objects)

This chapter walks the four common extension paths.

## 1. Subclassing to add fields

The classes are regular Pydantic v2 models, so subclassing works the obvious way:

```python
from datetime import datetime
from pyb2mml import MaterialLot

class PharmaMaterialLot(MaterialLot):
    """Material lot with regulatory fields required for pharma audit trails."""
    gmp_status: str | None = None
    expiry_date: datetime | None = None
    manufacturer_lot_number: str | None = None
    coa_document_id: str | None = None    # certificate of analysis
```

Inherited behaviour:

- The B2MML alias generator carries over — `gmp_status` ↔ `"GMPStatus"`, `expiry_date` ↔ `"ExpiryDate"`. If those don't match your vendor's convention, set an explicit alias with `Field(alias=...)` which overrides the generator for that field.
- `populate_by_name=True` is inherited too: callers can use either snake_case or PascalCase kwargs.
- All `model_dump` / `model_validate` machinery works unchanged.

The acronym-aware generator also kicks in for your custom fields:

```python
class HasRegulatoryFields(B2mmlBaseModel):
    qa_status: str | None = None         # → "QAStatus"
    id_scheme: str | None = None         # → "IDScheme"
```

If you have an acronym that pyb2mml doesn't know about, see the next section.

## 2. Extending the alias generator for custom acronyms

The acronym list lives in `pyb2mml.base`. To add a vendor-specific acronym for your subclass tree, build a new base:

```python
from pydantic import ConfigDict
from pyb2mml import B2mmlBaseModel
from pyb2mml.base import to_b2mml_pascal

_MY_ACRONYMS = {"erp", "plm", "sku", "oee"}

def my_pascal(field: str) -> str:
    parts = field.rstrip("_").split("_")
    out = []
    for p in parts:
        if p in _MY_ACRONYMS:
            out.append(p.upper())
        else:
            # Fall through to the library's generator for stock acronyms.
            out.append(to_b2mml_pascal(p))
    return "".join(out)


class MyOrgBaseModel(B2mmlBaseModel):
    model_config = ConfigDict(
        alias_generator=my_pascal,
        populate_by_name=True,
    )


class MyMaterialDefinition(MyOrgBaseModel, MaterialDefinition):
    sku_code: str | None = None         # → "SKUCode"
    erp_part_number: str | None = None  # → "ERPPartNumber"
```

The composition above mixes your local base with the upstream `MaterialDefinition`. Pydantic merges configs and field sets along the MRO.

## 3. Validators for business rules

Pydantic v2 field- and model-level validators work as usual:

```python
from datetime import datetime
from pydantic import field_validator, model_validator
from pyb2mml import MaterialLot

class FoodSafetyMaterialLot(MaterialLot):
    expiry_date: datetime | None = None

    @field_validator("id")
    @classmethod
    def id_must_start_with_lot(cls, v: str) -> str:
        if not v.startswith("LOT-"):
            raise ValueError("Material lot IDs must start with 'LOT-'")
        return v

    @model_validator(mode="after")
    def expiry_after_effective_start(self) -> "FoodSafetyMaterialLot":
        if self.effective_start_date and self.expiry_date:
            if self.expiry_date <= self.effective_start_date:
                raise ValueError("expiry_date must be after effective_start_date")
        return self
```

Validators run on both construction (`FoodSafetyMaterialLot(...)`) and parsing (`model_validate_json(...)`), so they apply whether the data comes from your code or from a B2MML-JSON payload.

## 4. Adding a new domain module

For something the standard doesn't cover — ISA-88 recipes, vendor-specific telemetry, your company's custom asset taxonomy — create a sibling module.

```python
# my_mom/isa88.py
from __future__ import annotations
from pyb2mml.identity import ISA95Entity, Identifiable
from pyb2mml.primitives import Quantity

class Recipe(ISA95Entity):
    """ISA-88 Master Recipe (informal sketch)."""
    operations_definition_id: str | None = None
    formula: list["FormulaCategory"] = []

class FormulaCategory(Identifiable):
    """A category of formula values (process inputs, outputs, parameters)."""
    formula_entry: list["FormulaEntry"] = []

class FormulaEntry(Identifiable):
    material_definition_id: str | None = None
    quantity: Quantity | None = None
```

Your domain classes get the alias generator, `populate_by_name`, and the `Identifiable`/`ISA95Entity` lifecycle fields for free.

## 5. Replacing a primitive

`pyb2mml.primitives.Quantity` is intentionally small. If you need the full B2MML quantity (with currency code, list-agency ID, language ID), subclass:

```python
from pydantic import Field
from pyb2mml import Quantity

class FullQuantity(Quantity):
    unit_code_list_agency_id: str | None = None
    unit_code_list_agency_name: str | None = None
    unit_code_list_id: str | None = None
    currency_id: str | None = None
    currency_code_list_version_id: str | None = None
```

Then use `FullQuantity` wherever your subclasses expect a quantity. The alias generator handles the long names automatically (`unit_code_list_agency_id` → `"UnitCodeListAgencyID"`).

## What NOT to do

- **Don't override `model_config` without preserving `alias_generator` and `populate_by_name`.** If you do, B2MML-JSON round-trip breaks for your subclass. Either inherit, or use `model_config = ConfigDict(alias_generator=to_b2mml_pascal, populate_by_name=True, ...your additions)`.
- **Don't put XML-specific logic in the models.** This library is wire-format-agnostic on purpose. If you build an XML codec, keep it in a separate module that walks instances and reads/writes XML — don't tangle XML metadata into the field definitions.
- **Don't duplicate the resource quartet.** If you find yourself writing four parallel classes for a new resource type, you're probably re-inventing what's already in `personnel.py` / `equipment.py` / etc. Look for an existing one to extend instead.
