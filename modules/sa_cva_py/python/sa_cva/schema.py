# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The columns and Data Protocol types of each output kind, written by tools/refresh_engines.py from the kind contracts (one source): the engine
hands the host the columns of its contract in order, with the host carriers (dates as ISO text, numbers float64), whatever route stores the kind."""

OUTPUTS = {
    "sacva-capital": [
        ("ROW_ID", "string"),
        ("LEVEL", "string"),
        ("RISK_CLASS", "string"),
        ("SENS_TYPE", "string"),
        ("BUCKET", "string"),
        ("RISK_FACTOR", "string"),
        ("WS_CVA", "number"),
        ("WS_HDG", "number"),
        ("WS", "number"),
        ("K_B", "number"),
        ("S_B", "number"),
        ("CAPITAL", "number"),
        ("PARAMS_VERSION", "integer"),
        ("business_date", "date"),
        ("source", "string"),
    ],
    "bacva-capital": [
        ("ROW_ID", "string"),
        ("LEVEL", "string"),
        ("COUNTERPARTY_ID", "string"),
        ("SCVA", "number"),
        ("K_REDUCED", "number"),
        ("CAPITAL", "number"),
        ("PARAMS_VERSION", "integer"),
        ("business_date", "date"),
        ("source", "string"),
    ],
}
