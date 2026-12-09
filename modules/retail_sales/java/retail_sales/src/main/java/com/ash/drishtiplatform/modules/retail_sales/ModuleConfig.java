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
package com.ash.drishtiplatform.modules.retail_sales;

import com.ash.drishtiplatform.api.kernel.api.function.FunctionProvider;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Spring wiring of the module's small server part: its Rachana functions and its read-only API. */
@Configuration
public class ModuleConfig {

    /** The Rachana functions the module adds. */
    @Bean
    public FunctionProvider retailFunctions() {
        return new RetailSalesFunctions();
    }

    /** The module's API, under /api/v1/retail_sales/. */
    @Bean
    public RetailSalesController retailApi() {
        return new RetailSalesController();
    }
}
