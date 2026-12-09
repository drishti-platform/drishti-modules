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
package com.ash.drishtiplatform.modules.it_operations;

import com.ash.drishtiplatform.api.kernel.api.module.DrishtiModule;
import com.ash.drishtiplatform.api.kernel.api.module.ModuleContext;

/**
 * The it_operations module's entry. The module is content (kinds, contracts, Sutras, BI models, lens, home, console parts): it has no server
 * logic of its own, so starting it only records that it is on. Everything it shows comes through the kernel's public API.
 */
public class ItOperationsModule implements DrishtiModule {

    /** The module's id: the folder, the class loader's name and the events prefix. */
    public static final String ID = "it_operations";

    @Override
    public String id() {
        return ID;
    }

    @Override
    public void start(ModuleContext context) {
        // nothing to start: the module is content; its data is bound by the site (data/needs.yaml)
    }
}
