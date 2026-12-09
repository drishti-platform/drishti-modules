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
package com.ash.drishtiplatform.modules.it_operations;

import static com.ash.drishtiplatform.modules.it_operations.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.it_operations.WorkedCheck.same;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the it_operations module: normal values, missing arguments and zero denominators (null, never an exception). */
@Tag("kernel")
class ItOperationsFunctionsTest {

    private final ItOperationsFunctions p = new ItOperationsFunctions();

    @Test
    void opsAvailability() {
        same(0.99921, call(p, "ops_availability", 9992100, 10000000), "ops_availability case 0");
        same(null, call(p, "ops_availability", 1, 0), "ops_availability zero total");
        same(null, call(p, "ops_availability", null, 2), "ops_availability missing good");
        same(null, call(p, "ops_availability", "x", 2), "ops_availability not a number");
    }

    @Test
    void opsErrorBudgetLeft() {
        same(0.5, call(p, "ops_error_budget_left", 0.999, 0.9995), "ops_error_budget_left case 0");
        same(0.0, call(p, "ops_error_budget_left", 0.999, 0.999), "ops_error_budget_left spent");
        same(null, call(p, "ops_error_budget_left", 1, 0.5), "ops_error_budget_left target 1");
        same(null, call(p, "ops_error_budget_left", 0.9, null), "ops_error_budget_left missing attainment");
    }

    @Test
    void opsCostPerUnit() {
        same(8.85, call(p, "ops_cost_per_unit", 212.4, 24), "ops_cost_per_unit case 0");
        same(null, call(p, "ops_cost_per_unit", 5, 0), "ops_cost_per_unit zero units");
        same(null, call(p, "ops_cost_per_unit", null, 3), "ops_cost_per_unit missing cost");
    }
}
