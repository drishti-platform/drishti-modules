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
package com.ash.drishti.modules.insurance;

import com.ash.drishti.kernel.api.function.FunctionProvider;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the insurance module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class InsuranceFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "loss_ratio", "loss_ratio(AMOUNT, GROSS_PREMIUM)",
        "age_to_age", "age_to_age(AMOUNT, previous)",
        "cumulate", "cumulate(AMOUNT)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "loss_ratio(650, 1000) = 0.65",
        "age_to_age(150, 120) = 1.25",
        "cumulate([10, 5, -3]) = [10, 15, 12]");

    @Override
    public String source() {
        return "the insurance module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("loss_ratio", 2, 2, "incurred, premium", "supplied incurred over supplied premium, as a fraction (an observed ratio, not a forecast); null when premium is zero or either is missing",
                args -> lossRatio(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("age_to_age", 2, 2, "cell, previous_cell", "the observed ratio of a triangle cell to the one before it in the same row; no factor is selected or projected; null when the previous cell is zero or either is missing",
                args -> ageToAge(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("cumulate", 1, 1, "amount", "running total of supplied movements along a period: a list of movements gives the list of running totals (a missing movement gives null at its place and adds nothing), a single number is its own total; null when missing",
                args -> cumulate(args.get(0))));
    }

    /** Supplied incurred over supplied premium, as a fraction (an observed ratio, not a forecast); null when premium is zero or either is missing. */
    static Double lossRatio(Double incurred, Double premium) {
        return Figures.ratio(incurred, premium);
    }

    /** The observed ratio of a triangle cell to the one before it in the same row; no factor is selected or projected; null when the previous cell is zero or either is missing. */
    static Double ageToAge(Double cell, Double previousCell) {
        return Figures.ratio(cell, previousCell);
    }

    /** Running total of supplied movements along a period: a list of movements gives the list of running totals (a missing movement gives null at its place and adds nothing), a single number is its own total; null when missing. */
    static Object cumulate(Object amount) {
        return runningTotals(amount);
    }

    /** Running totals of a list (or array) of movements; a number is its own total; null for anything else. */
    static Object runningTotals(Object amount) {
        if (amount instanceof Collection<?> c) {
            List<Double> out = new ArrayList<>();
            double total = 0.0;
            for (Object o : c) {
                Double d = Figures.num(o);
                if (d == null) {
                    out.add(null);
                } else {
                    total += d;
                    out.add(total);
                }
            }
            return out;
        }
        return Figures.num(amount);
    }
}
