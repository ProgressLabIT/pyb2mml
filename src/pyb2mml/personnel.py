"""ISA-95 Personnel model.

ISA-95.00.02 §5 defines four personnel objects:

    PersonnelClass         — a group of persons with shared properties.
    Person                 — an individual (or role) participating in the
                             enterprise's operations.
    PersonnelClassProperty — a property defined at the class level.
    PersonProperty         — a property value carried by an individual,
                             optionally referencing the class-level definition.

A PersonnelClass holds Properties that describe what *kinds* of attributes
all members have (e.g. "ShiftSchedule", "Certification"). A Person carries
PersonProperty values that fill those slots. PersonProperty references
the matching PersonnelClassProperty via ``personnel_class_property_id``.
"""

from __future__ import annotations

from pyb2mml.identity import ISA95Entity, Property


class PersonnelClassProperty(Property):
    """Property defined at the :class:`PersonnelClass` level."""


class PersonProperty(Property):
    """Property value attached to a :class:`Person`.

    The ``personnel_class_property_id`` field links the instance value
    back to the class-level definition that gave it meaning.
    """

    personnel_class_property_id: str | None = None


class PersonnelClass(ISA95Entity):
    """A group of persons with shared properties (ISA-95.00.02 §5.2)."""

    personnel_class_base_id: str | None = None
    """Optional reference to a parent class (single inheritance)."""

    person_source_id: list[str] = []
    """IDs of source persons in upstream systems (e.g. HR records)."""

    personnel_class_property: list[PersonnelClassProperty] = []
    """Properties whose values are filled in per-person."""

    test_specification_id: list[str] = []
    """Qualification tests applicable to members of this class."""


class Person(ISA95Entity):
    """An individual (or role) in the enterprise (ISA-95.00.02 §5.3)."""

    person_name: str | None = None
    personnel_class_id: list[str] = []
    """Classes this person belongs to (multi-class membership allowed)."""

    person_property: list[PersonProperty] = []
    test_specification_id: list[str] = []
