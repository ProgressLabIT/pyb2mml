"""ISA-95 Equipment model.

ISA-95.00.02 §6 defines the equipment object family — *equipment* being the
durable physical resources that perform manufacturing operations (reactors,
ovens, conveyors, robots, fillers, …). The model mirrors the Personnel one:

    EquipmentClass         — a category (e.g. "Fill machine").
    Equipment              — a specific instance, placed at an equipment
                             level (Site → … → ControlModule).
    EquipmentClassProperty — class-level property definition.
    EquipmentProperty      — instance-level property value.

ISA-95 also distinguishes *equipment* (what does the work) from *physical
asset* (the durable thing the work is done with). See ``physical_asset.py``
for the asset side and the :class:`EquipmentAssetMapping` that links them.
"""

from __future__ import annotations

from pyb2mml.enums import EquipmentLevel
from pyb2mml.identity import ISA95Entity, Identifiable, Property


class EquipmentClassProperty(Property):
    """Property defined at the :class:`EquipmentClass` level."""


class EquipmentProperty(Property):
    """Property value attached to a specific :class:`Equipment`."""

    equipment_class_property_id: str | None = None


class EquipmentAssetMapping(Identifiable):
    """Binding between a :class:`Equipment` instance and a
    :class:`~pyb2mml.physical_asset.PhysicalAsset`.

    The same equipment role can be fulfilled by different physical assets
    over time (e.g. swap reactor B-104 for reactor B-105 after maintenance);
    the mapping records which asset is currently playing the role.
    """

    equipment_id: str
    physical_asset_id: str


class EquipmentClass(ISA95Entity):
    """A category of equipment (ISA-95.00.02 §6.2)."""

    equipment_class_base_id: str | None = None
    equipment_source_id: list[str] = []
    equipment_level: EquipmentLevel | None = None
    """Where in the equipment hierarchy this class sits."""

    equipment_class_property: list[EquipmentClassProperty] = []
    equipment_class_child: list[str] = []
    """IDs of sub-classes — equipment classes form a tree."""

    test_specification_id: list[str] = []


class Equipment(ISA95Entity):
    """A specific equipment instance (ISA-95.00.02 §6.3)."""

    equipment_level: EquipmentLevel | None = None
    equipment_class_id: list[str] = []
    equipment_property: list[EquipmentProperty] = []

    equipment_child: list[str] = []
    """IDs of equipment children — equipment forms a containment tree
    matching the hierarchy level (e.g. a Unit contains EquipmentModules)."""

    physical_asset_id: list[str] = []
    """Physical assets currently fulfilling this equipment role."""

    equipment_asset_mapping: list[EquipmentAssetMapping] = []
    test_specification_id: list[str] = []
