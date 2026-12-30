---
title: health() and doctor
audience: module developers and operators
summary: "health() and doctor: chapter 11 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 11 health() and doctor · [‹ previous](10-settings.md) · [contents](README.md) · [next ›](12-security.md)

# health() and doctor

Three questions, three tools: *is every part healthy?* (`health()` and the Health page), *is this machine ready?* (`doctor`), and *does the running
installation really work?* (`doctor --acceptance`).

## health() contract per engine, pack, connector and store

Every engine, pack, connector, store and module has one health shape: a state, reasons in words and the time it was checked.

| State | Means |
|---|---|
| `UP` | serving normally |
| `DEGRADED` | serving, but impaired; the reasons say how |
| `DOWN` | not serving |
| `SUSPENDED` | an administrator stopped it on purpose |

Rules for your own `health()`:

- **Cheap.** No file, network or database call, no lock a request holds. Report what you already know: flags, counters, the result of the last
  attempt. The host waits 50 ms; a check that does not answer shows as late, and one that throws shows as `DEGRADED` with its words.
- **Words.** Any state but `UP` carries at least one reason, a sentence a person can act on, never a data value.
- **Roll-up.** A part's state is taken into what depends on it: the module shows the worse state and names the part.

```java
@Override
protected List<String> healthReasons() {
    return lastLoad.failed() ? List.of("supplier: " + lastLoad.words()) : List.of();
}
```

An engine in Python reports health the same way through its worker ([chapter 4](04-python-engines.md)). The engine contract is SPEC section 7.4
of the [engine API specification](https://github.com/drishti-platform/drishti-api/blob/main/spec/1/SPEC.md); how health rolls up is in
[Lifecycle and health](https://github.com/drishti-platform/drishti/blob/main/docs/architecture/LIFECYCLE.md).

## The Health page

| Way | What to do |
|---|---|
| UI | Admin → Health: every connector, pack and store, refreshed every 5 seconds; a connector that is down reconnects by itself. Admin → Modules shows each module and why a refused one is absent; Admin → Engines shows each engine |
| CLI | `python tools/drishti.py server health` (exit 1 unless the status is `UP`), `server packs`, `module status`, `module list --loaded` |
| API | `GET /api/v1/admin/health` (an administrator): the same figures, for external monitoring |

<!-- screenshot: Admin, Health, with a degraded connector and its reason -->

Nothing to declare in YAML: a module's parts are on the page as soon as it is loaded. A module can switch a failing part off on its own with the
[switches](10-settings.md); the module keeps running and its health names the part.

## doctor

`doctor` answers whether this machine can build, run and talk to Drishti: Java, the server jar, Python and its libraries (including each module's
declared `python.host-requires`), folders, ports and, with a server named, the token. It changes and stops nothing. Each line is green, yellow or
red with a fix; any red exits 1.

```bash
python tools/drishti.py doctor
python tools/drishti.py doctor --server http://localhost:18480 --token-file <token file> --json
```

JDK 25 is required to build and run modules, whatever the minimum `doctor` itself accepts. In PyCharm the launcher is **Drishti: check
environment** ([chapter 17](17-ide-setup.md)).

## doctor --acceptance rules (R6)

The acceptance run proves a running installation end to end and is what you run after installing or upgrading a module. It signs in to the console
and then checks, in order:

1. the server and the console answer, the console reaches the server, and the server says it is ready;
2. the administrator signs in (the development administrator only under the demo profile; otherwise set `DRISHTI_SEED_USERNAME` and
   `DRISHTI_SEED_PASSWORD`);
3. every declared check: the release's own and each loaded module's `tests/<id>.acceptance.yaml`;
4. with `DRISHTI_TOKEN_SECRET` set: every pack loaded, every connector of a module's packs running, no critical source-down alert, and the
   [proofs](#acceptance-proofs-per-kind-declared-in-moduleyaml) of each kind;
5. the module doors (below).

A connector that is switched off or not configured is **skipped** and said so, never failed: every module starts with no outside service. A store
is never skipped unless its lake is proven empty. Each kind is asked the way the server holds it, on its latest business day. The full rule list
is [R6](R6-doctor-acceptance-rules.md).

```bash
python tools/drishti.py --profile demo start all --demo
python tools/drishti.py --profile demo doctor --acceptance --wait 300
python tools/drishti.py --profile demo doctor --acceptance --expect "about version=1.2.3"
```

`--wait` gives the stack time to start; `--console` and `--server` name other addresses (under the production profile the server must be named);
`--json` writes the results. In PyCharm: **Drishti: check acceptance**.

A module's own checks:

```yaml
 # tests/<id>.acceptance.yaml
acceptance:
  checks:
    - {name: book_library is loaded, get: /modules/book_library/commands}
    - name: SA-CVA capital of the demo book
      get: /m/sa_cva_py/api/sa-cva-sacva/outputs/sacva-playground?book-from=demo
      expect:
        - {field: tables.0.rows.102.28, label: SA-CVA capital, equals: 59698.15}
```

A check may also name `via: server`, the pages a person opens first (`open:`), a `fix:` command and a `timeout`.

### Module doors

A **door** is any way a person reaches a module: its landing and `MODULE <id>`, its Home and View as entry, its lens, menu entries, cards, the
commands on its pages, its command words and its playgrounds (`PLAY`). The doors check opens every door the running installation offers, as the
administrator, as an ordinary role and as a person with no role (two short-lived accounts it creates and removes). A door must open for a person it
is meant for and say why to anyone else. **Any red fails the run.** A module declares nothing for it.

```bash
python tools/drishti.py doors --console http://127.0.0.1:17480 --server http://127.0.0.1:18480
python tools/drishti.py doors --role market-risk --json doors.json
```

Without `DRISHTI_TOKEN_SECRET` only the administrator's doors are opened, and a skip line says so. A module's Home is offered to everyone
entitled to the module ([chapter 9](09-bi-lenses-homes.md)).

## Acceptance proofs per kind declared in module.yaml

Declare one proof for each kind in `provides.kinds`, so that acceptance asks exactly what proves your data is there:

```yaml
 # module.yaml
acceptance:
  proofs:
    - {kind: loan, query: "search LIBLN"}           # a search of the word answers at least one row
    - {kind: book, data: true}                       # a count of the stored kind on its latest day is at least one
    - {kind: fine, computed: "computed on demand by the module's engine"}
```

<!-- TODO: confirm the manifest reader accepts the `acceptance` key in module.yaml before release; it refuses unknown top-level keys. -->

A module that declares proofs is judged by them alone; one that declares none gets a warning. A proof whose connector is off is skipped with the
reason. The proof results appear as `proof <kind>` lines:

```bash
DRISHTI_TOKEN_SECRET=<the server's> python tools/drishti.py --profile demo doctor --acceptance
```

## Node readiness gate: doctor --wait

A server is **ready** when its startup gates have passed, which includes connectors that are still starting. `doctor --acceptance` asks no data
before then: with `--wait SECONDS` it polls until the server is ready; when the time runs out it fails and says what it is still waiting for.
Admin → Health shows the same, and the API is `GET /api/v1/admin/health` (`ready`, `readyWaitingFor`, `connectorsStarting`) or
`GET /actuator/health/readiness`.

```bash
python tools/drishti.py --profile demo doctor --acceptance --wait 600
```

<!-- screenshot: output of doctor --acceptance, all green -->

---
Guide › 11 health() and doctor · [‹ previous](10-settings.md) · [contents](README.md) · [next ›](12-security.md)
