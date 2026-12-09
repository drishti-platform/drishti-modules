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
package com.ash.drishtiplatform.modules.clinical_trials;

import static com.ash.drishtiplatform.modules.clinical_trials.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.clinical_trials.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the clinical_trials module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class ClinicalTrialsFunctionsTest {

    private final ClinicalTrialsFunctions p = new ClinicalTrialsFunctions();

    @Test
    void enrolmentPct() {
        same(0.75, call(p, "enrolment_pct", 45, 60), "enrolment_pct case 0");
        same(null, call(p, "enrolment_pct", 1, null), "enrolment_pct case 1");
        same(null, call(p, "enrolment_pct", null, 2), "enrolment_pct case 2");
        same(null, call(p, "enrolment_pct", 1, 0), "enrolment_pct case 3");
    }

    @Test
    void daysToCompletion() {
        same(29, call(p, "days_to_completion", "2026-09-30", "2026-09-01"), "days_to_completion case 0");
        same(null, call(p, "days_to_completion", null, "2026-01-03"), "days_to_completion case 1");
        same(null, call(p, "days_to_completion", "2026-01-03", null), "days_to_completion case 2");
        same(null, call(p, "days_to_completion", "not a date", "2026-01-03"), "days_to_completion case 3");
        same(-29, call(p, "days_to_completion", "2026-09-01", "2026-09-30"), "days_to_completion case 4");
    }
}
