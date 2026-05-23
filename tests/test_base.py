"""Unit tests for the alias generator and base model behaviour."""

from __future__ import annotations

import pytest

from pyb2mml import B2mmlBaseModel, to_b2mml_pascal


@pytest.mark.parametrize(
    "snake,pascal",
    [
        ("id", "ID"),
        ("material_definition_id", "MaterialDefinitionID"),
        ("quantity", "Quantity"),
        ("effective_start_date", "EffectiveStartDate"),
        ("member_equipment_id", "MemberEquipmentID"),
        ("mom_function_type", "MOMFunctionType"),
        ("bod_type", "BODType"),
        ("rnc_property_type", "RNCPropertyType"),
        ("grecipe_header_type", "GRecipeHeaderType"),
        ("batchml_extensions", "BatchMLExtensions"),
        ("hierarchy_scope", "HierarchyScope"),
        ("material_class_id", "MaterialClassID"),
        # Python-keyword trailing-underscore convention
        ("class_", "Class"),
        # Multiple underscores collapse correctly
        ("op_personnel_specification_property", "OpPersonnelSpecificationProperty"),
    ],
)
def test_to_b2mml_pascal(snake: str, pascal: str) -> None:
    assert to_b2mml_pascal(snake) == pascal


def test_populate_by_name_allows_both_styles() -> None:
    class Foo(B2mmlBaseModel):
        first_name: str
        last_name: str

    # Python-style construction
    a = Foo(first_name="Ada", last_name="Lovelace")
    # B2MML-alias construction
    b = Foo(FirstName="Ada", LastName="Lovelace")

    assert a.first_name == b.first_name == "Ada"
    assert a.last_name == b.last_name == "Lovelace"


def test_dump_by_alias_uses_b2mml_naming() -> None:
    class Foo(B2mmlBaseModel):
        first_name: str
        last_name: str

    f = Foo(first_name="Ada", last_name="Lovelace")
    assert f.model_dump(by_alias=True) == {"FirstName": "Ada", "LastName": "Lovelace"}
    assert f.model_dump() == {"first_name": "Ada", "last_name": "Lovelace"}


def test_acronym_roundtrip() -> None:
    class Thing(B2mmlBaseModel):
        id: str
        mom_function_type: str | None = None

    incoming = {"ID": "T-1", "MOMFunctionType": "Production"}
    t = Thing.model_validate(incoming)
    assert t.id == "T-1"
    assert t.mom_function_type == "Production"
    assert t.model_dump(by_alias=True, exclude_none=True) == incoming
