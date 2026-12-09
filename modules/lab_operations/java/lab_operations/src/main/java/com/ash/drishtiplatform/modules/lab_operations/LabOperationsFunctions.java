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
package com.ash.drishtiplatform.modules.lab_operations;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Map;

/**
 * The Rachana functions of the lab_operations module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class LabOperationsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "z_score", "z_score(MEASURED, TARGET, SD)",
        "tat_hours", "tat_hours(RECEIVED_TS, END_TS)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "z_score(10.5, 10, 0.25) = 2",
        "tat_hours('2026-03-01T08:00:00Z', '2026-03-01T14:30:00Z') = 6.5");

    @Override
    public String source() {
        return "the lab_operations module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("z_score", 3, 3, "measured, target, sd", "how many standard deviations a QC measurement is from its supplied target: (measured - target) / sd; null when sd is zero or any is missing",
                args -> zScore(Figures.num(args.get(0)), Figures.num(args.get(1)), Figures.num(args.get(2)))),
            new Provided("tat_hours", 2, 2, "received_ts, reported_ts", "hours from the received timestamp to the reported timestamp (negative when reversed); timestamps without an offset are read as UTC; null when either is missing or not a timestamp",
                args -> tatHours(args.get(0), args.get(1))));
    }

    /** How many standard deviations a QC measurement is from its supplied target: (measured - target) / sd; null when sd is zero or any is missing. */
    static Double zScore(Double measured, Double target, Double sd) {
        return measured == null || target == null || sd == null || sd == 0.0 ? null : Figures.fin((measured - target) / sd);
    }

    /** Hours from the received timestamp to the reported timestamp (negative when reversed); timestamps without an offset are read as UTC; null when either is missing or not a timestamp. */
    static Double tatHours(Object receivedTs, Object reportedTs) {
        return hoursBetween(receivedTs, reportedTs);
    }

    /** Hours between two timestamps. */
    static Double hoursBetween(Object receivedTs, Object reportedTs) {
        Double minutes = Figures.minutes(receivedTs, reportedTs);
        return minutes == null ? null : minutes / 60.0;
    }
}
