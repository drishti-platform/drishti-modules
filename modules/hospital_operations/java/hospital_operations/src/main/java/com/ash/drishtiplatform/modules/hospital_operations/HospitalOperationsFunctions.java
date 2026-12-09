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
package com.ash.drishtiplatform.modules.hospital_operations;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the hospital_operations module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class HospitalOperationsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "occupancy_pct", "occupancy_pct(BEDS_OCCUPIED, BEDS_OPEN)",
        "staffing_cover", "staffing_cover(ACTUAL_FTE, PLANNED_FTE)",
        "theatre_utilisation", "theatre_utilisation(USED_MIN, PLANNED_MIN)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "occupancy_pct(42, 50) = 0.84",
        "staffing_cover(18, 20) = 0.9",
        "theatre_utilisation(420, 480) = 0.875");

    @Override
    public String source() {
        return "the hospital_operations module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("occupancy_pct", 2, 2, "occupied, open", "occupied beds over open beds, as a fraction; null when no beds are open or either is missing",
                args -> occupancyPct(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("staffing_cover", 2, 2, "actual_fte, planned_fte", "actual over planned FTE, as a fraction; null when planned is zero or either is missing",
                args -> staffingCover(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("theatre_utilisation", 2, 2, "used_min, planned_min", "minutes used over minutes planned, as a fraction; null when planned is zero or either is missing",
                args -> theatreUtilisation(Figures.num(args.get(0)), Figures.num(args.get(1)))));
    }

    /** Occupied beds over open beds, as a fraction; null when no beds are open or either is missing. */
    static Double occupancyPct(Double occupied, Double open) {
        return Figures.ratio(occupied, open);
    }

    /** Actual over planned FTE, as a fraction; null when planned is zero or either is missing. */
    static Double staffingCover(Double actualFte, Double plannedFte) {
        return Figures.ratio(actualFte, plannedFte);
    }

    /** Minutes used over minutes planned, as a fraction; null when planned is zero or either is missing. */
    static Double theatreUtilisation(Double usedMin, Double plannedMin) {
        return Figures.ratio(usedMin, plannedMin);
    }
}
