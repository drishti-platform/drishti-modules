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
package com.ash.drishtiplatform.modules.retail_sales;

import static com.ash.drishtiplatform.modules.retail_sales.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.retail_sales.WorkedCheck.same;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the retail_sales module: normal values, missing arguments and zero denominators (null, never an exception). */
@Tag("kernel")
class RetailSalesFunctionsTest {

    private final RetailSalesFunctions p = new RetailSalesFunctions();

    @Test
    void retailGrowth() {
        same(0.1, call(p, "retail_growth", 1100, 1000), "retail_growth case 0");
        same(-0.5, call(p, "retail_growth", 50, 100), "retail_growth decline");
        same(null, call(p, "retail_growth", 1, 0), "retail_growth zero prior");
        same(null, call(p, "retail_growth", null, 2), "retail_growth missing current");
    }

    @Test
    void retailLflFlag() {
        same(true, call(p, "retail_lfl_flag", "2026-11-28", "2025-05-01"), "retail_lfl_flag after");
        same(true, call(p, "retail_lfl_flag", "2025-05-01", "2025-05-01"), "retail_lfl_flag same day");
        same(false, call(p, "retail_lfl_flag", "2024-01-01", "2025-05-01"), "retail_lfl_flag before");
        same(null, call(p, "retail_lfl_flag", null, "2025-05-01"), "retail_lfl_flag missing date");
    }

    @Test
    void retailBasketValue() {
        same(17.51219512195122, call(p, "retail_basket_value", 7180, 410), "retail_basket_value case 0");
        same(null, call(p, "retail_basket_value", 10, 0), "retail_basket_value no baskets");
        same(null, call(p, "retail_basket_value", null, 4), "retail_basket_value missing net");
    }
}
