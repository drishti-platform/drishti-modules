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
package com.ash.drishti.modules.retailsales;

import com.ash.drishti.kernel.api.function.FunctionProvider;
import java.util.List;

/**
 * The Rachana functions of the retail-sales module. They only do arithmetic on figures the caller passes in (supplied data): nothing is
 * priced or forecast here.
 */
public class RetailFunctions implements FunctionProvider {

    @Override
    public String source() {
        return "the retail-sales module";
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
