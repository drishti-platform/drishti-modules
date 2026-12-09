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
package com.ash.drishtiplatform.modules.fcu;

import static com.ash.drishtiplatform.modules.fcu.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.fcu.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the fcu module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class FcuFunctionsTest {

    private final FcuFunctions p = new FcuFunctions();

    @Test
    void fcuDaysToDue() {
        same(30, call(p, "fcu_days_to_due", "2026-03-31", "2026-03-01"), "fcu_days_to_due case 0");
        same(null, call(p, "fcu_days_to_due", null, "2026-01-03"), "fcu_days_to_due case 1");
        same(null, call(p, "fcu_days_to_due", "2026-01-03", null), "fcu_days_to_due case 2");
        same(null, call(p, "fcu_days_to_due", "not a date", "2026-01-03"), "fcu_days_to_due case 3");
        same(-10, call(p, "fcu_days_to_due", "2026-03-01", "2026-03-11"), "fcu_days_to_due case 4");
    }

    @Test
    void fcuOpenAgeDays() {
        same(31, call(p, "fcu_open_age_days", "2026-01-01", "2026-02-01"), "fcu_open_age_days case 0");
        same(null, call(p, "fcu_open_age_days", null, "2026-01-03"), "fcu_open_age_days case 1");
        same(null, call(p, "fcu_open_age_days", "2026-01-03", null), "fcu_open_age_days case 2");
        same(null, call(p, "fcu_open_age_days", "not a date", "2026-01-03"), "fcu_open_age_days case 3");
        same(-31, call(p, "fcu_open_age_days", "2026-02-01", "2026-01-01"), "fcu_open_age_days case 4");
    }

    @Test
    void fcuHashMatches() {
        same(true, call(p, "fcu_hash_matches", "ABCDEF0123", "abcdef0123"), "fcu_hash_matches case 0");
        same(false, call(p, "fcu_hash_matches", "abc", "abd"), "fcu_hash_matches case 1");
        same(true, call(p, "fcu_hash_matches", " ab12 ", "AB12"), "fcu_hash_matches case 2");
        same(false, call(p, "fcu_hash_matches", "ab12", "ab123"), "fcu_hash_matches case 3");
        same(null, call(p, "fcu_hash_matches", "ab12", null), "fcu_hash_matches case 4");
        same(null, call(p, "fcu_hash_matches", null, "ab12"), "fcu_hash_matches case 5");
        same(null, call(p, "fcu_hash_matches", "  ", "ab12"), "fcu_hash_matches case 6");
    }
}
