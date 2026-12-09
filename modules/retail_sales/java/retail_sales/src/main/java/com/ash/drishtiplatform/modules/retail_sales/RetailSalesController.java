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

import com.ash.drishtiplatform.api.kernel.api.module.ModuleApi;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** The module's read-only API: what it offers (about) and the words, functions and calls it exposes (commands). No data, no state. */
@RestController
@ModuleApi("retail_sales")
public class RetailSalesController {

    static final List<String> WORDS = List.of("RSTO", "RPRD", "RCUS", "RSAL", "RPRM", "RSTK", "RCAL");
    static final List<String> KINDS = List.of("store", "product", "customer", "sales-line", "promotion", "stock-position", "retail-calendar");
    static final List<String> FUNCTIONS = List.of("retail_growth", "retail_lfl_flag", "retail_basket_value");
    static final List<String> CALLS = List.of("GET /about", "GET /surface");

    @GetMapping("/about")
    public Map<String, Object> about() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("id", RetailSalesModule.ID);
        m.put("version", "0.1.0");
        m.put("landing", "home:retail_sales");
        m.put("kinds", KINDS);
        m.put("status", "built: kinds, contracts, BI model, lens, home, commands; planned: see the README");
        return m;
    }

    @GetMapping("/surface")
    public Map<String, Object> surface() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("words", WORDS);
        m.put("cli", "retail");
        m.put("functions", FUNCTIONS);
        m.put("api", CALLS);
        return m;
    }
}
