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
package com.ash.drishtiplatform.modules.sacvapy.engines;

import com.ash.drishtiplatform.api.engine.Descriptors;
import com.ash.drishtiplatform.engines.worker.WorkerEngine;

/** The generated class of the engine sa-cva-bacva: its descriptor and the Python class it runs (BaCva). */
public final class BaCvaEngine extends WorkerEngine {

    public BaCvaEngine() {
        super(Descriptors.of(BaCvaEngine.class, "sa-cva-bacva"), BaCvaEngine.class.getClassLoader(),
                "python:sa_cva.engines:BaCva");
    }
}
