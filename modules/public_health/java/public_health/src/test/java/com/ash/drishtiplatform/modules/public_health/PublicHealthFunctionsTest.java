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
package com.ash.drishtiplatform.modules.public_health;

import static com.ash.drishtiplatform.modules.public_health.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.public_health.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the public_health module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class PublicHealthFunctionsTest {

    private final PublicHealthFunctions p = new PublicHealthFunctions();

    @Test
    void ratePer100k() {
        same(25.0, call(p, "rate_per_100k", 50, 200000), "rate_per_100k case 0");
        same(null, call(p, "rate_per_100k", 1, null), "rate_per_100k case 1");
        same(null, call(p, "rate_per_100k", null, 2), "rate_per_100k case 2");
        same(null, call(p, "rate_per_100k", 1, 0), "rate_per_100k case 3");
    }

    @Test
    void changePct() {
        same(10, call(p, "change_pct", 110, 100), "change_pct case 0");
        same(-10.0, call(p, "change_pct", 90, 100), "change_pct case 1");
        same(-100.0, call(p, "change_pct", 0, 100), "change_pct case 2");
        same(null, call(p, "change_pct", 1, 0), "change_pct case 3");
        same(null, call(p, "change_pct", 1, null), "change_pct case 4");
        same(null, call(p, "change_pct", null, 2), "change_pct case 5");
    }
}
