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
package com.ash.drishtiplatform.modules.cat_exposure;

import static com.ash.drishtiplatform.modules.cat_exposure.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.cat_exposure.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the cat_exposure module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class CatExposureFunctionsTest {

    private final CatExposureFunctions p = new CatExposureFunctions();

    @Test
    void catUtilisation() {
        same(75.0, call(p, "cat_utilisation", 750, 1000), "cat_utilisation case 0");
        same(null, call(p, "cat_utilisation", 1, null), "cat_utilisation case 1");
        same(null, call(p, "cat_utilisation", null, 2), "cat_utilisation case 2");
        same(null, call(p, "cat_utilisation", 1, 0), "cat_utilisation case 3");
    }

    @Test
    void catTivShare() {
        same(25.0, call(p, "cat_tiv_share", 250, 1000), "cat_tiv_share case 0");
        same(null, call(p, "cat_tiv_share", 1, null), "cat_tiv_share case 1");
        same(null, call(p, "cat_tiv_share", null, 2), "cat_tiv_share case 2");
        same(null, call(p, "cat_tiv_share", 1, 0), "cat_tiv_share case 3");
    }

    @Test
    void catHeadroom() {
        same(250, call(p, "cat_headroom", 1000, 750), "cat_headroom case 0");
        same(-200.0, call(p, "cat_headroom", 1000, 1200), "cat_headroom case 1");
        same(null, call(p, "cat_headroom", 1, null), "cat_headroom case 2");
        same(null, call(p, "cat_headroom", null, 2), "cat_headroom case 3");
    }
}
