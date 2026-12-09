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
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Spring wiring of the module's server part: its Rachana functions. */
@Configuration
public class ModuleConfig {

    /** The Rachana functions the module adds. */
    @Bean
    public FunctionProvider complianceControlsFunctions() {
        return new ComplianceControlsFunctions();
    }
}
