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
package com.ash.drishtiplatform.modules.limits;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the limits module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class LimitsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "lim_utilisation", "lim_utilisation(MEASURE_VALUE, LIMIT_VALUE)",
        "lim_headroom", "lim_headroom(MEASURE_VALUE, LIMIT_VALUE)",
        "lim_percent_over", "lim_percent_over(MEASURE_VALUE, LIMIT_VALUE)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "lim_utilisation(75, 100) = 0.75",
        "lim_headroom(75, 100) = 25",
        "lim_percent_over(120, 100) = 20");

    @Override
    public String source() {
        return "the limits module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("lim_utilisation", 2, 2, "measure, limit", "measure over limit, as a fraction; null when the limit is zero or either is missing",
                args -> limUtilisation(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("lim_headroom", 2, 2, "measure, limit", "limit minus measure (negative when over); null when either is missing",
                args -> limHeadroom(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("lim_percent_over", 2, 2, "measure, limit", "excess of measure over limit in percent of the limit; 0 when not over; null when the limit is zero or either is missing",
                args -> limPercentOver(Figures.num(args.get(0)), Figures.num(args.get(1)))));
    }

    /** Measure over limit, as a fraction; null when the limit is zero or either is missing. */
    static Double limUtilisation(Double measure, Double limit) {
        return Figures.ratio(measure, limit);
    }

    /** Limit minus measure (negative when over); null when either is missing. */
    static Double limHeadroom(Double measure, Double limit) {
        return Figures.minus(limit, measure);
    }

    /** Excess of measure over limit in percent of the limit; 0 when not over; null when the limit is zero or either is missing. */
    static Double limPercentOver(Double measure, Double limit) {
        return Figures.floorZero(Figures.scale(Figures.ratio(Figures.minus(measure, limit), limit), 100.0));
    }
}
