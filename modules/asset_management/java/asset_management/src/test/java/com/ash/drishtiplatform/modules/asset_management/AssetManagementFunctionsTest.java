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
package com.ash.drishtiplatform.modules.asset_management;

import static com.ash.drishtiplatform.modules.asset_management.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.asset_management.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the asset_management module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class AssetManagementFunctionsTest {

    private final AssetManagementFunctions p = new AssetManagementFunctions();

    @Test
    void amActiveWeight() {
        same(1.5, call(p, "am_active_weight", 5.5, 4), "am_active_weight case 0");
        same(null, call(p, "am_active_weight", 1, null), "am_active_weight case 1");
        same(null, call(p, "am_active_weight", null, 2), "am_active_weight case 2");
    }

    @Test
    void amActiveReturn() {
        same(0.7, call(p, "am_active_return", 7.2, 6.5), "am_active_return case 0");
        same(null, call(p, "am_active_return", 1, null), "am_active_return case 1");
        same(null, call(p, "am_active_return", null, 2), "am_active_return case 2");
    }

    @Test
    void amWeight() {
        same(12.5, call(p, "am_weight", 25, 200), "am_weight case 0");
        same(null, call(p, "am_weight", 1, null), "am_weight case 1");
        same(null, call(p, "am_weight", null, 2), "am_weight case 2");
        same(null, call(p, "am_weight", 1, 0), "am_weight case 3");
    }
}
