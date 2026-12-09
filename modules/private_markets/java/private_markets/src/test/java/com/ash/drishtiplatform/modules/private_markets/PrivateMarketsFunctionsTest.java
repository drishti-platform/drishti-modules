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
package com.ash.drishtiplatform.modules.private_markets;

import static com.ash.drishtiplatform.modules.private_markets.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.private_markets.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the private_markets module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class PrivateMarketsFunctionsTest {

    private final PrivateMarketsFunctions p = new PrivateMarketsFunctions();

    @Test
    void pmUnfunded() {
        same(40.0, call(p, "pm_unfunded", 100, 60), "pm_unfunded case 0");
        same(null, call(p, "pm_unfunded", 1, null), "pm_unfunded case 1");
        same(null, call(p, "pm_unfunded", null, 2), "pm_unfunded case 2");
    }

    @Test
    void pmDpi() {
        same(0.75, call(p, "pm_dpi", 45, 60), "pm_dpi case 0");
        same(null, call(p, "pm_dpi", 1, null), "pm_dpi case 1");
        same(null, call(p, "pm_dpi", null, 2), "pm_dpi case 2");
        same(null, call(p, "pm_dpi", 1, 0), "pm_dpi case 3");
    }

    @Test
    void pmDaysStale() {
        same(45, call(p, "pm_days_stale", "2025-12-31", "2026-02-14"), "pm_days_stale case 0");
        same(null, call(p, "pm_days_stale", null, "2026-01-03"), "pm_days_stale case 1");
        same(null, call(p, "pm_days_stale", "2026-01-03", null), "pm_days_stale case 2");
        same(null, call(p, "pm_days_stale", "not a date", "2026-01-03"), "pm_days_stale case 3");
        same(-45, call(p, "pm_days_stale", "2026-02-14", "2025-12-31"), "pm_days_stale case 4");
    }
}
