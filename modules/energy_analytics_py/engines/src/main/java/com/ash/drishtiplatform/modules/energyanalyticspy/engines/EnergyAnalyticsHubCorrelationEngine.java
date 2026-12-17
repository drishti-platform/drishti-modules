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

/** The generated class of the engine energy-analytics-hub-correlation: its descriptor and the Python class it runs (HubCorrelation). */
public final class EnergyAnalyticsHubCorrelationEngine extends WorkerEngine {

    public EnergyAnalyticsHubCorrelationEngine() {
        super(Descriptors.of(EnergyAnalyticsHubCorrelationEngine.class, "energy-analytics-hub-correlation"), EnergyAnalyticsHubCorrelationEngine.class.getClassLoader(),
                "python:energy_analytics.engines:HubCorrelation");
    }
}
