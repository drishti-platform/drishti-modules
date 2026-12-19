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

import static org.assertj.core.api.Assertions.assertThat;

import com.ash.drishtiplatform.api.engine.tck.KitRun;
import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The engine kit on the packaged engine JAR, as a host meets it: the seven engines are registered and delivered (descriptor matched to its generated class,
 * the worker package and the author's package in the JAR), and the price-profile engine, over a real Python worker, answers the hand-worked day of
 * hourly prices 1 to 24 (mean 12.5) from the tables the host hands over. The kit runs every case twice and its laws.
 */
class EnergyAnalyticsKitIT {

    @Test
    void thePriceProfileEnginePassesTheKitOnTheShell() throws Exception {
        List<KitRun.Report> reports = KitRun.jar(Path.of(System.getProperty("engine.jar")),
                new KitRun.Settings(Path.of(System.getProperty("engine.cases")), Path.of(System.getProperty("engine.kit.out")), null, "energy-analytics-price-profile"));
        assertThat(reports).extracting(KitRun.Report::engine).containsExactly("energy-analytics-price-profile");
        assertThat(reports.get(0).failures()).isEmpty();
    }
}
