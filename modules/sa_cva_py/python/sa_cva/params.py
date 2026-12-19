# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The parameters of the maths, read from packs/sa_cva_py/config/sacva-parameters.yaml (the one source; every value there cites its OSFI CAR Chapter 8
paragraph). ``Rules`` answers the questions the maths asks (weight, within-bucket correlation, cross-bucket correlation, canonical bucket) and refuses
in words what the table does not cover: an unknown bucket, factor, currency class or quality is never given a default."""
from __future__ import annotations

from pathlib import Path

PARAMETERS = "sacva-parameters.yaml"


class ParamsError(ValueError):
    """A refusal in words: the parameter file is missing or incomplete, or a row names something the table does not cover."""


def default_path() -> Path:
    """The parameter file: beside the package (the engine JAR carries it there), else the module's pack (a checkout)."""
    here = Path(__file__).resolve().parent
    for p in (here / PARAMETERS, here.parent.parent / "packs" / "sa_cva_py" / "config" / PARAMETERS):
        if p.is_file():
            return p
    raise ParamsError(f"{PARAMETERS} was not found beside the sa_cva package or in the module's packs/sa_cva_py/config folder")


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


KNOWN = ("m_cva", "hedging_disallowance_r", "ir_gamma", "ir_delta_major", "ir_delta_other", "ir_vega", "fx_gamma", "fx_delta", "fx_vega",
         "ccs_delta_tenors", "ccs_delta_risk_weight", "ccs_delta_gamma", "ccs_delta_rho", "ba_cva_risk_weight", "ba_cva_rho", "ba_cva_alpha",
         "ba_cva_discount_scalar", "ba_cva_discount_rate")


#: the scalar parameters a what-if may change (the Playground's parameter chips); every other value is a table of the guideline
WHAT_IF = ("m_cva", "hedging_disallowance_r", "ir_gamma", "fx_gamma")


class Rules:
    """The OSFI Chapter 8 parameters as the maths uses them."""

    def __init__(self, table: dict):
        self.table = table
        self.changed: dict = {}                       # what-if values: id -> the file's value it replaces
        for key in table:
            if key not in ("version", "edition", "parameters", "not_in_this_release"):
                raise ParamsError(f"the parameter file has an unknown key {key!r}")
        self.version = int(table["version"])
        self.entries = {}
        for e in table["parameters"]:
            if e.get("id") not in KNOWN:
                raise ParamsError(f"the parameter file has an unknown entry {e.get('id')!r}; known: {', '.join(KNOWN)}")
            if not str(e.get("osfi", "")).startswith("Ch.8 para"):
                raise ParamsError(f"the parameter {e['id']} cites no OSFI CAR Chapter 8 paragraph (osfi: 'Ch.8 para ...'): a value without its source is not used")
            self.entries[e["id"]] = e
        missing = [k for k in KNOWN if k not in self.entries]
        if missing:
            raise ParamsError(f"the parameter file lacks {', '.join(missing)}")

    @classmethod
    def load(cls, path=None) -> "Rules":
        return cls(load_table(path))

    def with_values(self, values: dict) -> "Rules":
        """The same parameters with some scalars changed for one what-if (``{id: value}``, ids of ``WHAT_IF``); the file is not touched.
        A value that is not a finite number of the allowed range is refused in words."""
        import copy
        import math
        table = copy.deepcopy(self.table)
        old = {}
        for pid, v in values.items():
            if pid not in WHAT_IF:
                raise ParamsError(f"the parameter {pid!r} cannot be changed for a what-if; these can: {', '.join(WHAT_IF)}")
            try:
                x = float(v)
            except (TypeError, ValueError):
                raise ParamsError(f"the what-if value of {pid} must be a number (found {v!r})") from None
            low, high = (0.0, 10.0) if pid == "m_cva" else (0.0, 1.0)
            if not math.isfinite(x) or not low <= x <= high:
                raise ParamsError(f"the what-if value of {pid} must be between {low:g} and {high:g} (found {v!r})")
            entry = next(e for e in table["parameters"] if e.get("id") == pid)
            if float(entry["value"]) != x:
                old[pid] = float(entry["value"])
                entry["value"] = x
        out = Rules(table)
        out.changed = old
        return out

    def _e(self, pid: str) -> dict:
        try:
            return self.entries[pid]
        except KeyError:
            raise ParamsError(f"the parameter table has no entry {pid!r}") from None

    # --- scalars ---
    @property
    def m_cva(self) -> float:
        return float(self._e("m_cva")["value"])

    @property
    def hedging_disallowance(self) -> float:
        return float(self._e("hedging_disallowance_r")["value"])

    # --- the weight of one factor ---
    def _ir_table(self, sens_type: str, bucket: str) -> tuple[dict, str]:
        if sens_type == "VEGA":
            return self._e("ir_vega"), "ir_vega"
        major = self._e("ir_delta_major")
        return (major, "ir_delta_major") if bucket in major["currencies"] else (self._e("ir_delta_other"), "ir_delta_other")

    def risk_weight(self, risk_class: str, sens_type: str, bucket: str, factor: str, quality: str = "") -> float:
        if risk_class == "IR":
            e, pid = self._ir_table(sens_type, bucket)
            return self._pick(e, pid, factor, f"IR {sens_type} of {bucket}")
        if risk_class == "FX":
            pid = "fx_vega" if sens_type == "VEGA" else "fx_delta"
            return self._pick(self._e(pid), pid, factor, f"FX {sens_type} of {bucket}")
        if risk_class == "CCS":
            if sens_type != "DELTA":
                raise ParamsError("the counterparty credit spread has no vega (CAR Ch.8 para 46)")
            tenors = self._e("ccs_delta_tenors")["tenors"]
            if factor not in tenors:
                raise ParamsError(f"CCS tenor {factor!r} is not one of {tenors} (CAR Ch.8 para 66(1))")
            table = self._e("ccs_delta_risk_weight")
            if quality not in ("IG", "HY_NR"):
                raise ParamsError(f"CCS credit quality {quality!r} must be IG or HY_NR (CAR Ch.8 Table 7)")
            if bucket not in table[quality]:
                raise ParamsError(f"CCS bucket {bucket!r} is not one of {sorted(table[quality])} (Table 7; bucket 8, qualified indices, is not in this release)")
            return float(table[quality][bucket])
        raise ParamsError(f"risk class {risk_class!r} is not in this release (IR, FX and CCS are; see not_in_this_release in the parameter file)")

    def _pick(self, entry: dict, pid: str, factor: str, what: str) -> float:
        order = entry["order"]
        if factor not in order:
            raise ParamsError(f"{what}: the factor {factor!r} is not one of {order} ({entry['osfi']})")
        return float(entry["risk_weight"][order.index(factor)])

    # --- buckets ---
    def bucket(self, risk_class: str, bucket: str) -> str:
        """The bucket the capital aggregates in: CCS 1A and 1B are one bucket (they differ only in weight)."""
        return "1" if risk_class == "CCS" and bucket in ("1A", "1B") else bucket

    # --- correlation inside a bucket ---
    def rho(self, risk_class: str, sens_type: str, bucket: str, a: tuple, b: tuple) -> float:
        """a, b are (factor, name, quality) of two different factors in the same bucket."""
        if risk_class == "IR":
            e, _ = self._ir_table(sens_type, bucket)
            return float(e["correlation"][e["order"].index(a[0])][e["order"].index(b[0])])
        if risk_class == "FX":
            return 1.0 if a == b else 0.0           # one factor a bucket: the case does not arise
        p = self._e("ccs_delta_rho")
        tenor = 1.0 if a[0] == b[0] else float(p["tenor_other"])
        name = 1.0 if a[1] == b[1] else float(p["name_other"])
        quality = 1.0 if a[2] == b[2] else float(p["quality_other"])
        return tenor * name * quality

    # --- correlation between buckets ---
    def gamma(self, risk_class: str, sens_type: str, b: str, c: str) -> float:
        if risk_class == "IR":
            return float(self._e("ir_gamma")["value"])
        if risk_class == "FX":
            return float(self._e("fx_gamma")["value"])
        pairs = self._e("ccs_delta_gamma")["pairs"]
        lo, hi = sorted((b, c), key=int)
        try:
            return float(pairs[f"{lo}-{hi}"])
        except KeyError:
            raise ParamsError(f"CCS buckets {b} and {c} have no cross-bucket correlation in Table 6 (bucket 8 is not in this release)") from None

    # --- BA-CVA ---
    def ba_weight(self, sector: str, quality: str) -> float:
        t = self._e("ba_cva_risk_weight")
        if quality not in ("IG", "HY_NR"):
            raise ParamsError(f"BA-CVA credit quality {quality!r} must be IG or HY_NR (CAR Ch.8 Table 1)")
        if sector not in t[quality]:
            raise ParamsError(f"BA-CVA sector {sector!r} is not one of {sorted(t[quality])} (CAR Ch.8 Table 1)")
        return float(t[quality][sector])

    def ba(self, pid: str) -> float:
        return float(self._e(pid)["value"])
