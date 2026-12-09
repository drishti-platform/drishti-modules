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
package com.ash.drishtiplatform.modules.fcu;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * The Rachana functions of the fcu module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class FcuFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "fcu_days_to_due", "fcu_days_to_due(DUE_DATE, TODAY)",
        "fcu_open_age_days", "fcu_open_age_days(OPENED_ON, TODAY)",
        "fcu_hash_matches", "fcu_hash_matches(SHA256, CHECK_SHA256)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "fcu_days_to_due('2026-03-31', '2026-03-01') = 30",
        "fcu_open_age_days('2026-01-01', '2026-02-01') = 31",
        "fcu_hash_matches('ABCDEF0123', 'abcdef0123') = true");

    @Override
    public String source() {
        return "the fcu module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("fcu_days_to_due", 2, 2, "due_date, as_of_date", "whole days until a due date: due date minus as-of date (negative when past); null when either is missing or not a date",
                args -> fcuDaysToDue(args.get(0), args.get(1))),
            new Provided("fcu_open_age_days", 2, 2, "opened_on, as_of_date", "whole days a matter has been open: as-of date minus opening date; null when either is missing or not a date",
                args -> fcuOpenAgeDays(args.get(0), args.get(1))),
            new Provided("fcu_hash_matches", 2, 2, "stored_sha256, supplied_sha256", "true when two hex digests are equal (case-insensitive, blanks trimmed), compared in constant time; null when either is missing or blank",
                args -> fcuHashMatches(args.get(0), args.get(1))));
    }

    /** Whole days until a due date: due date minus as-of date (negative when past); null when either is missing or not a date. */
    static Long fcuDaysToDue(Object dueDate, Object asOfDate) {
        return Figures.days(asOfDate, dueDate);
    }

    /** Whole days a matter has been open: as-of date minus opening date; null when either is missing or not a date. */
    static Long fcuOpenAgeDays(Object openedOn, Object asOfDate) {
        return Figures.days(openedOn, asOfDate);
    }

    /** True when two hex digests are equal (case-insensitive, blanks trimmed), compared in constant time; null when either is missing or blank. */
    static Boolean fcuHashMatches(Object storedSha256, Object suppliedSha256) {
        return hashMatches(storedSha256, suppliedSha256);
    }

    /** True when two hex digests are equal, ignoring case and surrounding blanks; the comparison takes the same time wherever they differ. */
    static Boolean hashMatches(Object stored, Object supplied) {
        String a = Figures.text(stored);
        String b = Figures.text(supplied);
        if (a == null || b == null || a.isBlank() || b.isBlank()) {
            return null;
        }
        return MessageDigest.isEqual(a.trim().toLowerCase(Locale.ROOT).getBytes(StandardCharsets.UTF_8),
            b.trim().toLowerCase(Locale.ROOT).getBytes(StandardCharsets.UTF_8));
    }
}
