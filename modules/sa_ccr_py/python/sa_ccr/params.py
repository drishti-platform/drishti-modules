# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The parameters of the SA-CCR maths, read from python/sa_ccr/saccr-parameters.yaml (the one source; every value there cites its OSFI CAR
Chapter 7 paragraph or its Basel CRE52 paragraph, and Drishti's own entries say so). ``Rules`` answers what the maths asks (alpha, a supervisory
factor, a correlation, an option volatility, an MPOR floor) and refuses in words what the table does not cover: an unknown asset class,
subclass or commodity type is never given a default."""
from __future__ import annotations

import math
from pathlib import Path

PARAMETERS = "saccr-parameters.yaml"
ASSET_CLASSES = ("IR", "FX", "CREDIT", "EQUITY", "COMMODITY")


class ParamsError(ValueError):
    """A refusal in words: the parameter file is missing or incomplete, or a row names something the table does not cover."""


def default_path() -> Path:
    """The parameter file, beside the package (its one home: the worker's copy of the package carries it)."""
    p = Path(__file__).resolve().parent / PARAMETERS
    if not p.is_file():
        raise ParamsError(f"{PARAMETERS} was not found beside the sa_ccr package")
    return p


def load_table(path=None) -> dict:
    """The parameter file as a dict (``version``, ``edition``, ``parameters``); PyYAML reads it."""
    try:
        import yaml
    except ImportError:
        raise ParamsError("reading the parameter file needs PyYAML in the worker's Python (it is not installed there)") from None
    p = Path(path) if path else default_path()
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8"))
    except OSError as e:
        raise ParamsError(f"the parameter file {p} cannot be read: {e}") from None


KNOWN = ("alpha", "cap_at_unmargined", "multiplier_floor", "supervisory_duration_rate", "time", "mpor_floors", "margined_maturity_factor",
         "ir_maturity_buckets", "ir_bucket_correlations", "basis_factor", "volatility_factor", "cdo_delta", "supervisory_table", "proxy")

#: the scalar parameters a what-if may change (the Playground's parameter cells), with their allowed range
WHAT_IF = {"alpha": (1.0, 3.0), "multiplier_floor": (0.0, 1.0), "supervisory_duration_rate": (0.0001, 0.5)}


class Rules:
    """The SA-CCR parameters as the maths uses them."""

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
            cited = str(e.get("osfi", "")).startswith("Ch.7 para") or str(e.get("basel", "")).startswith("CRE52")
            if not cited and e.get("ours") is not True:
                raise ParamsError(f"the parameter {pid} cites neither an OSFI CAR Chapter 7 paragraph (osfi: 'Ch.7 para ...') nor a Basel paragraph "
                                  "(basel: 'CRE52...'), and is not marked ours: a value without its source is not used")
            self.entries[pid] = e
        missing = [k for k in KNOWN if k not in self.entries]
        if missing:
            raise ParamsError(f"the parameter file lacks {', '.join(missing)}")

    @classmethod
    def load(cls, path=None) -> "Rules":
        return cls(load_table(path))

    def with_values(self, values: dict) -> "Rules":
        """The same parameters with some scalars changed for one what-if (``{id: value}``, ids of ``WHAT_IF``); the file is not touched."""
        import copy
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
        """The paragraph of an entry as a page shows it: OSFI's, then Basel's."""
        e = self.e(pid)
        parts = [str(e[k]) for k in ("osfi", "basel") if e.get(k)]
        return "; ".join(parts) if parts else "Drishti's own (not a regulatory value)"

    # --- scalars -------------------------------------------------------------------------------------------------------------------
    @property
    def alpha(self) -> float:
        return self.value("alpha")

    @property
    def cap(self) -> bool:
        return bool(self.e("cap_at_unmargined")["value"])

    @property
    def floor(self) -> float:
        return self.value("multiplier_floor")

    @property
    def sd_rate(self) -> float:
        return self.value("supervisory_duration_rate")

    @property
    def year_days(self) -> float:
        return float(self.e("time")["business_days_per_year"])

    @property
    def min_years(self) -> float:
        """The 10-business-day floor in years (10 / 250)."""
        t = self.e("time")
        return float(t["min_business_days"]) / float(t["business_days_per_year"])

    @property
    def margined_mf(self) -> float:
        return self.value("margined_maturity_factor")

    def factor_of(self, ttype: str) -> float:
        """The SF multiplier of a transaction type: 0.5 for a basis transaction, 5 for a volatility transaction, else 1."""
        if ttype == "BASIS":
            return self.value("basis_factor")
        if ttype == "VOLATILITY":
            return self.value("volatility_factor")
        return 1.0

    # --- the supervisory table -----------------------------------------------------------------------------------------------------
    def _class(self, asset_class: str) -> dict:
        t = self.e("supervisory_table")
        if asset_class not in ASSET_CLASSES:
            raise ParamsError(f"asset class {asset_class!r} is not one of {', '.join(ASSET_CLASSES)} (CAR Ch.7 para 162, Table 2)")
        return t[asset_class]

    def _sub(self, asset_class: str, subclass: str, is_index: bool) -> tuple[float, float, float]:
        """(SF, rho, sigma) of one asset class and subclass; rho is 0 where the class has none."""
        c = self._class(asset_class)
        if asset_class in ("IR", "FX"):
            return float(c["sf"]), 0.0, float(c["sigma"])
        if asset_class == "CREDIT":
            part = c["index" if is_index else "single"]
            ratings = part["sf"]
            if subclass not in ratings:
                kind = "an index: IG or SG" if is_index else "a single name: a rating AAA, AA, A, BBB, BB, B or CCC"
                raise ParamsError(f"credit subclass {subclass!r} is not {kind} (CAR Ch.7 para 162, Table 2)")
            return float(ratings[subclass]), float(part["rho"]), float(part["sigma"])
        if asset_class == "EQUITY":
            part = c["index" if is_index else "single"]
            return float(part["sf"]), float(part["rho"]), float(part["sigma"])
        subs = c["subclasses"]
        if subclass not in subs:
            raise ParamsError(f"commodity subclass {subclass!r} is not one of {', '.join(subs)} (CAR Ch.7 para 162, Table 2)")
        return float(subs[subclass]["sf"]), float(c["rho"]), float(subs[subclass]["sigma"])

    def sf(self, asset_class: str, subclass: str = "", is_index: bool = False) -> float:
        return self._sub(asset_class, subclass, is_index)[0]

    def rho(self, asset_class: str, subclass: str = "", is_index: bool = False) -> float:
        return self._sub(asset_class, subclass, is_index)[1]

    def sigma(self, asset_class: str, subclass: str = "", is_index: bool = False) -> float:
        return self._sub(asset_class, subclass, is_index)[2]

    def commodity_hedging_sets(self) -> list:
        return list(self._class("COMMODITY")["hedging_sets"])

    # --- interest rate buckets -----------------------------------------------------------------------------------------------------
    def ir_bucket(self, end_years: float) -> int:
        lo, hi = (float(x) for x in self.e("ir_maturity_buckets")["bounds_years"])
        return 1 if end_years < lo else (2 if end_years <= hi else 3)

    def ir_correlations(self) -> tuple[float, float, float, bool]:
        c = self.e("ir_bucket_correlations")
        return float(c["b1b2"]), float(c["b2b3"]), float(c["b1b3"]), bool(c.get("offset", True))

    # --- MPOR ------------------------------------------------------------------------------------------------------------------------
    def mpor_floor(self, cleared: bool, trades: int, illiquid: bool, disputes: int) -> float:
        m = self.e("mpor_floors")
        f = float(m["cleared"] if cleared else m["bilateral"])
        if trades > int(m["large_netting_set_trades"]) or illiquid:
            f = max(f, float(m["large_or_illiquid"]))
        if disputes > int(m["disputes_over"]):
            f *= float(m["dispute_factor"])
        return f

    # --- CDO tranches --------------------------------------------------------------------------------------------------------------
    def cdo(self) -> tuple[float, float]:
        c = self.e("cdo_delta")
        return float(c["numerator"]), float(c["slope"])

    # --- the what-if proxy (Drishti's own) -----------------------------------------------------------------------------------------
    def proxy_class(self, words: str) -> str:
        p = self.e("proxy")
        a = (words or "").strip().lower()
        for kw, cls in p["keywords"]:
            if str(kw) in a:
                return str(cls)
        return str(p["otherwise"])

    def proxy_subclass(self, asset_class: str) -> str:
        return str(self.e("proxy")["subclass"].get(asset_class, ""))

    def proxy_duration(self, asset_class: str) -> bool:
        return asset_class in self.e("proxy")["duration_for"]
