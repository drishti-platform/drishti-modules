# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The columns and Data Protocol types of the output kind, written by tools/refresh_engines.py from the kind contract (one source): the engine
hands the host the columns of its contract in order, with the host carriers (dates as ISO text, numbers float64), whatever route stores the kind."""

OUTPUTS = {
    "saccr-ead": [
        ("ROW_ID", "string"),
        ("LEVEL", "string"),
        ("COUNTERPARTY_ID", "string"),
        ("NETTING_SET_ID", "string"),
        ("MARGINED", "boolean"),
        ("ASSET_CLASS", "string"),
        ("HEDGING_SET", "string"),
        ("THRESHOLD", "number"),
        ("MTA", "number"),
        ("NICA", "number"),
        ("V", "number"),
        ("C", "number"),
        ("RC", "number"),
        ("EFFECTIVE_NOTIONAL", "number"),
        ("ADDON", "number"),
        ("MULTIPLIER", "number"),
        ("PFE", "number"),
        ("EAD", "number"),
        ("EAD_UNMARGINED", "number"),
        ("CAPPED", "boolean"),
        ("MPOR", "number"),
        ("NETTING_SETS", "integer"),
        ("TRADES", "integer"),
        ("PARAMS_VERSION", "integer"),
        ("business_date", "date"),
        ("source", "string"),
    ],
}
