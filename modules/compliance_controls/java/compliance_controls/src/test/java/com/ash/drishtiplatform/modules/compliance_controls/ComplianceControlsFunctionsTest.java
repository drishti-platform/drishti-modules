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

import static com.ash.drishtiplatform.modules.compliance_controls.WorkedCheck.call;
import static com.ash.drishtiplatform.modules.compliance_controls.WorkedCheck.same;

import java.util.Arrays;
import java.util.List;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** Each function of the compliance_controls module: normal values, missing arguments, zero denominators and the examples of the docs. */
@Tag("kernel")
class ComplianceControlsFunctionsTest {

    private final ComplianceControlsFunctions p = new ComplianceControlsFunctions();

    @Test
    void ccExceptionRate() {
        same(0.05, call(p, "cc_exception_rate", 3, 60), "cc_exception_rate case 0");
        same(null, call(p, "cc_exception_rate", 1, null), "cc_exception_rate case 1");
        same(null, call(p, "cc_exception_rate", null, 2), "cc_exception_rate case 2");
        same(null, call(p, "cc_exception_rate", 1, 0), "cc_exception_rate case 3");
    }

    @Test
    void ccDaysOverdue() {
        same(10, call(p, "cc_days_overdue", "2026-03-01", "2026-03-11"), "cc_days_overdue case 0");
        same(0, call(p, "cc_days_overdue", "2026-03-11", "2026-03-01"), "cc_days_overdue case 1");
        same(0, call(p, "cc_days_overdue", "2026-03-01", "2026-03-01"), "cc_days_overdue case 2");
        same(null, call(p, "cc_days_overdue", null, "2026-03-01"), "cc_days_overdue case 3");
        same(null, call(p, "cc_days_overdue", "2026-03-01", null), "cc_days_overdue case 4");
        same(null, call(p, "cc_days_overdue", "x", "2026-03-01"), "cc_days_overdue case 5");
    }

    @Test
    void ccHashMatches() {
        same(true, call(p, "cc_hash_matches", "ABCDEF0123", "abcdef0123"), "cc_hash_matches case 0");
        same(false, call(p, "cc_hash_matches", "abc", "abd"), "cc_hash_matches case 1");
        same(true, call(p, "cc_hash_matches", " ab12 ", "AB12"), "cc_hash_matches case 2");
        same(false, call(p, "cc_hash_matches", "ab12", "ab123"), "cc_hash_matches case 3");
        same(null, call(p, "cc_hash_matches", "ab12", null), "cc_hash_matches case 4");
        same(null, call(p, "cc_hash_matches", null, "ab12"), "cc_hash_matches case 5");
        same(null, call(p, "cc_hash_matches", "  ", "ab12"), "cc_hash_matches case 6");
    }
}
