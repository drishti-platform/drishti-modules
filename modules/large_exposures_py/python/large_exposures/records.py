# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""A row as the maths takes it: the one reading of a counterparty, an exposure and the capital row, for the lake's tables (``le-counterparties``,
``le-exposures``, ``le-capital``), the Playground's grids and the command line alike. A row that cannot be read is refused in words naming it."""
from __future__ import annotations

import math

from .maths import Capital, Counterparty, Exposure

#: the columns of each input kind (without the system columns) in the order a grid shows them
COUNTERPARTY_FIELDS = ("COUNTERPARTY_ID", "NAME", "LEI", "PARENT_ID", "VOTING_SHARE", "CONTROL_INDICATOR", "REVENUE_SHARE", "DEPENDENCE_INDICATOR",
                       "CONNECTION_NOTE", "SIB_STATUS", "EXEMPT_CODE", "COUNTRY", "INDUSTRY_SYSTEM", "INDUSTRY_CODE")
EXPOSURE_FIELDS = ("EXPOSURE_ID", "COUNTERPARTY_ID", "EXPOSURE_TYPE", "BOOK", "AMOUNT", "CCF_CATEGORY", "NETTING_SET_ID", "EAD_SUPPLIED", "CRM_TYPE",
                   "CRM_AMOUNT", "CRM_PROVIDER_ID", "CRM_ELIGIBLE", "CRM_ORIGINAL_YEARS", "CRM_RESIDUAL_YEARS", "RESIDUAL_YEARS", "EXEMPT_CODE")
CAPITAL_FIELDS = ("CAPITAL_ID", "TIER1", "INSTITUTION_TYPE")
NUMBERS = {"VOTING_SHARE", "REVENUE_SHARE", "AMOUNT", "EAD_SUPPLIED", "CRM_AMOUNT", "CRM_ORIGINAL_YEARS", "CRM_RESIDUAL_YEARS", "RESIDUAL_YEARS", "TIER1"}
FLAGS = {"CRM_ELIGIBLE"}


class RecordError(ValueError):
    """A refusal in words: a row cannot be read (it names the row and the column)."""


def columns(row: dict) -> dict:
    """A row given with record fields (``exposure-type``) or with column names (``EXPOSURE_TYPE``), keyed by the column names."""
    return {str(k).upper().replace("-", "_"): v for k, v in row.items()}


def field(name: str) -> str:
    """A column's name as a field of a records parameter (``EXPOSURE_TYPE`` is ``exposure-type``)."""
    return name.lower().replace("_", "-")


def text(row: dict, key: str, upper: bool = True) -> str:
    v = row.get(key)
    s = "" if v is None else str(v).strip()
    return s.upper() if upper else s


def number(row: dict, key: str, where: str, default: float | None = 0.0) -> float | None:
    v = row.get(key)
    if v is None or v == "":
        return default
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise RecordError(f"{where}: {key} must be a number (found {v!r}) [LEX-D14]") from None
    if not math.isfinite(x):
        raise RecordError(f"{where}: {key} must be a finite number (found {v!r}) [LEX-D15]")
    return x


def flag(row: dict, key: str, default: bool) -> bool:
    v = row.get(key)
    if v is None or v == "":
        return default
    if isinstance(v, str):
        return v.strip().lower() in ("true", "yes", "y", "1")
    return bool(v)


def counterparty_of(row: dict, where: str = "the counterparty") -> Counterparty:
    r = columns(row)
    cid = text(r, "COUNTERPARTY_ID", False)
    if not cid:
        raise RecordError(f"{where}: give the counterparty (COUNTERPARTY_ID) [LEX-D18]")
    where = f"counterparty {cid}"
    return Counterparty(cid, text(r, "NAME", False) or cid, text(r, "LEI", False), text(r, "PARENT_ID", False), number(r, "VOTING_SHARE", where, None),
                        text(r, "CONTROL_INDICATOR"), number(r, "REVENUE_SHARE", where, None), text(r, "DEPENDENCE_INDICATOR"),
                        text(r, "CONNECTION_NOTE", False), text(r, "SIB_STATUS") or "NONE", text(r, "EXEMPT_CODE"), text(r, "COUNTRY"),
                        text(r, "INDUSTRY_SYSTEM", False), text(r, "INDUSTRY_CODE", False))


def exposure_of(row: dict, where: str = "the exposure") -> Exposure:
    r = columns(row)
    eid = text(r, "EXPOSURE_ID", False) or where
    where = f"exposure {eid}"
    return Exposure(eid, text(r, "COUNTERPARTY_ID", False), text(r, "EXPOSURE_TYPE"), number(r, "AMOUNT", where), text(r, "BOOK") or "BANKING",
                    text(r, "CCF_CATEGORY"), text(r, "NETTING_SET_ID", False), number(r, "EAD_SUPPLIED", where, None), text(r, "CRM_TYPE") or "NONE",
                    number(r, "CRM_AMOUNT", where), text(r, "CRM_PROVIDER_ID", False), flag(r, "CRM_ELIGIBLE", True),
                    number(r, "CRM_ORIGINAL_YEARS", where, None), number(r, "CRM_RESIDUAL_YEARS", where, None), number(r, "RESIDUAL_YEARS", where, None),
                    text(r, "EXEMPT_CODE"))


def capital_of(row: dict, where: str = "the capital row") -> Capital:
    r = columns(row)
    return Capital(text(r, "CAPITAL_ID", False) or "T1", number(r, "TIER1", where), text(r, "INSTITUTION_TYPE") or "DSIB")


def counterparty_row(c: Counterparty) -> dict:
    return {"COUNTERPARTY_ID": c.cp_id, "NAME": c.name, "LEI": c.lei or None, "PARENT_ID": c.parent or None, "VOTING_SHARE": c.voting_share,
            "CONTROL_INDICATOR": c.control or None, "REVENUE_SHARE": c.revenue_share, "DEPENDENCE_INDICATOR": c.dependence or None,
            "CONNECTION_NOTE": c.note or None, "SIB_STATUS": c.sib, "EXEMPT_CODE": c.exempt or None, "COUNTRY": c.country or None,
            "INDUSTRY_SYSTEM": c.industry_system or None, "INDUSTRY_CODE": c.industry_code or None}
