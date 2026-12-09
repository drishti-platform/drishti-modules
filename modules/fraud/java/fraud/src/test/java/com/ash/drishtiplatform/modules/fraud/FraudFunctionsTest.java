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
package com.ash.drishtiplatform.modules.fraud;

import static com.ash.drishtiplatform.modules.fraud.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.fraud.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the fraud module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class FraudFunctionsTest {

    private final FraudFunctions p = new FraudFunctions();

    @Test
    void fraudLossRateBps() {
        same(1.25, call(p, "fraud_loss_rate_bps", 12.5, 100000), "fraud_loss_rate_bps case 0");
        same(null, call(p, "fraud_loss_rate_bps", 1, null), "fraud_loss_rate_bps case 1");
        same(null, call(p, "fraud_loss_rate_bps", null, 2), "fraud_loss_rate_bps case 2");
        same(null, call(p, "fraud_loss_rate_bps", 1, 0), "fraud_loss_rate_bps case 3");
    }

    @Test
    void fraudAlertPrecision() {
        same(0.25, call(p, "fraud_alert_precision", 30, 120), "fraud_alert_precision case 0");
        same(null, call(p, "fraud_alert_precision", 1, null), "fraud_alert_precision case 1");
        same(null, call(p, "fraud_alert_precision", null, 2), "fraud_alert_precision case 2");
        same(null, call(p, "fraud_alert_precision", 1, 0), "fraud_alert_precision case 3");
    }

    @Test
    void fraudMinutesToSla() {
        same(40, call(p, "fraud_minutes_to_sla", "2026-03-01T10:00:00Z", "2026-03-01T10:20:00Z", 60), "fraud_minutes_to_sla case 0");
        same(-30.0, call(p, "fraud_minutes_to_sla", "2026-03-01T10:00:00Z", "2026-03-01T11:30:00Z", 60), "fraud_minutes_to_sla case 1");
        same(40.0, call(p, "fraud_minutes_to_sla", "2026-03-01T10:00:00", "2026-03-01T10:20:00+00:00", 60), "fraud_minutes_to_sla case 2");
        same(null, call(p, "fraud_minutes_to_sla", null, "2026-03-01T10:20:00Z", 60), "fraud_minutes_to_sla case 3");
        same(null, call(p, "fraud_minutes_to_sla", "2026-03-01T10:00:00Z", "2026-03-01T10:20:00Z", null), "fraud_minutes_to_sla case 4");
        same(null, call(p, "fraud_minutes_to_sla", "x", "2026-03-01T10:20:00Z", 60), "fraud_minutes_to_sla case 5");
    }
}
