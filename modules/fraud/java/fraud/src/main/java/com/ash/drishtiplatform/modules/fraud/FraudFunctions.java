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

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the fraud module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class FraudFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "fraud_loss_rate_bps", "fraud_loss_rate_bps(LOSS_USD, VOLUME_USD)",
        "fraud_alert_precision", "fraud_alert_precision(CONFIRMED, ALERTS)",
        "fraud_minutes_to_sla", "fraud_minutes_to_sla(RAISED_AT, NOW, SLA_MINUTES)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "fraud_loss_rate_bps(12.5, 100000) = 1.25",
        "fraud_alert_precision(30, 120) = 0.25",
        "fraud_minutes_to_sla('2026-03-01T10:00:00Z', '2026-03-01T10:20:00Z', 60) = 40");

    @Override
    public String source() {
        return "the fraud module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("fraud_loss_rate_bps", 2, 2, "loss, volume", "booked loss over transaction volume, in basis points (loss / volume * 10000); null when volume is zero or either is missing",
                args -> fraudLossRateBps(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("fraud_alert_precision", 2, 2, "confirmed, alerts", "confirmed alerts over alerts, as a fraction; null when alerts is zero or either is missing",
                args -> fraudAlertPrecision(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("fraud_minutes_to_sla", 3, 3, "raised_ts, now_ts, sla_minutes", "minutes left before the queue's target: sla_minutes minus the minutes from raised_ts to now_ts (negative when past); timestamps without an offset are read as UTC; null when any is missing or not a timestamp",
                args -> fraudMinutesToSla(args.get(0), args.get(1), Figures.num(args.get(2)))));
    }

    /** Booked loss over transaction volume, in basis points (loss / volume * 10000); null when volume is zero or either is missing. */
    static Double fraudLossRateBps(Double loss, Double volume) {
        return Figures.scale(Figures.ratio(loss, volume), 10000.0);
    }

    /** Confirmed alerts over alerts, as a fraction; null when alerts is zero or either is missing. */
    static Double fraudAlertPrecision(Double confirmed, Double alerts) {
        return Figures.ratio(confirmed, alerts);
    }

    /** Minutes left before the queue's target: sla_minutes minus the minutes from raised_ts to now_ts (negative when past); timestamps without an offset are read as UTC; null when any is missing or not a timestamp. */
    static Double fraudMinutesToSla(Object raisedTs, Object nowTs, Double slaMinutes) {
        return Figures.minus(slaMinutes, Figures.minutes(raisedTs, nowTs));
    }
}
