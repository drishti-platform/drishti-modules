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
package com.ash.drishtiplatform.modules.compliance_controls;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * The Rachana functions of the compliance_controls module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class ComplianceControlsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "cc_exception_rate", "cc_exception_rate(EXCEPTIONS_FOUND, SAMPLE_SIZE)",
        "cc_days_overdue", "cc_days_overdue(DUE_DATE, TODAY)",
        "cc_hash_matches", "cc_hash_matches(SHA256, CHECK_SHA256)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "cc_exception_rate(3, 60) = 0.05",
        "cc_days_overdue('2026-03-01', '2026-03-11') = 10",
        "cc_hash_matches('ABCDEF0123', 'abcdef0123') = true");

    @Override
    public String source() {
        return "the compliance_controls module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("cc_exception_rate", 2, 2, "exceptions, sample", "exceptions over sample, as a fraction; null when the sample is zero or either is missing",
                args -> ccExceptionRate(Figures.num(args.get(0)), Figures.num(args.get(1)))),
            new Provided("cc_days_overdue", 2, 2, "due_date, as_of_date", "whole days past a due date: as-of date minus due date, 0 when not yet due; null when either is missing or not a date",
                args -> ccDaysOverdue(args.get(0), args.get(1))),
            new Provided("cc_hash_matches", 2, 2, "stored_sha256, supplied_sha256", "true when two hex digests are equal (case-insensitive, blanks trimmed), compared in constant time; null when either is missing or blank",
                args -> ccHashMatches(args.get(0), args.get(1))));
    }

    /** Exceptions over sample, as a fraction; null when the sample is zero or either is missing. */
    static Double ccExceptionRate(Double exceptions, Double sample) {
        return Figures.ratio(exceptions, sample);
    }

    /** Whole days past a due date: as-of date minus due date, 0 when not yet due; null when either is missing or not a date. */
    static Long ccDaysOverdue(Object dueDate, Object asOfDate) {
        return overdue(Figures.days(dueDate, asOfDate));
    }

    /** Days past due, never negative; null when the days are unknown. */
    static Long overdue(Long days) {
        return days == null ? null : Math.max(0L, days);
    }

    /** True when two hex digests are equal (case-insensitive, blanks trimmed), compared in constant time; null when either is missing or blank. */
    static Boolean ccHashMatches(Object storedSha256, Object suppliedSha256) {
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
