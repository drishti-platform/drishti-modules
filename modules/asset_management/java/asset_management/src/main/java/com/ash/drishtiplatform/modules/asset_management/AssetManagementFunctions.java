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
package com.ash.drishtiplatform.modules.asset_management;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the asset_management module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class AssetManagementFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "am_active_weight", "am_active_weight(WEIGHT_PCT, BENCH_WEIGHT_PCT)",
        "am_active_return", "am_active_return(FUND_RETURN_PCT, BENCHMARK_RETURN_PCT)",
        "am_weight", "am_weight(MARKET_VALUE, FUND_TOTAL)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "am_active_weight(5.5, 4) = 1.5",
        "am_active_return(7.2, 6.5) = 0.7",
        "am_weight(25, 200) = 12.5");

    @Override
    public String source() {
        return "the asset_management module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("am_active_weight", 2, 2, "fund_weight, benchmark_weight", "fund weight minus benchmark weight, in percentage points; null when either is missing",
                args -> amActiveWeight(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("am_active_return", 2, 2, "fund_return, benchmark_return", "fund return minus benchmark return, in the units supplied; null when either is missing",
                args -> amActiveReturn(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("am_weight", 2, 2, "value, total", "a value as a share of a total, in percent; null when the total is zero or either is missing",
                args -> amWeight(Figures.num(args.get(0)), Figures.num(args.get(1)))));
    }

    /** Fund weight minus benchmark weight, in percentage points; null when either is missing. */
    static Double amActiveWeight(Double fundWeight, Double benchmarkWeight) {
        return Figures.minus(fundWeight, benchmarkWeight);
    }

    /** Fund return minus benchmark return, in the units supplied; null when either is missing. */
    static Double amActiveReturn(Double fundReturn, Double benchmarkReturn) {
        return Figures.minus(fundReturn, benchmarkReturn);
    }

    /** A value as a share of a total, in percent; null when the total is zero or either is missing. */
    static Double amWeight(Double value, Double total) {
        return Figures.scale(Figures.ratio(value, total), 100.0);
    }
}
