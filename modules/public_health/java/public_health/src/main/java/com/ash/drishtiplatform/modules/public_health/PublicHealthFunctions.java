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
package com.ash.drishtiplatform.modules.public_health;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the public_health module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class PublicHealthFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "rate_per_100k", "rate_per_100k(CASES, population)",
        "change_pct", "change_pct(VALUE, previous)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "rate_per_100k(50, 200000) = 25",
        "change_pct(110, 100) = 10");

    @Override
    public String source() {
        return "the public_health module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("rate_per_100k", 2, 2, "cases, population", "cases per 100,000 people: cases / population * 100000; the population comes from the caller or an indicator; null when it is zero or either is missing",
                args -> ratePer100k(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("change_pct", 2, 2, "value, previous", "relative change between two supplied values, in percent: (value - previous) / previous * 100; null when previous is zero or either is missing",
                args -> changePct(Figures.num(args.get(0)), Figures.num(args.get(1)))));
    }

    /** Cases per 100,000 people: cases / population * 100000; the population comes from the caller or an indicator; null when it is zero or either is missing. */
    static Double ratePer100k(Double cases, Double population) {
        return Figures.scale(Figures.ratio(cases, population), 100000.0);
    }

    /** Relative change between two supplied values, in percent: (value - previous) / previous * 100; null when previous is zero or either is missing. */
    static Double changePct(Double value, Double previous) {
        return Figures.scale(Figures.ratio(Figures.minus(value, previous), previous), 100.0);
    }
}
