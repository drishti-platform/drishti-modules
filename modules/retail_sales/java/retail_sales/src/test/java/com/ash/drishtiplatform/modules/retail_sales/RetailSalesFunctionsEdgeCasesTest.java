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

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.within;

import java.util.Arrays;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the module: normal values, missing and non-numeric arguments, zero denominators (the answer is null). */
@Tag("kernel")
class RetailSalesFunctionsEdgeCasesTest {

    private final RetailSalesFunctions provider = new RetailSalesFunctions();

    private void check(String name, Double expected, Object... args) {
        Object got = provider.functions().stream().filter(f -> f.name().equals(name)).findFirst().orElseThrow().body().apply(Arrays.asList(args));
        if (expected == null) {
            assertThat(got).as(name).isNull();
        } else {
            assertThat(((Number) got).doubleValue()).as(name).isCloseTo(expected, within(1e-9));
        }
    }

    @Test
    void retailGrowth() {
        check("retail_growth", 0.1, 110, 100);
        check("retail_growth", -0.1, 90, 100);
        check("retail_growth", null, 100, 0);
        check("retail_growth", null, 100, null);
        check("retail_growth", null, null, 100);
        check("retail_growth", null, "x", 100);
    }

    @Test
    void retailBasketValue() {
        check("retail_basket_value", 25.0, 500, 20);
        check("retail_basket_value", 0.0, 0, 20);
        check("retail_basket_value", null, 500, 0);
        check("retail_basket_value", null, 500, null);
        check("retail_basket_value", null, null, 5);
    }

    @Test
    void retailLflFlag() {
        Object[][] cases = {{"2026-03-02", "2026-01-01", true}, {"2026-01-01", "2026-01-01", true}, {"2025-12-31", "2026-01-01", false},
            {null, "2026-01-01", null}, {"2026-03-02", null, null}};
        for (Object[] c : cases) {
            Object got = provider.functions().stream().filter(f -> f.name().equals("retail_lfl_flag")).findFirst().orElseThrow().body()
                .apply(Arrays.asList(c[0], c[1]));
            assertThat(got).isEqualTo(c[2]);
        }
    }

    @Test
    void namesAreUniqueAndLowerCase() {
        assertThat(provider.functions().stream().map(f -> f.name()).distinct().count()).isEqualTo(provider.functions().size());
        provider.functions().forEach(f -> assertThat(f.name()).isEqualTo(f.name().toLowerCase(java.util.Locale.ROOT)));
    }
}
