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
package com.ash.drishtiplatform.modules.energyanalyticspy.engines;

import com.ash.drishtiplatform.api.engine.Descriptors;
import com.ash.drishtiplatform.engines.worker.WorkerEngine;

/** The generated class of the engine energy-analytics-price-profile: its descriptor and the Python class it runs (PriceProfile). */
public final class EnergyAnalyticsPriceProfileEngine extends WorkerEngine {

    public EnergyAnalyticsPriceProfileEngine() {
        super(Descriptors.of(EnergyAnalyticsPriceProfileEngine.class, "energy-analytics-price-profile"), EnergyAnalyticsPriceProfileEngine.class.getClassLoader(),
                "python:energy_analytics.engines:PriceProfile");
    }
}
