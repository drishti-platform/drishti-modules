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
package com.ash.drishtiplatform.modules.credit_portfolio;

import static com.ash.drishtiplatform.modules.credit_portfolio.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.credit_portfolio.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the credit_portfolio module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class CreditPortfolioFunctionsTest {

    private final CreditPortfolioFunctions p = new CreditPortfolioFunctions();

    @Test
    void eclCheck() {
        same(9000, call(p, "ecl_check", 1000000, 2, 45), "ecl_check case 0");
        same(0.0, call(p, "ecl_check", 1000, 0, 45), "ecl_check case 1");
        same(null, call(p, "ecl_check", null, 2, 45), "ecl_check case 2");
        same(null, call(p, "ecl_check", 1000, null, 45), "ecl_check case 3");
        same(null, call(p, "ecl_check", 1000, 2, null), "ecl_check case 4");
    }

    @Test
    void creditCoverage() {
        same(0.009, call(p, "credit_coverage", 9000, 1000000), "credit_coverage case 0");
        same(null, call(p, "credit_coverage", 1, null), "credit_coverage case 1");
        same(null, call(p, "credit_coverage", null, 2), "credit_coverage case 2");
        same(null, call(p, "credit_coverage", 1, 0), "credit_coverage case 3");
    }

    @Test
    void creditLtv() {
        same(0.8, call(p, "credit_ltv", 800, 1000), "credit_ltv case 0");
        same(null, call(p, "credit_ltv", 1, null), "credit_ltv case 1");
        same(null, call(p, "credit_ltv", null, 2), "credit_ltv case 2");
        same(null, call(p, "credit_ltv", 1, 0), "credit_ltv case 3");
    }
}
