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

import static com.ash.drishtiplatform.modules.watchlists.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.watchlists.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the watchlists module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class WatchlistsFunctionsTest {

    private final WatchlistsFunctions p = new WatchlistsFunctions();

    @Test
    void wlNormaliseKey() {
        same("SMITHJ42", call(p, "wl_normalise_key", " Smith, J. #42 "), "wl_normalise_key case 0");
        same("AB12CD", call(p, "wl_normalise_key", "ab-12 c.d"), "wl_normalise_key case 1");
        same("", call(p, "wl_normalise_key", ""), "wl_normalise_key case 2");
        same("", call(p, "wl_normalise_key", "--"), "wl_normalise_key case 3");
        same(null, call(p, "wl_normalise_key", (Object) null), "wl_normalise_key case 4");
        same("4711", call(p, "wl_normalise_key", 4711), "wl_normalise_key case 5");
        same("STRASSE5", call(p, "wl_normalise_key", "straße 5"), "wl_normalise_key case 6");
    }

    @Test
    void wlDaysSincePublished() {
        same(28, call(p, "wl_days_since_published", "2026-02-01", "2026-03-01"), "wl_days_since_published case 0");
        same(null, call(p, "wl_days_since_published", null, "2026-01-03"), "wl_days_since_published case 1");
        same(null, call(p, "wl_days_since_published", "2026-01-03", null), "wl_days_since_published case 2");
        same(null, call(p, "wl_days_since_published", "not a date", "2026-01-03"), "wl_days_since_published case 3");
        same(-28, call(p, "wl_days_since_published", "2026-03-01", "2026-02-01"), "wl_days_since_published case 4");
    }

    @Test
    void wlKeysEqual() {
        same(true, call(p, "wl_keys_equal", "ab-12", "AB 12"), "wl_keys_equal case 0");
        same(false, call(p, "wl_keys_equal", "ab12", "ab13"), "wl_keys_equal case 1");
        same(null, call(p, "wl_keys_equal", null, "x"), "wl_keys_equal case 2");
        same(null, call(p, "wl_keys_equal", "x", null), "wl_keys_equal case 3");
        same(null, call(p, "wl_keys_equal", "--", "  "), "wl_keys_equal case 4");
        same(null, call(p, "wl_keys_equal", "--", "a"), "wl_keys_equal case 5");
    }
}
