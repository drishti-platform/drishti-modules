# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The parameters of the large exposures maths, read from python/large_exposures/le-parameters.yaml (the one source; every value there cites its
paragraph of OSFI Guideline B-2 or of the CAR section B-2 points to, and Drishti's own entries say so). ``Rules`` answers what the maths asks (a
threshold, a limit, a credit conversion factor, an exemption's words) and refuses in words what the file does not cover: an unknown CCF category,
exemption code or kind of mitigation is never given a default."""
from __future__ import annotations

import copy
import math
from pathlib import Path

PARAMETERS = "le-parameters.yaml"
KNOWN = ("reporting_threshold", "limit_general", "sib_limits", "largest_n", "interdependence_investigation", "control_voting_share",
         "dependence_revenue_share", "ccf_floor", "ccf", "crm_maturity", "crm_types", "exemptions", "exempt_links", "exposure_types",
         "sib_indicator", "what_if")
#: the scalar parameters a what-if may change (the Playground's parameter cells), with their allowed range
WHAT_IF = {"reporting_threshold": (0.01, 0.5), "limit_general": (0.01, 1.0)}
INSTITUTIONS = ("DSIB", "GSIB")


class ParamsError(ValueError):
    """A refusal in words: the parameter file is missing or incomplete, or a row names something the file does not cover."""


def default_path() -> Path:
    p = Path(__file__).resolve().parent / PARAMETERS
    if not p.is_file():
        raise ParamsError(f"{PARAMETERS} was not found beside the large_exposures package")
    return p


def load_table(path=None) -> dict:
    try:
        import yaml
    except ImportError:
        raise ParamsError("reading the parameter file needs PyYAML in the worker's Python (it is not installed there)") from None
    p = Path(path) if path else default_path()
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8"))
    except OSError as e:
        raise ParamsError(f"the parameter file {p} cannot be read: {e}") from None


class Rules:
    """The large exposures parameters as the maths uses them."""

    def __init__(self, table: dict):
        self.table = table
        self.changed: dict = {}                       # what-if values: id -> the file's value it replaces
        for key in table:
            if key not in ("version", "edition", "parameters", "not_in_this_release"):
                raise ParamsError(f"the parameter file has an unknown key {key!r}")
        self.version = int(table["version"])
        self.entries = {}
        for e in table["parameters"]:
            pid = e.get("id")
            if pid not in KNOWN:
                raise ParamsError(f"the parameter file has an unknown entry {pid!r}; known: {', '.join(KNOWN)}")
            cited = str(e.get("b2", "")).startswith(("B-2 ¶", "OSFI930")) or str(e.get("car", "")).startswith("CAR ")
            if not cited and e.get("ours") is not True:
                raise ParamsError(f"the parameter {pid} cites neither a paragraph of Guideline B-2 (b2: 'B-2 ¶...') nor of CAR (car: 'CAR ...'), "
                                  "and is not marked ours: a value without its source is not used")
            self.entries[pid] = e
        missing = [k for k in KNOWN if k not in self.entries]
        if missing:
            raise ParamsError(f"the parameter file lacks {', '.join(missing)}")
        for kind in INSTITUTIONS:
            if set(self.e("sib_limits").get(kind) or {}) != {"GSIB", "DSIB"}:
                raise ParamsError(f"sib_limits must give {kind}'s limits against GSIB and DSIB")

    @classmethod
    def load(cls, path=None) -> "Rules":
        return cls(load_table(path))

    def with_values(self, values: dict) -> "Rules":
        """The same parameters with some scalars changed for one what-if (``{id: value}``, ids of ``WHAT_IF``); the file is not touched."""
        table = copy.deepcopy(self.table)
        old = {}
        for pid, v in values.items():
            if pid not in WHAT_IF:
                raise ParamsError(f"the parameter {pid!r} cannot be changed for a what-if; these can: {', '.join(WHAT_IF)}")
            try:
                x = float(v)
            except (TypeError, ValueError):
                raise ParamsError(f"the what-if value of {pid} must be a number (found {v!r})") from None
            low, high = WHAT_IF[pid]
            if not math.isfinite(x) or not low <= x <= high:
                raise ParamsError(f"the what-if value of {pid} must be between {low:g} and {high:g} (found {v!r})")
            entry = next(e for e in table["parameters"] if e.get("id") == pid)
            if float(entry["value"]) != x:
                old[pid] = float(entry["value"])
                entry["value"] = x
        out = Rules(table)
        out.changed = old
        return out

    def e(self, pid: str) -> dict:
        try:
            return self.entries[pid]
        except KeyError:
            raise ParamsError(f"the parameter table has no entry {pid!r}") from None

    def value(self, pid: str) -> float:
        return float(self.e(pid)["value"])

    def ref(self, pid: str) -> str:
        """The paragraph of an entry as a page shows it: B-2's, then CAR's."""
        e = self.e(pid)
        parts = [str(e[k]) for k in ("b2", "car") if e.get(k)]
        return "; ".join(parts) if parts else "Drishti's own (not a regulatory value)"

    # --- scalars --------------------------------------------------------------------------------------------------------------------------
    @property
    def threshold(self) -> float:
        return self.value("reporting_threshold")

    @property
    def limit(self) -> float:
        return self.value("limit_general")

    @property
    def largest(self) -> int:
        return int(self.value("largest_n"))

    @property
    def investigate(self) -> float:
        return self.value("interdependence_investigation")

    @property
    def control_share(self) -> float:
        return self.value("control_voting_share")

    @property
    def dependence_share(self) -> float:
        return self.value("dependence_revenue_share")

    @property
    def ccf_floor(self) -> float:
        return self.value("ccf_floor")

    # --- tables ---------------------------------------------------------------------------------------------------------------------------
    def limit_for(self, institution: str, sib: int) -> tuple[float, str]:
        """The limit on one counterparty or group (a fraction of Tier 1) and its paragraph: the reporting bank's kind against the group's most
        systemic member (``sib`` 2: a G-SIB, 1: a Canadian D-SIB, 0: neither)."""
        if institution not in INSTITUTIONS:
            raise ParamsError(f"the institution type must be DSIB or GSIB (found {institution!r}) [LEX-D17]")
        if sib == 0:
            return self.limit, "B-2 ¶7.1.3" if institution == "GSIB" else "B-2 ¶7.2.2"
        against = "GSIB" if sib == 2 else "DSIB"
        para = {("GSIB", "GSIB"): "B-2 ¶7.1.1", ("GSIB", "DSIB"): "B-2 ¶7.1.2"}.get((institution, against), "B-2 ¶7.2.1")
        return float(self.e("sib_limits")[institution][against]), para

    def ccf(self, category: str) -> float:
        table = self.e("ccf")
        c = table.get(category)
        if not isinstance(c, dict):
            known = [k for k, v in table.items() if isinstance(v, dict)]
            raise ParamsError(f"the CCF category {category or '(blank)'!r} is not in the table; known: {', '.join(known)} [LEX-D02]")
        return float(c["value"])

    def ccf_categories(self) -> list[str]:
        return [k for k, v in self.e("ccf").items() if isinstance(v, dict)]

    def exemption(self, code: str) -> str:
        words = self.e("exemptions").get(code)
        if not isinstance(words, str):
            known = [k for k in self.e("exemptions") if k[:2] == "14"]
            raise ParamsError(f"the exemption code {code!r} is not one of B-2 ¶14: {', '.join(known)} [LEX-D09]")
        return words

    def exemption_codes(self) -> list[str]:
        return [k for k in self.e("exemptions") if k[:2] == "14"]

    def exempt_link(self, code: str) -> bool:
        return code in [str(x) for x in self.e("exempt_links")["value"]]

    def crm_kinds(self) -> list[str]:
        return [str(x) for x in self.e("crm_types")["kinds"]]

    def substitutes(self, kind: str) -> bool:
        return kind in [str(x) for x in self.e("crm_types")["substitute"]]

    def exposure_types(self) -> list[str]:
        return [k for k, v in self.e("exposure_types").items() if isinstance(v, dict)]

    def column_of(self, etype: str) -> str:
        return str(self.e("exposure_types")[etype]["column"])

    def sib_indicator(self, status: str) -> int:
        table = self.e("sib_indicator")["value"]
        if status not in table:
            raise ParamsError(f"SIB_STATUS must be NONE, DSIB or GSIB (found {status!r}) [LEX-D10]")
        return int(table[status])

    @property
    def maturity(self) -> dict:
        return self.e("crm_maturity")
