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
package com.ash.drishtiplatform.modules.lab_operations;

import static com.ash.drishtiplatform.modules.lab_operations.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.lab_operations.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the lab_operations module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class LabOperationsFunctionsTest {

    private final LabOperationsFunctions p = new LabOperationsFunctions();

    @Test
    void zScore() {
        same(2, call(p, "z_score", 10.5, 10, 0.25), "z_score case 0");
        same(-2.0, call(p, "z_score", 9.5, 10, 0.25), "z_score case 1");
        same(0.0, call(p, "z_score", 10, 10, 0.25), "z_score case 2");
        same(null, call(p, "z_score", 10.5, 10, 0), "z_score case 3");
        same(null, call(p, "z_score", null, 10, 1), "z_score case 4");
        same(null, call(p, "z_score", 1, null, 1), "z_score case 5");
        same(null, call(p, "z_score", 1, 1, null), "z_score case 6");
    }

    @Test
    void tatHours() {
        same(6.5, call(p, "tat_hours", "2026-03-01T08:00:00Z", "2026-03-01T14:30:00Z"), "tat_hours case 0");
        same(-6.5, call(p, "tat_hours", "2026-03-01T14:30:00Z", "2026-03-01T08:00:00Z"), "tat_hours case 1");
        same(null, call(p, "tat_hours", null, "2026-03-01T08:00:00Z"), "tat_hours case 2");
        same(null, call(p, "tat_hours", "2026-03-01T08:00:00Z", null), "tat_hours case 3");
        same(null, call(p, "tat_hours", "x", "2026-03-01T08:00:00Z"), "tat_hours case 4");
    }
}
