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

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.within;

import java.util.Arrays;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the module: normal values, missing and non-numeric arguments, zero denominators (the answer is null). */
@Tag("kernel")
class ItOperationsFunctionsEdgeCasesTest {

    private final ItOperationsFunctions provider = new ItOperationsFunctions();

    private void check(String name, Double expected, Object... args) {
        Object got = provider.functions().stream().filter(f -> f.name().equals(name)).findFirst().orElseThrow().body().apply(Arrays.asList(args));
        if (expected == null) {
            assertThat(got).as(name).isNull();
        } else {
            assertThat(((Number) got).doubleValue()).as(name).isCloseTo(expected, within(1e-9));
        }
    }

    @Test
    void opsAvailability() {
        check("ops_availability", 0.999, 999, 1000);
        check("ops_availability", 0.0, 0, 10);
        check("ops_availability", null, 5, 0);
        check("ops_availability", null, 5, null);
        check("ops_availability", null, null, 5);
        check("ops_availability", null, "x", 5);
        check("ops_availability", 0.9, "9", "10");
    }

    @Test
    void opsErrorBudgetLeft() {
        check("ops_error_budget_left", 0.5, 0.999, 0.9995);
        check("ops_error_budget_left", -1.0, 0.999, 0.998);
        check("ops_error_budget_left", 1.0, 0.999, 1.0);
        check("ops_error_budget_left", null, 1.0, 0.9);
        check("ops_error_budget_left", null, null, 0.9);
        check("ops_error_budget_left", null, 0.99, null);
    }

    @Test
    void opsCostPerUnit() {
        check("ops_cost_per_unit", 4.0, 200, 50);
        check("ops_cost_per_unit", 0.0, 0, 50);
        check("ops_cost_per_unit", null, 200, 0);
        check("ops_cost_per_unit", null, null, 5);
        check("ops_cost_per_unit", null, 5, null);
        check("ops_cost_per_unit", null, "x", 5);
    }

    @Test
    void namesAreUniqueAndLowerCase() {
        assertThat(provider.functions().stream().map(f -> f.name()).distinct().count()).isEqualTo(provider.functions().size());
        provider.functions().forEach(f -> assertThat(f.name()).isEqualTo(f.name().toLowerCase(java.util.Locale.ROOT)));
    }
}
