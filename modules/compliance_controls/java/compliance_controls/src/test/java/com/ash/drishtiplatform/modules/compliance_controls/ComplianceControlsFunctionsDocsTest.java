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

import static org.assertj.core.api.Assertions.assertThat;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider.Provided;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** What the module's docs say is what the provider has: each function is documented once (EXAMPLES, WORKED) and every worked example holds. */
@Tag("kernel")
class ComplianceControlsFunctionsDocsTest {

    private final ComplianceControlsFunctions provider = new ComplianceControlsFunctions();

    @Test
    void everyFunctionHasAnExampleAndAWorkedValueAndNothingElseIsDocumented() {
        List<Provided> all = provider.functions();
        Set<String> names = new HashSet<>();
        for (Provided f : all) {
            assertThat(names.add(f.name())).as("duplicate " + f.name()).isTrue();
            assertThat(f.name()).isEqualTo(f.name().toLowerCase(java.util.Locale.ROOT));
            assertThat(f.description()).as(f.name() + " description").isNotBlank();
            assertThat(f.minArgs()).isLessThanOrEqualTo(f.maxArgs());
            assertThat(ComplianceControlsFunctions.EXAMPLES).as("example of " + f.name()).containsKey(f.name());
            assertThat(ComplianceControlsFunctions.WORKED.stream().filter(w -> w.startsWith(f.name() + "("))).as("worked value of " + f.name()).isNotEmpty();
        }
        assertThat(ComplianceControlsFunctions.EXAMPLES.keySet()).isEqualTo(names);
    }

    @Test
    void everyWorkedExampleHolds() {
        for (String line : ComplianceControlsFunctions.WORKED) {
            WorkedCheck.check(provider, line);
        }
    }

    @Test
    void sourceNamesTheModule() {
        assertThat(provider.source()).contains("compliance_controls");
    }
}
