# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The OSFI930-shaped files of the ``le-osfi930`` rows, for the bank's own review (nothing is filed): a CSV per worksheet, or one XLSX with
the two worksheets, each headed by the return's own column titles. The XLSX is written with the standard library (an Office Open XML package
of inline strings and numbers), so no spreadsheet library is needed; the same rows give the same bytes."""
from __future__ import annotations

import csv
import io
import zipfile
from xml.sax.saxutils import escape

from .report import OSFI930_TITLES, SHEETS

CONNECTED = ["COMMON_RISK_NAME", "COMMON_RISK_ID", "SIB_INDICATOR", "CONNECTION_TYPE", "ON_BALANCE", "OFF_BALANCE", "SFT", "DERIVATIVES", "TRADING",
             "STRUCTURES", "CCP_CLEARING", "TOTAL_BEFORE_CRM", "CRM_PROVIDER", "CRM_SFT", "CRM_OTHER", "AGGREGATE", "AGGREGATE_PCT", "EXEMPT_AFTER_CRM",
             "EXEMPT_PROVIDER", "EXEMPT_TOTAL", "EXEMPT_PCT", "COMMENTS"]
INDIVIDUAL = ["COMMON_RISK_NAME", "COMMON_RISK_ID", "COUNTERPARTY_NAME", "COUNTERPARTY_LEI", "INDUSTRY_SYSTEM", "INDUSTRY_CODE", "CONNECTION_TYPE",
              "ON_BALANCE", "OFF_BALANCE", "SFT", "DERIVATIVES", "TRADING", "STRUCTURES", "CCP_CLEARING", "TOTAL_BEFORE_CRM", "CRM_PROVIDER", "CRM_SFT",
              "CRM_OTHER", "AGGREGATE", "AGGREGATE_PCT", "EXEMPT_AFTER_CRM", "EXEMPT_PROVIDER", "EXEMPT_TOTAL", "EXEMPT_PCT", "COMMENTS"]
LAYOUT = {"CONNECTED": CONNECTED, "INDIVIDUAL": INDIVIDUAL}


def sheet(rows: list[dict], name: str) -> list[list]:
    """One worksheet as a table: the titles, then its rows in order."""
    cols = LAYOUT[name]
    return [[OSFI930_TITLES[c] for c in cols]] + [[r.get(c) for c in cols] for r in rows if r.get("SHEET") == name]


def to_csv(rows: list[dict], name: str) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    for line in sheet(rows, name):
        w.writerow(["" if v is None else v for v in line])
    return buf.getvalue()


def _col(i: int) -> str:
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _sheet_xml(table: list[list]) -> str:
    out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
           '<sheetData>']
    for r, line in enumerate(table, 1):
        cells = []
        for c, v in enumerate(line):
            ref = f"{_col(c)}{r}"
            if v is None or v == "":
                continue
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                cells.append(f'<c r="{ref}"><v>{v!r}</v></c>')
            else:
                cells.append(f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{escape(str(v))}</t></is></c>')
        out.append(f'<row r="{r}">' + "".join(cells) + "</row>")
    out.append("</sheetData></worksheet>")
    return "".join(out)


def to_xlsx(rows: list[dict]) -> bytes:
    """The two worksheets in one workbook (Connected Counterparties, Individual Counterparties)."""
    names = list(SHEETS)
    files = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                  for i in range(1, len(names) + 1)) + "</Types>",
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'
        + "".join(f'<sheet name="{escape(SHEETS[n])}" sheetId="{i}" r:id="rId{i}"/>' for i, n in enumerate(names, 1)) + "</sheets></workbook>",
        "xl/_rels/workbook.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        + "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
                  for i in range(1, len(names) + 1)) + "</Relationships>",
    }
    for i, n in enumerate(names, 1):
        files[f"xl/worksheets/sheet{i}.xml"] = _sheet_xml(sheet(rows, n))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in files.items():
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, text.encode("utf-8"))
    return buf.getvalue()
