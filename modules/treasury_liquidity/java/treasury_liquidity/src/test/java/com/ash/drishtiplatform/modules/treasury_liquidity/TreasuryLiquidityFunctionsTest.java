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
package com.ash.drishtiplatform.modules.treasury_liquidity;

import static com.ash.drishtiplatform.modules.treasury_liquidity.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.treasury_liquidity.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the treasury_liquidity module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class TreasuryLiquidityFunctionsTest {

    private final TreasuryLiquidityFunctions p = new TreasuryLiquidityFunctions();

    @Test
    void liqLcrPct() {
        same(120.0, call(p, "liq_lcr_pct", 120, 100), "liq_lcr_pct case 0");
        same(null, call(p, "liq_lcr_pct", 1, null), "liq_lcr_pct case 1");
        same(null, call(p, "liq_lcr_pct", null, 2), "liq_lcr_pct case 2");
        same(null, call(p, "liq_lcr_pct", 1, 0), "liq_lcr_pct case 3");
    }

    @Test
    void liqGap() {
        same(-40.0, call(p, "liq_gap", 80, 120), "liq_gap case 0");
        same(null, call(p, "liq_gap", 1, null), "liq_gap case 1");
        same(null, call(p, "liq_gap", null, 2), "liq_gap case 2");
    }

    @Test
    void liqAfterHaircut() {
        same(850, call(p, "liq_after_haircut", 1000, 15), "liq_after_haircut case 0");
        same(1000.0, call(p, "liq_after_haircut", 1000, 0), "liq_after_haircut case 1");
        same(0.0, call(p, "liq_after_haircut", 1000, 100), "liq_after_haircut case 2");
        same(null, call(p, "liq_after_haircut", 1, null), "liq_after_haircut case 3");
        same(null, call(p, "liq_after_haircut", null, 2), "liq_after_haircut case 4");
    }
}
