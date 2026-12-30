---
title: Java modules and engines
audience: Java module developers
summary: "Java modules and engines: chapter 07 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 07 Java modules and engines · [‹ previous](06-commands-functions-pages.md) · [contents](README.md) · [next ›](08-data-and-lake.md)

# Java modules and engines

Write an engine in Java when it needs the whole engine contract (sessions over a snapshot, incremental changes, partitions, explanations, a formula
workbook) or must run at the speed of the JVM next to the server's own memory. Otherwise [Python](04-python-engines.md) is usually easier.
The interfaces, the descriptor keys and the obligations are normative in the
[engine API specification](https://github.com/drishti-platform/drishti-api/blob/main/spec/1/SPEC.md); this chapter shows how to use them and names the
sections. The worked example is `wmean`, the weighted mean of a value by group, in the `engine-sample` project of the Drishti engine API.

```
engine-sample/
  pom.xml
  src/main/java/.../engines/WmeanEngine.java      the engine: lifecycle, opens a session
  src/main/java/.../engines/WmeanSession.java     one snapshot: answers asks, explains, applies changes
  src/main/resources/META-INF/
    services/com.ash.drishtiplatform.api.engine.Engine    one engine class a line
    drishti-engine/wmean.engine.yaml                      the descriptor
  tck/cases/wmean/mean-by-group.yaml              hand-worked cases for the engine kit
```

## The Java model

| Term | Meaning |
|---|---|
| Engine | one object per engine instance: `init`, `start`, `suspend`, `resume`, `shutdown`. It acquires nothing in its constructor |
| Descriptor | what the engine takes and gives: inputs, parameters, outputs, limits, capabilities |
| Snapshot | the state of the world a session is about (a business date, a data version) |
| Session | the engine's loaded state for one snapshot, closed when done |
| Request | the outputs wanted, the parameters, the viewer's visibility and a seed |
| Answer | a status (`COMPLETE`, `PARTIAL`, `NOT_FOUND`), tables, what was missing and a stamp of version, options and request |

The host owns data, security and threads. An engine starts no thread, keeps no timer, reads no clock but the context's and holds nothing derived
from a request outside a session. Module-declared scheduled jobs are planned.

Two other kinds of Java code are not engines in this sense. Module code that is not an engine lives in `java/<id>/`, uses the public kernel API only
(check C1) and takes any thread from the kernel's `ModuleExecutors` (check C15). A connector is a kernel driver, not part of a module
([Connector plugins](#connector-plugins-with-the-plugin-kit)).

## Descriptor

A strict YAML 1.2 file, `META-INF/drishti-engine/<id>.engine.yaml`: a repeated or unknown key is refused (`ENG-1001`). The keys are in SPEC
section 6 and in [R5](R5-engine-descriptor-options.md).

```yaml
engine: 1
id: wmean
version: 1.0.0
api: "0.1.1"
snapshot:
  dimensions: [ { name: date, type: date, label: Business date } ]
inputs:
  observations:
    contract: stats/observation@1
    about: One row per observation. A row without a value or a weight is left out.
    key: [ ID ]
    columns: [ ID, GROUP, VALUE, WEIGHT ]
    scope-columns: [ GROUP ]
    changes: rows
params:
  min-weight: { type: number, default: 0, min: 0, label: Minimum weight, help: Smaller observations are left out. }
outputs:
  mean-by-group:
    title: Weighted mean by group
    params: [ min-weight, what-if ]
    key: [ GROUP ]
    columns:
      - { name: GROUP, type: string,  nullable: false, label: Group }
      - { name: COUNT, type: integer, nullable: false, label: Observations }
      - { name: MEAN,  type: number,  nullable: false, label: Weighted mean, measure: true, exact: bits }
capabilities: [ explain, workbook, incremental, partition, progressive ]
partition: { input: observations, unit: GROUP }
limits:
  memory: { fixed-bytes: 65536, per-row-bytes: { observations: 40 } }
  cancel-latency: 200ms
ui: { group: Statistics, words: [ WMEAN ] }
```

- `api` is the lowest engine API the JAR needs; the host blocks a JAR built for an API it does not provide (`ENG-1002`), and the JAR's manifest
  entry `Engine-Api` states what it was built against.
- `inputs.columns` is all that is delivered. `scope-columns` are the columns a viewer's row rules filter on.
- `capabilities` are promises the kit tests. Declare only what the code does.
- `limits` feed memory accounting and cancellation.

## Engine class

Extend `EngineBase`: it implements the lifecycle, `health()`, `stats()` and the failure words. Pass the descriptor's id and write `session(...)`.
The hooks are `onInit`, `onStart`, `onSuspend`, `onResume`, `onShutdown` and, for an engine that can be impaired while it runs, `healthReasons()`
(one line per failed check, starting with the check's name; [chapter 11](11-health-and-doctor.md)).

```java
public final class WmeanEngine extends EngineBase {

    static final String INPUT = "observations";
    private volatile TableSchema schema;

    public WmeanEngine() {
        super("wmean");                                   // the constructor does no work
    }

    @Override
    protected void onInit(EngineContext context) {
        this.schema = descriptor().schema("mean-by-group");
    }

    @Override
    public Session session(Snapshot snapshot, Inputs inputs, Control control) throws EngineException {
        InputTable t = inputs.table(INPUT);
        if (!t.present()) {
            return new WmeanSession(context(), meter(), schema, snapshot, null, List.of(), null);   // a missing table is an answer
        }
        MemoryBudget.Reservation hold = context().memory().reserve(65_536 + 40L * Math.max(t.rows(), 0), INPUT);
        try {
            Observations.Builder rows = new Observations.Builder();
            control.check();                              // stop if the host asked
            rows.add(t.columns(VIEW));                    // read the columns in place
            return new WmeanSession(context(), meter(), schema, snapshot, rows.build(), List.of(), hold);
        } catch (EngineException | RuntimeException e) {
            hold.close();                                 // release the reservation if the open fails
            throw e;
        }
    }
}
```

Refuse with an `EngineException` that carries a code, a kind and a sentence **written for the person who reads it**:
`new EngineException("ENG-5021", Kind.REFUSED, "no partials to assemble")`. An engine with its own codes lists them in
`META-INF/drishti-engine/<id>.codes.yaml`.

## Session

A session answers asks over one snapshot. `ask` computes; the optional capabilities are interfaces on the session, each matched by a
`capabilities:` entry: `Explaining` (the steps and formula of one figure, which must recompute to it), `Incremental` (row changes without a
reload), `Partitioned` and `Assembling` (partials that assemble to the whole). `control.interim(...)` gives an early estimate.

```java
private Answer compute(Request request, Control control) throws EngineException {
    if (rows == null) {
        return Answers.notFound(context, this, request,
                List.of(new Missing("observations", "stats/observation@1", snapshot, lacking, request.outputs())));
    }
    Filter see = visibility(request);                                  // the rows the viewer may see
    double min = ((Number) request.param("min-weight")).doubleValue();
    Sums sums = Sums.of(rows, see, min, control);                      // a fixed order of summation: the same bits every run
    return Answers.complete(context, this, request, List.of(sums.table(schema)));
}
```

Views of the host's columns are read in place and are valid only while their lease is open ([chapter 15](15-performance.md)). Call
`control.check()` inside every loop of more than a moment, so that a cancelled request stops within `cancel-latency`. Close every memory
reservation when the session closes, and implement `Session.trim` for warm state you can rebuild.

A public method of the session class marked `@EngineFunction(name, version, description)` is a declared function that others can call by name
(SPEC section 19.7); the engine processor in the build indexes them.

## Registration

The host finds engines with `ServiceLoader`. List each class in `META-INF/services/com.ash.drishtiplatform.api.engine.Engine` and give it a public
constructor without parameters:

```
com.ash.drishtiplatform.api.sample.engines.WmeanEngine
```

The class and its descriptor are matched by id (`super("wmean")` and `id: wmean`). An engine id may be shipped by one module only.

## Maven project and parent pom

In a module repository the project is `modules/<id>/engines/<project>/pom.xml`. Its engine dependencies are `provided`: the host shares them, so
they never go inside your JAR. Private libraries are merged into the JAR.

```xml
<dependencies>
  <dependency><groupId>com.ash.drishtiplatform.api.engine</groupId><artifactId>engine-api</artifactId><scope>provided</scope></dependency>
  <dependency><groupId>com.ash.drishtiplatform.api.engine</groupId><artifactId>engine-tck</artifactId><scope>test</scope></dependency>
  <dependency><groupId>com.ash.drishtiplatform.api.engine</groupId><artifactId>engine-processor</artifactId><scope>test</scope></dependency>
</dependencies>
<build>
  <plugins>
    <plugin>
      <artifactId>maven-jar-plugin</artifactId>
      <configuration><archive><manifestEntries><Engine-Api>${engine.api.built}</Engine-Api></manifestEntries></archive></configuration>
    </plugin>
  </plugins>
</build>
```

The module's own `pom.xml` takes its parent from the repository's root pom, whose parent is the SDK's `drishti-module-parent` at the version in
`sdk.pin` ([chapter 14](14-packaging-release.md)). Build with JDK 25 and a Maven repository folder of your own:

```bash
export JAVA_HOME=<JDK 25 folder> MAVEN_OPTS="-Dmaven.repo.local=<your Maven repository folder>"
mvn -B -f modules/<id>/pom.xml -s <Drishti home>/sdk/settings.xml clean verify -Ddrishti.home=<Drishti home>
```

The kit runs on the packaged JAR ([chapter 13](13-testing.md)). Name the JAR in the module and give each engine its host settings:

```yaml
 # module.yaml
engines:
  jars: [my_module.jar]
---
 # engines/wmean.yaml: the host's settings of the engine (a site's config/engines/wmean.yaml wins)
drishti:
  engines:
    wmean:
      enabled: true
      inputs:   { observations: { kinds: [ observation ] } }
      outputs:  { mean-by-group: { store: { lake: "${lake.root}/my_module", table: mean-by-group, mode: by-snapshot } } }
      triggers: [ { on: data-version, ask: refresh } ]
      asks:     { refresh: { outputs: [ mean-by-group ], as: system } }
      access:   { visibility: row-rules }
```

Check what runs, three ways:

| Way | What to do |
|---|---|
| UI | Admin → Engines lists each JAR, its hash, its engines and versions, and each engine's state in words |
| CLI | `python tools/drishti.py server engines list`, `server engines show wmean` |
| YAML | `engines/wmean.yaml` holds `enabled` and the bindings; a site overrides it in `config/engines/wmean.yaml` |

<!-- screenshot: Admin, Engines, with the sample engine loaded -->

A JAR that belongs to no module is copied into the install's `lib/engines` with its settings in `config/engines/<id>.yaml`, and found at the next
start. Every setting is in the
[configuration reference](https://github.com/drishti-platform/drishti/blob/main/docs/admin/CONFIGURATION.md).

## Connector plugins with the plugin kit

A connector is a plugin that reads one type of store; a module does not carry connector code or connection settings. It names the kinds it needs,
and a pack may ship a **connector template** whose hosts and secrets are `${...}` placeholders
([chapter 5](05-python-stores-feeds.md), [chapter 12](12-security.md)). Write a plugin only when no shipped connector reads your store:

- implement `SourcePlugin` from `drishti-plugin-api`, the frozen contract;
- take shared helpers from `drishti-plugin-kit` (the type-ahead index, the data folder and write guard, TLS and proxy support), imported through
  `drishti-api-bom`. The kit is outside the compatibility promise: it may change in any release;
- pass the contract tests of `drishti-testkit`;
- give `health()` words a person can act on, and answer `DOWN` while a store is unreachable instead of returning empty results.

The full walk-through, from the SPI to a worked plugin, is chapter 10 of the
[server developer guide](https://github.com/drishti-platform/drishti/blob/main/docs/guides/DEVELOPER_GUIDE.md).

## Node limits an engine must obey

The host computes what each caller may see and passes it in `request.visibility()` (SPEC section 8.6):

- **Row rules.** `visibility().rows()` holds a filter for every input that declares `scope-columns`. Apply it to every read, and refuse a request
  that names none (`ENG-4002`). Nothing is read as "all" by default.
- **Node grants.** When the engine file names `access.grants`, `visibility().grants()` says which hierarchy nodes the caller may see, at
  `aggregate` or `positions` level. Refuse a request whose grants are null (`ENG-4001`). Answer a node outside the grants exactly as one that does
  not exist, and never a count of hidden rows.
- **Signature.** Any cache of a viewer's view is keyed by `visibility().signature()`.
- **Filter equivalence.** The answer under a visibility equals the answer over only the rows it allows. The kit proves it.

```java
Filter see = request.visibility() == null ? null : request.visibility().rows().get("observations");
if (see == null) {
    throw new EngineException("ENG-4002", Kind.NOT_PERMITTED, "the request names no rows of observations it may read");
}
```

```yaml
 # engines/<id>.yaml: where the grants come from, and what a role with no entry gets
access:
  grants: { from: drishti.my_module.access, unlisted: none, levels: [ aggregate, positions ] }
  direct: admin        # the host's own engine routes answer administrators only: use it when the module applies limits the host does not know
```

With security switched off there are no roles, so every node is granted to everyone: see [chapter 12](12-security.md).

## Rules of a good engine

- **Deterministic.** The same inputs, parameters and seed give the same bits: fixed summation order, no clock, no unseeded random number.
- **Honest.** A missing table is `NOT_FOUND` naming it; an engine never estimates or prices to fill one.
- **Bounded.** Reserve memory before taking more than 1 MB; check `control` in loops; state `limits` truthfully.
- **Isolated.** Nothing per viewer in a static field or a shared cache; sessions share nothing mutable.
- **Contained.** No socket, process, thread or `System.exit`; rows come only through `Inputs`. The kit scans the classes.
- **Cheap to ask.** `health()`, `stats()` and `descriptor()` never block or do I/O.

---
Guide › 07 Java modules and engines · [‹ previous](06-commands-functions-pages.md) · [contents](README.md) · [next ›](08-data-and-lake.md)
