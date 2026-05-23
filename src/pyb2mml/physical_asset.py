"""ISA-95 Physical Asset model.

A *physical asset* is the durable, accountable physical object — the
serial-numbered reactor itself, the truck, the pump — as opposed to the
*equipment role* it currently plays. Asset accounting (depreciation,
maintenance plans, capital records) lives on the asset; production
behaviour lives on the equipment that the asset implements.

The class shape is identical to :mod:`pyb2mml.equipment`. See
:class:`~pyb2mml.equipment.EquipmentAssetMapping` for the link between
the two.
"""

from __future__ import annotations

from pyb2mml.identity import ISA95Entity, Property


class PhysicalAssetClassProperty(Property):
    """Property defined at the :class:`PhysicalAssetClass` level."""


class PhysicalAssetProperty(Property):
    """Property value attached to a specific :class:`PhysicalAsset`."""

    physical_asset_class_property_id: str | None = None


class PhysicalAssetClass(ISA95Entity):
    """A category of physical asset."""

    physical_asset_class_base_id: str | None = None
    physical_asset_source_id: list[str] = []
    physical_asset_class_property: list[PhysicalAssetClassProperty] = []
    physical_asset_class_child: list[str] = []
    test_specification_id: list[str] = []


class PhysicalAsset(ISA95Entity):
    """A specific physical asset instance."""

    physical_asset_class_id: list[str] = []
    physical_asset_property: list[PhysicalAssetProperty] = []
    physical_asset_child: list[str] = []
    test_specification_id: list[str] = []
