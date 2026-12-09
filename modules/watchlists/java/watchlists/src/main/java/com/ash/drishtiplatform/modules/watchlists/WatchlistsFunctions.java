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
package com.ash.drishtiplatform.modules.watchlists;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * The Rachana functions of the watchlists module: plain arithmetic on supplied figures. None is a model, a score, a forecast or a valuation.
 * Every function returns null (never throws) when an argument is missing or is not a number or a date, and when a denominator is zero.
 * This class is the one home of the function list: the module's README and GUIDE tables are generated from it (tools/calcjava.py).
 */
public class WatchlistsFunctions implements FunctionProvider {

    /** Each function with an expression over the module's columns, for the docs. */
    public static final Map<String, String> EXAMPLES = Map.of(
        "wl_normalise_key", "wl_normalise_key(ID_VALUE)",
        "wl_days_since_published", "wl_days_since_published(PUBLISHED_ON, TODAY)",
        "wl_keys_equal", "wl_keys_equal(ID_VALUE, PARTY_ID_VALUE)");

    /** Worked values, "name(arguments) = result": shown in the docs and evaluated by the module's test. */
    public static final List<String> WORKED = List.of(
        "wl_normalise_key(' Smith, J. #42 ') = 'SMITHJ42'",
        "wl_days_since_published('2026-02-01', '2026-03-01') = 28",
        "wl_keys_equal('ab-12', 'AB 12') = true");

    @Override
    public String source() {
        return "the watchlists module";
    }

    @Override
    public List<Provided> functions() {
        return List.of(
            new Provided("wl_normalise_key", 1, 1, "value", "the matching key: trimmed, upper case, letters and digits only (spaces and punctuation removed); null when the value is missing",
                args -> wlNormaliseKey(args.get(0))),
            new Provided("wl_days_since_published", 2, 2, "published_on, as_of_date", "whole days since a list version was published: as-of date minus publication date; null when either is missing or not a date",
                args -> wlDaysSincePublished(args.get(0), args.get(1))),
            new Provided("wl_keys_equal", 2, 2, "a, b", "true when two identifiers have the same normalised key (see wl_normalise_key); null when either is missing or has an empty key",
                args -> wlKeysEqual(args.get(0), args.get(1))));
    }

    /** The matching key: trimmed, upper case, letters and digits only (spaces and punctuation removed); null when the value is missing. */
    static String wlNormaliseKey(Object value) {
        return normaliseKey(value);
    }

    /** The key: letters and digits of the trimmed value, upper case. */
    static String normaliseKey(Object value) {
        String s = Figures.text(value);
        if (s == null) {
            return null;
        }
        StringBuilder b = new StringBuilder();
        s.trim().codePoints().filter(Character::isLetterOrDigit).forEach(b::appendCodePoint);
        return b.toString().toUpperCase(Locale.ROOT);
    }

    /** Whole days since a list version was published: as-of date minus publication date; null when either is missing or not a date. */
    static Long wlDaysSincePublished(Object publishedOn, Object asOfDate) {
        return Figures.days(publishedOn, asOfDate);
    }

    /** True when two identifiers have the same normalised key (see wl_normalise_key); null when either is missing or has an empty key. */
    static Boolean wlKeysEqual(Object a, Object b) {
        return keysEqual(a, b);
    }

    /** Equal normalised keys; null when either key is missing or empty (a blank never matches a blank). */
    static Boolean keysEqual(Object a, Object b) {
        String x = normaliseKey(a);
        String y = normaliseKey(b);
        return x == null || y == null || x.isEmpty() || y.isEmpty() ? null : x.equals(y);
    }
}
