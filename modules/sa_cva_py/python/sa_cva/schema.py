# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The columns of the engines' output kinds (the data contracts of the pack say the same; tests/test_sa_cva_py_engines.py proves it)."""
OUTPUTS = {
    "sacva-capital": [("ROW_ID", "string"), ("BUSINESS_DATE", "string"), ("LEVEL", "string"), ("RISK_CLASS", "string"), ("SENS_TYPE", "string"),
                      ("BUCKET", "string"), ("RISK_FACTOR", "string"), ("WS_CVA", "number"), ("WS_HDG", "number"), ("WS", "number"), ("K_B", "number"),
                      ("S_B", "number"), ("CAPITAL", "number"), ("PARAMS_VERSION", "integer")],
    "bacva-capital": [("ROW_ID", "string"), ("BUSINESS_DATE", "string"), ("LEVEL", "string"), ("COUNTERPARTY_ID", "string"), ("SCVA", "number"),
                      ("K_REDUCED", "number"), ("CAPITAL", "number"), ("PARAMS_VERSION", "integer")],
}
