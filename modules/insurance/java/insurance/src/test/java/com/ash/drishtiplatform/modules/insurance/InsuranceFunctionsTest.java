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
package com.ash.drishtiplatform.modules.insurance;

import static com.ash.drishtiplatform.modules.insurance.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.insurance.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the insurance module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class InsuranceFunctionsTest {

    private final InsuranceFunctions p = new InsuranceFunctions();

    @Test
    void lossRatio() {
        same(0.65, call(p, "loss_ratio", 650, 1000), "loss_ratio case 0");
        same(null, call(p, "loss_ratio", 1, null), "loss_ratio case 1");
        same(null, call(p, "loss_ratio", null, 2), "loss_ratio case 2");
        same(null, call(p, "loss_ratio", 1, 0), "loss_ratio case 3");
    }

    @Test
    void ageToAge() {
        same(1.25, call(p, "age_to_age", 150, 120), "age_to_age case 0");
        same(null, call(p, "age_to_age", 1, null), "age_to_age case 1");
        same(null, call(p, "age_to_age", null, 2), "age_to_age case 2");
        same(null, call(p, "age_to_age", 1, 0), "age_to_age case 3");
    }

    @Test
    void cumulate() {
        same(Arrays.asList(10, 15, 12), call(p, "cumulate", Arrays.asList(10, 5, -3)), "cumulate case 0");
        same(Arrays.asList(10.0, null, 15.0), call(p, "cumulate", Arrays.asList(10, null, 5)), "cumulate case 1");
        same(List.of(), call(p, "cumulate", List.of()), "cumulate case 2");
        same(7.0, call(p, "cumulate", 7), "cumulate case 3");
        same(null, call(p, "cumulate", (Object) null), "cumulate case 4");
        same(null, call(p, "cumulate", "x"), "cumulate case 5");
        same(null, call(p, "cumulate", "1, 2"), "cumulate case 6");
    }
}
