"""Tests for the recursive Property pattern shared across resource types."""

from __future__ import annotations

from decimal import Decimal

from pyb2mml import (
    EquipmentProperty,
    MaterialDefinitionProperty,
    MaterialLotProperty,
    PersonProperty,
    PhysicalAssetProperty,
    Property,
    Quantity,
)


def test_property_can_carry_string_value() -> None:
    p = Property(id="Color", value="Red", property_type="string")
    assert p.value == "Red"
    assert p.property_type == "string"


def test_property_can_carry_quantity_value() -> None:
    p = Property(
        id="MassFraction",
        value=Quantity(quantity_string=Decimal("0.85"), unit_of_measure="kg/kg"),
        property_type="decimal",
    )
    assert isinstance(p.value, Quantity)
    assert p.value.unit_of_measure == "kg/kg"


def test_property_supports_recursive_sub_properties() -> None:
    p = Property(
        id="Composition",
        sub_properties=[
            Property(id="WaterContent", value="3.2", property_type="decimal"),
            Property(id="DryMatter", value="96.8", property_type="decimal"),
        ],
    )
    assert len(p.sub_properties) == 2
    assert p.sub_properties[0].value == "3.2"


def test_per_domain_property_classes_inherit_property_shape() -> None:
    """Each resource type defines its own Property subclass that inherits
    the same value/value_type/sub_properties shape."""

    examples = [
        PersonProperty(id="Skill", value="Welding"),
        EquipmentProperty(id="MaxTemp", value="450", property_type="decimal"),
        PhysicalAssetProperty(id="SerialNumber", value="SN-12345"),
        MaterialDefinitionProperty(id="Color", value="Red"),
        MaterialLotProperty(id="QAStatus", value="Pass"),
    ]

    for prop in examples:
        # All should expose the Property fields
        assert hasattr(prop, "value")
        assert hasattr(prop, "property_type")
        assert hasattr(prop, "sub_properties")
        # And the Identifiable base
        assert hasattr(prop, "id")
        assert hasattr(prop, "description")


def test_instance_property_links_to_class_property() -> None:
    pp = PersonProperty(
        id="Skill", value="Welding", personnel_class_property_id="OPERATOR.Skill"
    )
    assert pp.personnel_class_property_id == "OPERATOR.Skill"


def test_property_b2mml_json_roundtrip() -> None:
    incoming = {
        "ID": "ShelfLife",
        "Value": "180",
        "PropertyType": "integer",
        "SubProperties": [
            {"ID": "Unit", "Value": "days", "PropertyType": "string"},
        ],
    }
    p = Property.model_validate(incoming)
    assert p.value == "180"
    assert p.sub_properties[0].value == "days"

    dumped = p.model_dump(by_alias=True, exclude_none=True, exclude_defaults=True)
    assert dumped["ID"] == "ShelfLife"
    assert dumped["SubProperties"][0]["Value"] == "days"
