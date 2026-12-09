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
package com.ash.drishtiplatform.modules.retail_sales;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the retail_sales module. They only do arithmetic on figures the caller passes in (supplied data): nothing is
 * priced or forecast here.
 */
public class RetailSalesFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "retail_growth", "retail_growth(NET_AMOUNT, prior)",
        "retail_lfl_flag", "retail_lfl_flag(SALE_DATE, COMPARABLE_FROM)",
        "retail_basket_value", "retail_basket_value(NET_AMOUNT, BASKETS)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "retail_growth(1100, 1000) = 0.1",
        "retail_lfl_flag('2026-11-28', '2025-05-01') = true",
        "retail_basket_value(7180, 410) = 17.51219512195122");

    @Override
    public String source() {
        return "the retail_sales module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("retail_growth", 2, 2, "current, prior", "growth of current over prior as a fraction ((current - prior) / prior); null when prior is zero or missing",
                args -> growth(num(args.get(0)), num(args.get(1)))),
            new Provided("retail_lfl_flag", 2, 2, "saleDate, comparableFrom", "true when a sale date falls on or after the store's comparable-from date (ISO dates)",
                args -> args.get(0) == null || args.get(1) == null ? null : (Object) (String.valueOf(args.get(0)).compareTo(String.valueOf(args.get(1))) >= 0)),
            new Provided("retail_basket_value", 2, 2, "netAmount, baskets", "average basket value: net amount over the number of baskets; null when no baskets",
                args -> averageBasket(num(args.get(0)), num(args.get(1)))));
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

    static Double growth(Double current, Double prior) {
        return current == null || prior == null || prior == 0.0 ? null : (current - prior) / prior;
    }

    static Double averageBasket(Double net, Double baskets) {
        return net == null || baskets == null || baskets == 0.0 ? null : net / baskets;
    }
}
