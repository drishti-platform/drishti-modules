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

import com.ash.drishtiplatform.api.kernel.api.module.ModuleApi;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** The module's read-only API: what it offers (about) and the words, functions and calls it exposes (commands). No data, no state. */
@RestController
@ModuleApi("it_operations")
public class ItOperationsController {

    static final List<String> WORDS = List.of("SVC", "HOST", "MET", "INC", "CHG", "SLO", "SLOR", "COST", "CAPO", "CAPP");
    static final List<String> KINDS = List.of("service", "machine", "metric-sample", "incident", "change", "slo", "slo-result", "cloud-cost", "capacity-observation", "capacity-plan");
    static final List<String> FUNCTIONS = List.of("ops_availability", "ops_error_budget_left", "ops_cost_per_unit");
    static final List<String> CALLS = List.of("GET /about", "GET /surface");

    @GetMapping("/about")
    public Map<String, Object> about() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("id", ItOperationsModule.ID);
        m.put("version", "0.1.0");
        m.put("landing", "home:it_operations");
        m.put("kinds", KINDS);
        m.put("status", "built: kinds, contracts, BI model, lens, home, commands; planned: see the README");
        return m;
    }

    @GetMapping("/surface")
    public Map<String, Object> surface() {
        Map<String, Object> m = new LinkedHashMap<>();
        m.put("words", WORDS);
        m.put("cli", "ops");
        m.put("functions", FUNCTIONS);
        m.put("api", CALLS);
        return m;
    }
}
