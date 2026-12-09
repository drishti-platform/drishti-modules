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
package com.ash.drishtiplatform.modules.hospital_operations;

import static com.ash.drishtiplatform.modules.hospital_operations.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.hospital_operations.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the hospital_operations module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class HospitalOperationsFunctionsTest {

    private final HospitalOperationsFunctions p = new HospitalOperationsFunctions();

    @Test
    void occupancyPct() {
        same(0.84, call(p, "occupancy_pct", 42, 50), "occupancy_pct case 0");
        same(null, call(p, "occupancy_pct", 1, null), "occupancy_pct case 1");
        same(null, call(p, "occupancy_pct", null, 2), "occupancy_pct case 2");
        same(null, call(p, "occupancy_pct", 1, 0), "occupancy_pct case 3");
    }

    @Test
    void staffingCover() {
        same(0.9, call(p, "staffing_cover", 18, 20), "staffing_cover case 0");
        same(null, call(p, "staffing_cover", 1, null), "staffing_cover case 1");
        same(null, call(p, "staffing_cover", null, 2), "staffing_cover case 2");
        same(null, call(p, "staffing_cover", 1, 0), "staffing_cover case 3");
    }

    @Test
    void theatreUtilisation() {
        same(0.875, call(p, "theatre_utilisation", 420, 480), "theatre_utilisation case 0");
        same(null, call(p, "theatre_utilisation", 1, null), "theatre_utilisation case 1");
        same(null, call(p, "theatre_utilisation", null, 2), "theatre_utilisation case 2");
        same(null, call(p, "theatre_utilisation", 1, 0), "theatre_utilisation case 3");
    }
}
