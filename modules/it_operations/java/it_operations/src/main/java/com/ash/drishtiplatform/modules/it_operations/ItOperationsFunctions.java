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
package com.ash.drishtiplatform.modules.it_operations;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the it_operations module. They only do arithmetic on figures the caller passes in (supplied data): nothing is
 * priced or forecast here.
 */
public class ItOperationsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "ops_availability", "ops_availability(GOOD_EVENTS, TOTAL_EVENTS)",
        "ops_error_budget_left", "ops_error_budget_left(TARGET, ATTAINMENT)",
        "ops_cost_per_unit", "ops_cost_per_unit(COST, UNITS)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "ops_availability(9992100, 10000000) = 0.99921",
        "ops_error_budget_left(0.999, 0.9995) = 0.5",
        "ops_cost_per_unit(212.4, 24) = 8.85");

    @Override
    public String source() {
        return "the it_operations module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("ops_availability", 2, 2, "good, total", "good events over total events as a fraction; null when total is zero or missing",
                args -> ratioOf(num(args.get(0)), num(args.get(1)))),
            new Provided("ops_error_budget_left", 2, 2, "target, attainment", "share of the error budget left: 1 - (1 - attainment) / (1 - target); null when target is 1 or a value is missing",
                args -> budgetLeft(num(args.get(0)), num(args.get(1)))),
            new Provided("ops_cost_per_unit", 2, 2, "cost, units", "cost divided by units used; null when units are zero or missing",
                args -> ratioOf(num(args.get(0)), num(args.get(1)))));
    }

    /** A number from an argument, or null when it is missing or not a number. */
    static Double num(Object o) {
        if (o instanceof Number n) {
            return n.doubleValue();
        }
        if (o == null) {
            return null;
        }
        try {
            return Double.parseDouble(String.valueOf(o).trim());
        } catch (NumberFormatException e) {
            return null;
        }
    }

    static Double ratioOf(Double a, Double b) {
        return a == null || b == null || b == 0.0 ? null : a / b;
    }

    static Double budgetLeft(Double target, Double attainment) {
        return target == null || attainment == null || target >= 1.0 ? null : 1.0 - (1.0 - attainment) / (1.0 - target);
    }
}
