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
package com.ash.drishtiplatform.modules.private_markets;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the private_markets module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class PrivateMarketsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "pm_unfunded", "pm_unfunded(COMMITTED_USD, CALLED_USD)",
        "pm_dpi", "pm_dpi(DISTRIBUTED_USD, PAID_IN_USD)",
        "pm_days_stale", "pm_days_stale(REPORT_DATE, RECEIVED_ON)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "pm_unfunded(100, 60) = 40",
        "pm_dpi(45, 60) = 0.75",
        "pm_days_stale('2025-12-31', '2026-02-14') = 45");

    @Override
    public String source() {
        return "the private_markets module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("pm_unfunded", 2, 2, "committed, called", "committed minus called (a check on the reported unfunded amount); null when either is missing",
                args -> pmUnfunded(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("pm_dpi", 2, 2, "distributions, paid_in", "distributions over paid-in capital; null when paid-in is zero or either is missing",
                args -> pmDpi(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("pm_days_stale", 2, 2, "report_date, received_on", "days between the quarter-end (report date) and receipt: received date minus report date; null when either is missing or not a date",
                args -> pmDaysStale(args.get(0), args.get(1))));
    }

    /** Committed minus called (a check on the reported unfunded amount); null when either is missing. */
    static Double pmUnfunded(Double committed, Double called) {
        return Figures.minus(committed, called);
    }

    /** Distributions over paid-in capital; null when paid-in is zero or either is missing. */
    static Double pmDpi(Double distributions, Double paidIn) {
        return Figures.ratio(distributions, paidIn);
    }

    /** Days between the quarter-end (report date) and receipt: received date minus report date; null when either is missing or not a date. */
    static Long pmDaysStale(Object reportDate, Object receivedOn) {
        return Figures.days(reportDate, receivedOn);
    }
}
