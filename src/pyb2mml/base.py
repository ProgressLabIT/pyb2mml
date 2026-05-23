"""Common base class for every ISA-95 entity in this library.

Every concrete model in ``pyb2mml`` inherits — directly or transitively —
from :class:`B2mmlBaseModel`. The base does two things:

1. Sets a Pydantic ``alias_generator`` that converts snake_case Python field
   names into the PascalCase names B2MML/ISA-95 use on the wire. This means
   ``MaterialLot(id="LOT-1")`` round-trips with SAP DM, Plex, Proficy, and
   other B2MML-conformant systems without writing per-field aliases.
2. Sets ``populate_by_name=True`` so you can construct models using either
   the Python field name (``id=``) or the B2MML alias (``ID=``).

The alias generator is acronym-aware: ``ID``, ``BOD``, ``MOM``, ``RNC``, and
``QA`` stay uppercase, ``GRecipe`` stays mixed-case. These are the only
deviations from regular PascalCase in the MESA naming convention; if a
future MESA release introduces another, append it to ``_ACRONYMS`` or
``_SPECIAL`` and every class picks up the new alias automatically.

See ``docs/03-property-pattern.md`` for the architectural reasoning.
"""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


# Tokens that should remain ALL-UPPERCASE in B2MML PascalCase.
_ACRONYMS: frozenset[str] = frozenset({"id", "bod", "mom", "rnc", "qa"})

# Tokens with non-standard mixed-case spelling in the B2MML JSON Schema.
_SPECIAL: dict[str, str] = {
    "grecipe": "GRecipe",
    "batchml": "BatchML",
}


def to_b2mml_pascal(field_name: str) -> str:
    """Convert a snake_case Python field name to its B2MML PascalCase alias.

    >>> to_b2mml_pascal("id")
    'ID'
    >>> to_b2mml_pascal("material_definition_id")
    'MaterialDefinitionID'
    >>> to_b2mml_pascal("mom_function_type")
    'MOMFunctionType'
    >>> to_b2mml_pascal("grecipe_header_type")
    'GRecipeHeaderType'
    """
    parts = field_name.rstrip("_").split("_")
    out: list[str] = []
    for part in parts:
        if not part:
            continue
        if part in _SPECIAL:
            out.append(_SPECIAL[part])
        elif part in _ACRONYMS:
            out.append(part.upper())
        else:
            out.append(part[:1].upper() + part[1:])
    return "".join(out)


class B2mmlBaseModel(BaseModel):
    """Root base for every ISA-95 entity in :mod:`pyb2mml`.

    Subclasses inherit:

    * Automatic snake_case ↔ PascalCase B2MML alias generation, so
      ``model_dump(by_alias=True)`` produces canonical B2MML-JSON and
      ``model_validate({"ID": ...})`` accepts incoming B2MML payloads.
    * ``populate_by_name=True`` to allow Python-native construction
      (``cls(id=..., description=[...])``) alongside alias-based.

    Override ``model_config`` on a subclass to add more behaviour
    (validators, ``extra='forbid'``, etc.) — Pydantic merges the configs.
    """

    model_config = ConfigDict(
        alias_generator=to_b2mml_pascal,
        populate_by_name=True,
    )
