/*
 * Project Drishti · Any data. Any domain. One grammar.
 *
 * Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
 * All rights reserved.
 *
 * PROPRIETARY AND CONFIDENTIAL.
 *
 * See the LICENSE file in the root of this repository for the full terms.
 */
package com.ash.drishtiplatform.modules.aml;

import static com.ash.drishtiplatform.modules.aml.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.aml.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the aml module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class AmlFunctionsTest {

    private final AmlFunctions p = new AmlFunctions();

    @Test
    void amlAlertConversion() {
        same(0.25, call(p, "aml_alert_conversion", 25, 100), "aml_alert_conversion case 0");
        same(null, call(p, "aml_alert_conversion", 1, null), "aml_alert_conversion case 1");
        same(null, call(p, "aml_alert_conversion", null, 2), "aml_alert_conversion case 2");
        same(null, call(p, "aml_alert_conversion", 1, 0), "aml_alert_conversion case 3");
        same(0.0, call(p, "aml_alert_conversion", 0, 100), "aml_alert_conversion case 4");
    }

    @Test
    void amlCaseAgeDays() {
        same(30, call(p, "aml_case_age_days", "2026-01-01", "2026-01-31"), "aml_case_age_days case 0");
        same(null, call(p, "aml_case_age_days", null, "2026-01-03"), "aml_case_age_days case 1");
        same(null, call(p, "aml_case_age_days", "2026-01-03", null), "aml_case_age_days case 2");
        same(null, call(p, "aml_case_age_days", "not a date", "2026-01-03"), "aml_case_age_days case 3");
        same(-31, call(p, "aml_case_age_days", "2026-02-01", "2026-01-01"), "aml_case_age_days case 4");
        same(2, call(p, "aml_case_age_days", "2026-01-01T10:00:00Z", "2026-01-03"), "aml_case_age_days case 5");
    }

    @Test
    void amlAmountUsd() {
        same(1250.0, call(p, "aml_amount_usd", 1000, 1.25), "aml_amount_usd case 0");
        same(null, call(p, "aml_amount_usd", 1, null), "aml_amount_usd case 1");
        same(null, call(p, "aml_amount_usd", null, 2), "aml_amount_usd case 2");
        same(0.0, call(p, "aml_amount_usd", 0, 1.3), "aml_amount_usd case 3");
    }
}
