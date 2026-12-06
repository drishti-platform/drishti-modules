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
package com.ash.drishti.modules.climate;

import com.ash.drishti.kernel.api.module.DrishtiModule;
import com.ash.drishti.kernel.api.module.ModuleContext;

/** The climate-and-emissions module's entry point: the kernel starts and stops it. The module is content (packs, lenses, BI, console), so there is nothing to start. */
public class ClimateModule implements DrishtiModule {

    @Override
    public String id() {
        return "climate-and-emissions";
    }

    @Override
    public void start(ModuleContext context) {
        // content only: no server part to start
    }
}
