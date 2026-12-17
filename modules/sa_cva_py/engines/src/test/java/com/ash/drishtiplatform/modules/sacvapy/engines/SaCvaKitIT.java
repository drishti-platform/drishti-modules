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

import static org.assertj.core.api.Assertions.assertThat;

import com.ash.drishtiplatform.api.engine.tck.KitRun;
import java.nio.file.Path;
import java.util.List;
import org.junit.jupiter.api.Test;

/**
 * The engine kit on the packaged engine JAR, as a host meets it: the engine is registered and delivered (descriptor matched to its generated class, the worker
 * package, the author's package and the parameter file in the JAR), and the SA-CVA engine, over a real Python worker, answers the hand-worked case of one
 * USD 5Y sensitivity of 1000 (weighted 0.74 percent: 7.4), and the BA-CVA engine answers one sovereign netting set (capital 2264.35), each from the table the host hands over. The kit runs every case twice and its laws.
 */
class SaCvaKitIT {

    private static void run(String id) throws Exception {
        List<KitRun.Report> reports = KitRun.jar(Path.of(System.getProperty("engine.jar")),
                new KitRun.Settings(Path.of(System.getProperty("engine.cases")), Path.of(System.getProperty("engine.kit.out"), id), null, id));
        assertThat(reports).extracting(KitRun.Report::engine).containsExactly(id);
        assertThat(reports.get(0).failures()).isEmpty();
    }

    @Test
    void theSaCvaEnginePassesTheKitOnTheShell() throws Exception {
        run("sa-cva-sacva");
    }

    @Test
    void theBaCvaEnginePassesTheKitOnTheShell() throws Exception {
        run("sa-cva-bacva");
    }
}
