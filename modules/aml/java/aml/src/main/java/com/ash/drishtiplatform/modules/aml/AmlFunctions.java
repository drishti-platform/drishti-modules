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
package com.ash.drishtiplatform.modules.aml;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the aml module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class AmlFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "aml_alert_conversion", "aml_alert_conversion(CASES_FROM_ALERTS, ALERTS)",
        "aml_case_age_days", "aml_case_age_days(OPENED_AT, TODAY)",
        "aml_amount_usd", "aml_amount_usd(AMOUNT, RATE)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "aml_alert_conversion(25, 100) = 0.25",
        "aml_case_age_days('2026-01-01', '2026-01-31') = 30",
        "aml_amount_usd(1000, 1.25) = 1250");

    @Override
    public String source() {
        return "the aml module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("aml_alert_conversion", 2, 2, "alerts_to_case, alerts", "the share of alerts that became a case, as a fraction (alerts_to_case / alerts); null when alerts is zero or either is missing",
                args -> amlAlertConversion(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("aml_case_age_days", 2, 2, "opened_date, as_of_date", "whole days a case has been open: as-of date minus opening date (negative when the as-of date is earlier); ISO dates or timestamps; null when either is missing or not a date",
                args -> amlCaseAgeDays(args.get(0), args.get(1))),
            new Provided("aml_amount_usd", 2, 2, "amount, rate", "an amount at a supplied rate: amount times rate; null when either is missing",
                args -> amlAmountUsd(Figures.num(args.get(0)), Figures.num(args.get(1)))));
    }

    /** The share of alerts that became a case, as a fraction (alerts_to_case / alerts); null when alerts is zero or either is missing. */
    static Double amlAlertConversion(Double alertsToCase, Double alerts) {
        return Figures.ratio(alertsToCase, alerts);
    }

    /** Whole days a case has been open: as-of date minus opening date (negative when the as-of date is earlier); ISO dates or timestamps; null when either is missing or not a date. */
    static Long amlCaseAgeDays(Object openedDate, Object asOfDate) {
        return Figures.days(openedDate, asOfDate);
    }

    /** An amount at a supplied rate: amount times rate; null when either is missing. */
    static Double amlAmountUsd(Double amount, Double rate) {
        return Figures.times(amount, rate);
    }
}
