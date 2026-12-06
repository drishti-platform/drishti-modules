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
package com.ash.drishti.modules.workforce;

import com.ash.drishti.kernel.api.module.DrishtiModule;
import com.ash.drishti.kernel.api.module.ModuleContext;

/** The workforce module's entry point: the kernel starts and stops it. The module is content (packs, lenses, BI, console), so there is nothing to start. */
public class WorkforceModule implements DrishtiModule {

    @Override
    public String id() {
        return "workforce";
    }

    @Override
    public void start(ModuleContext context) {
        // content only: no server part to start
    }
}
