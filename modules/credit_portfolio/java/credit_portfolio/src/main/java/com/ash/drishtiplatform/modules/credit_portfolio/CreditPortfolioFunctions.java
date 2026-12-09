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
package com.ash.drishtiplatform.modules.credit_portfolio;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the credit_portfolio module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class CreditPortfolioFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "ecl_check", "ecl_check(EAD_USD, PD_PCT, LGD_PCT)",
        "credit_coverage", "credit_coverage(ECL_USD, EAD_USD)",
        "credit_ltv", "credit_ltv(OUTSTANDING_USD, VALUE_USD)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "ecl_check(1000000, 2, 45) = 9000",
        "credit_coverage(9000, 1000000) = 0.009",
        "credit_ltv(800, 1000) = 0.8");

    @Override
    public String source() {
        return "the credit_portfolio module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("ecl_check", 3, 3, "ead, pd_pct, lgd_pct", "EAD times PD times LGD (both in percent), to compare with the supplied ECL; null when any is missing",
                args -> eclCheck(Figures.num(args.get(0)), Figures.num(args.get(1)), Figures.num(args.get(2)))),
            new Provided("credit_coverage", 2, 2, "ecl, exposure", "provision over exposure, as a fraction; null when exposure is zero or either is missing",
                args -> creditCoverage(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("credit_ltv", 2, 2, "exposure, collateral_value", "exposure over collateral value, as a fraction; null when the collateral value is zero or either is missing",
                args -> creditLtv(Figures.num(args.get(0)), Figures.num(args.get(1)))));
    }

    /** EAD times PD times LGD (both in percent), to compare with the supplied ECL; null when any is missing. */
    static Double eclCheck(Double ead, Double pdPct, Double lgdPct) {
        return ead == null || pdPct == null || lgdPct == null ? null : Figures.fin(ead * pdPct * lgdPct / 10000.0);
    }

    /** Provision over exposure, as a fraction; null when exposure is zero or either is missing. */
    static Double creditCoverage(Double ecl, Double exposure) {
        return Figures.ratio(ecl, exposure);
    }

    /** Exposure over collateral value, as a fraction; null when the collateral value is zero or either is missing. */
    static Double creditLtv(Double exposure, Double collateralValue) {
        return Figures.ratio(exposure, collateralValue);
    }
}
