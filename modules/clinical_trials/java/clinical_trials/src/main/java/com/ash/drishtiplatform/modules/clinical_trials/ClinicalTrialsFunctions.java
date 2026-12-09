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
package com.ash.drishtiplatform.modules.clinical_trials;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the clinical_trials module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class ClinicalTrialsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "enrolment_pct", "enrolment_pct(ENROLLED, SITE_TARGET)",
        "days_to_completion", "days_to_completion(PRIMARY_COMPLETION_DATE, business_date)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "enrolment_pct(45, 60) = 0.75",
        "days_to_completion('2026-09-30', '2026-09-01') = 29");

    @Override
    public String source() {
        return "the clinical_trials module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("enrolment_pct", 2, 2, "enrolled, target", "enrolled over target, as a fraction; null when the target is zero or missing",
                args -> enrolmentPct(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("days_to_completion", 2, 2, "primary_completion_date, as_of", "days from the business date to the registered primary completion date: completion date minus as-of date (negative when past); null when either is missing or not a date",
                args -> daysToCompletion(args.get(0), args.get(1))));
    }

    /** Enrolled over target, as a fraction; null when the target is zero or missing. */
    static Double enrolmentPct(Double enrolled, Double target) {
        return Figures.ratio(enrolled, target);
    }

    /** Days from the business date to the registered primary completion date: completion date minus as-of date (negative when past); null when either is missing or not a date. */
    static Long daysToCompletion(Object primaryCompletionDate, Object asOf) {
        return Figures.days(asOf, primaryCompletionDate);
    }
}
