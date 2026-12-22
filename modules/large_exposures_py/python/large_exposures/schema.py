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
    "large-exposures": [
        ("ROW_ID", "string"),
        ("LEVEL", "string"),
        ("ENTITY_ID", "string"),
        ("ENTITY_TYPE", "string"),
        ("ENTITY_NAME", "string"),
        ("COUNTERPARTY_ID", "string"),
        ("NAME", "string"),
        ("LEI", "string"),
        ("MEMBERS", "integer"),
        ("LINK_REASON", "string"),
        ("LINK_TEST", "string"),
        ("CONNECTION_TYPE", "string"),
        ("COMMON_RISK_NAME", "string"),
        ("SIB_INDICATOR", "integer"),
        ("ON_BALANCE", "number"),
        ("OFF_BALANCE", "number"),
        ("SFT", "number"),
        ("DERIVATIVES", "number"),
        ("TRADING", "number"),
        ("STRUCTURES", "number"),
        ("CCP_CLEARING", "number"),
        ("GROSS", "number"),
        ("CRM_PROVIDER", "number"),
        ("CRM_SFT", "number"),
        ("CRM_OTHER", "number"),
        ("NET", "number"),
        ("EXEMPT_NET", "number"),
        ("EXEMPT_PROVIDER", "number"),
        ("EXEMPT_TOTAL", "number"),
        ("EXEMPT_CODE", "string"),
        ("SHARE_OF_TIER1", "number"),
        ("GROSS_SHARE_OF_TIER1", "number"),
        ("EXEMPT_SHARE_OF_TIER1", "number"),
        ("LIMIT", "number"),
        ("LIMIT_PARA", "string"),
        ("LARGE", "boolean"),
        ("LARGE_BEFORE_CRM", "boolean"),
        ("EXEMPT_LARGE", "boolean"),
        ("BREACH", "boolean"),
        ("OVER_AMOUNT", "number"),
        ("OVER_SHARE", "number"),
        ("RANK", "integer"),
        ("IN_LARGEST", "boolean"),
        ("INVESTIGATE", "boolean"),
        ("NOTE", "string"),
        ("TIER1", "number"),
        ("INSTITUTION_TYPE", "string"),
        ("LARGEST_N", "integer"),
        ("ENTITIES", "integer"),
        ("LARGE_COUNT", "integer"),
        ("BREACHES", "integer"),
        ("INDUSTRY_SYSTEM", "string"),
        ("INDUSTRY_CODE", "string"),
        ("PARAMS_VERSION", "integer"),
        ("business_date", "date"),
        ("source", "string"),
    ],
}
