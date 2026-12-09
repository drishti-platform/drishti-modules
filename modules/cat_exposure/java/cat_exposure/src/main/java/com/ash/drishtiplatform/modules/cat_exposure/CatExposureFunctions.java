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
package com.ash.drishtiplatform.modules.cat_exposure;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the cat_exposure module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class CatExposureFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "cat_utilisation", "cat_utilisation(TIV_USD, CAPACITY_USD)",
        "cat_tiv_share", "cat_tiv_share(TIV_USD, TOTAL_TIV_USD)",
        "cat_headroom", "cat_headroom(CAPACITY_USD, TIV_USD)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "cat_utilisation(750, 1000) = 75",
        "cat_tiv_share(250, 1000) = 25",
        "cat_headroom(1000, 750) = 250");

    @Override
    public String source() {
        return "the cat_exposure module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("cat_utilisation", 2, 2, "accumulation, capacity", "accumulation over capacity, in percent; null when capacity is zero or either is missing",
                args -> catUtilisation(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("cat_tiv_share", 2, 2, "zone_tiv, total_tiv", "a zone's share of the total insured value, in percent; null when the total is zero or either is missing",
                args -> catTivShare(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("cat_headroom", 2, 2, "capacity, accumulation", "capacity minus accumulation (negative when over); null when either is missing",
                args -> catHeadroom(Figures.num(args.get(0)), Figures.num(args.get(1)))));
    }

    /** Accumulation over capacity, in percent; null when capacity is zero or either is missing. */
    static Double catUtilisation(Double accumulation, Double capacity) {
        return Figures.scale(Figures.ratio(accumulation, capacity), 100.0);
    }

    /** A zone's share of the total insured value, in percent; null when the total is zero or either is missing. */
    static Double catTivShare(Double zoneTiv, Double totalTiv) {
        return Figures.scale(Figures.ratio(zoneTiv, totalTiv), 100.0);
    }

    /** Capacity minus accumulation (negative when over); null when either is missing. */
    static Double catHeadroom(Double capacity, Double accumulation) {
        return Figures.minus(capacity, accumulation);
    }
}
