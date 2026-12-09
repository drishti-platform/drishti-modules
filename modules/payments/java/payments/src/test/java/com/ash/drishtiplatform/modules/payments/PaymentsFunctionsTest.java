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
package com.ash.drishtiplatform.modules.payments;

import static com.ash.drishtiplatform.modules.payments.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.payments.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the payments module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class PaymentsFunctionsTest {

    private final PaymentsFunctions p = new PaymentsFunctions();

    @Test
    void payStpRate() {
        same(95, call(p, "pay_stp_rate", 200, 10), "pay_stp_rate case 0");
        same(100.0, call(p, "pay_stp_rate", 200, 0), "pay_stp_rate case 1");
        same(null, call(p, "pay_stp_rate", 0, 0), "pay_stp_rate case 2");
        same(null, call(p, "pay_stp_rate", 1, null), "pay_stp_rate case 3");
        same(null, call(p, "pay_stp_rate", null, 2), "pay_stp_rate case 4");
    }

    @Test
    void payNetPosition() {
        same(-150.0, call(p, "pay_net_position", 500, 650), "pay_net_position case 0");
        same(null, call(p, "pay_net_position", 1, null), "pay_net_position case 1");
        same(null, call(p, "pay_net_position", null, 2), "pay_net_position case 2");
    }

    @Test
    void payMinutesToCutoff() {
        same(90, call(p, "pay_minutes_to_cutoff", "2026-03-02T14:30:00", "16:00"), "pay_minutes_to_cutoff case 0");
        same(-30.0, call(p, "pay_minutes_to_cutoff", "2026-03-02T14:30:00", "2026-03-02T14:00:00"), "pay_minutes_to_cutoff case 1");
        same(90.0, call(p, "pay_minutes_to_cutoff", "14:30", "16:00"), "pay_minutes_to_cutoff case 2");
        same(90.5, call(p, "pay_minutes_to_cutoff", "2026-03-02 14:30:00", "16:00:30"), "pay_minutes_to_cutoff case 3");
        same(90.0, call(p, "pay_minutes_to_cutoff", "2026-03-02T14:30:00+01:00", "16:00"), "pay_minutes_to_cutoff case 4");
        same(null, call(p, "pay_minutes_to_cutoff", null, "16:00"), "pay_minutes_to_cutoff case 5");
        same(null, call(p, "pay_minutes_to_cutoff", "14:30", null), "pay_minutes_to_cutoff case 6");
        same(null, call(p, "pay_minutes_to_cutoff", "noon", "16:00"), "pay_minutes_to_cutoff case 7");
        same(null, call(p, "pay_minutes_to_cutoff", "14:30", "late"), "pay_minutes_to_cutoff case 8");
    }
}
