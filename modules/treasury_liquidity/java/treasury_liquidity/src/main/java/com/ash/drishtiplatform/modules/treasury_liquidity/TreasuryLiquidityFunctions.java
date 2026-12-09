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
package com.ash.drishtiplatform.modules.treasury_liquidity;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the treasury_liquidity module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class TreasuryLiquidityFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "liq_lcr_pct", "liq_lcr_pct(NUMERATOR_USD, DENOMINATOR_USD)",
        "liq_gap", "liq_gap(INFLOWS_USD, OUTFLOWS_USD)",
        "liq_after_haircut", "liq_after_haircut(MARKET_VALUE_USD, HAIRCUT_PCT)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "liq_lcr_pct(120, 100) = 120",
        "liq_gap(80, 120) = -40",
        "liq_after_haircut(1000, 15) = 850");

    @Override
    public String source() {
        return "the treasury_liquidity module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("liq_lcr_pct", 2, 2, "hqla, net_outflows", "stock of liquid assets over net outflows, in percent (a check on the supplied ratio); null when net outflows is zero or either is missing",
                args -> liqLcrPct(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("liq_gap", 2, 2, "inflows, outflows", "inflows minus outflows; null when either is missing",
                args -> liqGap(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("liq_after_haircut", 2, 2, "value, haircut_pct", "value after a supplied haircut: value * (1 - haircut_pct / 100); null when either is missing",
                args -> liqAfterHaircut(Figures.num(args.get(0)), Figures.num(args.get(1)))));
    }

    /** Stock of liquid assets over net outflows, in percent (a check on the supplied ratio); null when net outflows is zero or either is missing. */
    static Double liqLcrPct(Double hqla, Double netOutflows) {
        return Figures.scale(Figures.ratio(hqla, netOutflows), 100.0);
    }

    /** Inflows minus outflows; null when either is missing. */
    static Double liqGap(Double inflows, Double outflows) {
        return Figures.minus(inflows, outflows);
    }

    /** Value after a supplied haircut: value * (1 - haircut_pct / 100); null when either is missing. */
    static Double liqAfterHaircut(Double value, Double haircutPct) {
        return value == null || haircutPct == null ? null : Figures.fin(value * (1.0 - haircutPct / 100.0));
    }
}
