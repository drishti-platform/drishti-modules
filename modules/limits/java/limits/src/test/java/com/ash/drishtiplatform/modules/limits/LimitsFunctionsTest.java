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
package com.ash.drishtiplatform.modules.limits;

import static com.ash.drishtiplatform.modules.limits.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.limits.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the limits module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class LimitsFunctionsTest {

    private final LimitsFunctions p = new LimitsFunctions();

    @Test
    void limUtilisation() {
        same(0.75, call(p, "lim_utilisation", 75, 100), "lim_utilisation case 0");
        same(null, call(p, "lim_utilisation", 1, null), "lim_utilisation case 1");
        same(null, call(p, "lim_utilisation", null, 2), "lim_utilisation case 2");
        same(null, call(p, "lim_utilisation", 1, 0), "lim_utilisation case 3");
    }

    @Test
    void limHeadroom() {
        same(25, call(p, "lim_headroom", 75, 100), "lim_headroom case 0");
        same(-20.0, call(p, "lim_headroom", 120, 100), "lim_headroom case 1");
        same(null, call(p, "lim_headroom", 1, null), "lim_headroom case 2");
        same(null, call(p, "lim_headroom", null, 2), "lim_headroom case 3");
    }

    @Test
    void limPercentOver() {
        same(20, call(p, "lim_percent_over", 120, 100), "lim_percent_over case 0");
        same(0.0, call(p, "lim_percent_over", 80, 100), "lim_percent_over case 1");
        same(0.0, call(p, "lim_percent_over", 100, 100), "lim_percent_over case 2");
        same(null, call(p, "lim_percent_over", 1, null), "lim_percent_over case 3");
        same(null, call(p, "lim_percent_over", null, 2), "lim_percent_over case 4");
        same(null, call(p, "lim_percent_over", 1, 0), "lim_percent_over case 5");
    }
}
