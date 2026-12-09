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
package com.ash.drishtiplatform.modules.asset_management;

import com.ash.drishtiplatform.api.kernel.api.module.DrishtiModule;
import com.ash.drishtiplatform.api.kernel.api.module.ModuleContext;

/** The asset_management module's entry class: the module is content plus its Rachana functions, so there is nothing to start. */
public class AssetManagementModule implements DrishtiModule {

    /** The module's id: the folder, the class loader's name and the events prefix. */
    public static final String ID = "asset_management";

    @Override
    public String id() {
        return ID;
    }

    @Override
    public void start(ModuleContext context) {
        // nothing to start: the module is content; its data is bound by the site (data/needs.yaml); its functions are the FunctionProvider bean
    }
}
