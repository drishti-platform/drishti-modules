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

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.time.Duration;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.OffsetDateTime;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the payments module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class PaymentsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "pay_stp_rate", "pay_stp_rate(PAYMENT_COUNT, REJECT_COUNT)",
        "pay_net_position", "pay_net_position(GROSS_IN_USD, GROSS_OUT_USD)",
        "pay_minutes_to_cutoff", "pay_minutes_to_cutoff(NOW, CUTOFF_TIME)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "pay_stp_rate(200, 10) = 95",
        "pay_net_position(500, 650) = -150",
        "pay_minutes_to_cutoff('2026-03-02T14:30:00', '16:00') = 90");

    @Override
    public String source() {
        return "the payments module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("pay_stp_rate", 2, 2, "total, exceptions", "payments without an exception over all payments, in percent: (total - exceptions) / total * 100; null when total is zero or either is missing",
                args -> payStpRate(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("pay_net_position", 2, 2, "gross_in, gross_out", "inflows minus outflows; null when either is missing",
                args -> payNetPosition(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("pay_minutes_to_cutoff", 2, 2, "now_local, cutoff_time", "minutes left before the cut-off (negative when missed); the cut-off is a time of day ('16:00') or a full timestamp; the clock times are local, no zone is applied; null when either is missing or not a time",
                args -> payMinutesToCutoff(args.get(0), args.get(1))));
    }

    /** Payments without an exception over all payments, in percent: (total - exceptions) / total * 100; null when total is zero or either is missing. */
    static Double payStpRate(Double total, Double exceptions) {
        return Figures.scale(Figures.ratio(Figures.minus(total, exceptions), total), 100.0);
    }

    /** Inflows minus outflows; null when either is missing. */
    static Double payNetPosition(Double grossIn, Double grossOut) {
        return Figures.minus(grossIn, grossOut);
    }

    /** Minutes left before the cut-off (negative when missed); the cut-off is a time of day ('16:00') or a full timestamp; the clock times are local, no zone is applied; null when either is missing or not a time. */
    static Double payMinutesToCutoff(Object nowLocal, Object cutoffTime) {
        return minutesToCutoff(nowLocal, cutoffTime);
    }

    /** Minutes from now to the cut-off on the clock: both as full local timestamps when the cut-off has a date, else as times of day. */
    static Double minutesToCutoff(Object nowLocal, Object cutoffTime) {
        LocalDateTime now = localDateTime(nowLocal);
        LocalDateTime cutoff = localDateTime(cutoffTime);
        if (now != null && cutoff != null) {
            return Duration.between(now, cutoff).toMillis() / 60000.0;
        }
        LocalTime a = timeOfDay(nowLocal);
        LocalTime b = timeOfDay(cutoffTime);
        return a == null || b == null ? null : Duration.between(a, b).toMillis() / 60000.0;
    }

    private static LocalDateTime localDateTime(Object o) {
        if (o instanceof LocalDateTime t) {
            return t;
        }
        if (o instanceof OffsetDateTime t) {
            return t.toLocalDateTime();
        }
        String s = Figures.text(o);
        if (s == null || s.length() < 11) {
            return null;
        }
        s = s.trim().replace(' ', 'T');
        try {
            return OffsetDateTime.parse(s).toLocalDateTime();
        } catch (RuntimeException e) {
            // no offset: below
        }
        try {
            return LocalDateTime.parse(s);
        } catch (RuntimeException e) {
            return null;
        }
    }

    private static LocalTime timeOfDay(Object o) {
        if (o instanceof LocalTime t) {
            return t;
        }
        LocalDateTime full = localDateTime(o);
        if (full != null) {
            return full.toLocalTime();
        }
        String s = Figures.text(o);
        if (s == null) {
            return null;
        }
        try {
            return LocalTime.parse(s.trim());
        } catch (RuntimeException e) {
            return null;
        }
    }
}
