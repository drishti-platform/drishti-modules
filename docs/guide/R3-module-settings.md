---
title: R3 Module settings
audience: module developers
summary: "Every setting of the module switches and the engines, from the settings reference (generated)"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › R3 Module settings · [‹ previous](R2-folder-standard.md) · [contents](README.md) · [next ›](R4-module-cli-commands.md)

# R3 Module settings

Generated from the settings reference of the server. Module and engine keys only; every other key is in the server's configuration reference.

## Settings

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.dir` | string | `<site>/engines` | `DRISHTI_ENGINES_DIR` | the folder of the engines' files, read and watched, never written (the imports above name the same folder) | restart | admin |
| `drishti.engines.drain` | duration | `30s` |  | an engine turned off live: requests in flight finish within this, then are cancelled | restart | admin |
| `drishti.engines.watch-seconds` | integer | `5` |  | how often the engine files are compared with what was read (an edit by hand takes effect while the switch ledger has no entry for that engine) | restart | admin |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.modules.dir` | string | `<site>/modules` | `DRISHTI_MODULES_DIR` | the folder of the modules' switches (config/modules/&lt;id&gt;.yaml: enabled), written by POST /api/v1/admin/modules; drishti.modules.&lt;id&gt;.enabled (DRISHTI\_MODULES\_&lt;ID&gt;\_ENABLED) wins over a file | restart | admin |
| `drishti.modules.watch-seconds` | integer | `5` |  | how often the module and access files are compared with what was read (lenses and the licence at once; a module is added or removed while the server runs with module add and module remove) | restart | admin |
| `drishti.modules.added` | string | `<data>/modules/added` | `DRISHTI_MODULES_ADDED` | the one modules folder the server may write, read after the list in drishti.modules.home (one folder or a comma-joined list of absolute folders); never carries a first-party list; a module added from a file is copied here, and deleted here when it is removed | restart | admin |
| `drishti.modules.notify-seconds` | integer | `30` | `DRISHTI_MODULES_NOTIFY_SECONDS` | an add or a remove waits at most this long for the readers of the module set to follow the change (packs, settings, registry, engines, live tables); one that is late or failed is named in the answer and in Health and told again before the next change; when a module leaves, nothing is unloaded until every reader has followed (at most this bound per reader), else the remove is taken back | restart | admin |
| `drishti.modules.unload.grace-seconds` | integer | `30` | `DRISHTI_MODULES_UNLOAD_GRACE_SECONDS` | a change that unloads a module (a remove, or the reconcile of a removed row) closes the module's gate and ends its streams with a module removed event, then waits at most this long for the work already inside (requests, async answers, the kernel's calls into it); work still inside refuses the change in words and the module stays | restart | admin |
| `drishti.modules.unload.cancel-seconds` | integer | `60` | `DRISHTI_MODULES_UNLOAD_CANCEL_SECONDS` | once a leaving module has drained, its jobs (the tasks of its executors) are told to stop at once and given at most this long in all, and its Python runs are cancelled with its pool; a task still running at the bound is named in the log, then the module is unloaded | restart | admin |
| `drishti.modules.four-eyes` | string | `auto` | `DRISHTI_MODULES_FOUR_EYES` | module add and remove wait for a second administrator (Approvals, kind module): auto = on under the production profile; on; off | restart | admin |
| `drishti.modules.entitlement.default` | string | empty | `DRISHTI_MODULES_ENTITLEMENT_DEFAULT` | what a module with no role row is for a person who is not an administrator: open (everyone; also when empty) or closed (nobody until a role is granted); any other value is closed, with a warning; read at each change of the module rows (docs/architecture/KERNEL\_AND\_MODULES.md section 19) | restart | admin |
| `drishti.modules.activation.default` | boolean | `on` | `DRISHTI_MODULES_ACTIVATION_DEFAULT` | the activation policy of a module with no setting of its own: on (listed for everyone entitled unless the person turns it off), off (listed only for a person who turns it on; the Shell's default) or always (listed for everyone, nobody can turn it off); activation decides only what is listed, never access (docs/architecture/KERNEL\_AND\_MODULES.md section 19); drishti.modules.&lt;id&gt;.activation sets one module's | restart | admin |
| `drishti.modules.user-activation` | boolean | `true` | `DRISHTI_MODULES_USER_ACTIVATION` | whether people may switch modules in and out of their own Drishti; false makes everything a person is entitled to active and My modules shows no switches | restart | admin |
| `drishti.modules.dev` | boolean | `false` | `DRISHTI_MODULES_DEV` | development mode: the module source folders of the modules folder (drishti.modules.home) load without a .dmod, unverified; refused in a cluster and under the prod or production profile | restart | admin |
| `drishti.modules.guard.faults` | integer | `3` | `DRISHTI_MODULES_GUARD_FAULTS` | this many faults of one surface within the window take that surface out (FAILED) until the cool-down has passed; 1 to 16 | restart | admin |
| `drishti.modules.guard.window` | duration | `60s` | `DRISHTI_MODULES_GUARD_WINDOW` | the window the faults are counted in | restart | admin |
| `drishti.modules.guard.cool-down` | duration | `5m` | `DRISHTI_MODULES_GUARD_COOL_DOWN` | how long a failed surface refuses calls before one call is tried again | restart | admin |
| `drishti.modules.guard.slow-call` | duration | `30s` | `DRISHTI_MODULES_GUARD_SLOW_CALL` | a call into a module longer than this is counted as slow on its card; it is never interrupted | restart | admin |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.memory-lake.enabled` | boolean | `false` | `DRISHTI_MEMORY_LAKE_ENABLED` | run the in-memory lake on this node; off as shipped: turning it on needs a restart (the stores' caps set the direct-memory limit at start) | restart | expert |
| `drishti.engines.memory-lake.tables` | list | `[]` |  | the tables and their replenish jobs: name, store, folder, source { connector, kind, file, url, headers, ids, ids-from }, mode (replace, append, merge), key, sort-by, business-date, columns, every or cron, signal, warm-up, pin, keep-versions (2), codec (zstd), retention { ttl, on, max-rows } (none: rows kept; the compaction drops older rows) | restart | expert |
| `drishti.engines.memory-lake.history-keep` | integer | `50` |  | the runs kept per table for Admin -&gt; Lakes and drishti.py lake memory jobs (in memory) | restart | expert |
| `drishti.engines.memory-lake.job-threads` | integer | `2` |  | replenish jobs that may run at once (one per table at most) | restart | expert |
| `drishti.engines.memory-lake.compaction.enabled` | boolean | `true` |  | rewrite a table when it would save memory: small files merged, replaced rows dropped, appends re-sorted | restart | expert |
| `drishti.engines.memory-lake.compaction.idle-only` | boolean | `false` |  | true: only while no request is being answered | restart | expert |
| `drishti.engines.memory-lake.compaction.idle-seconds` | integer | `30` |  | the quiet that counts as idle | restart | expert |
| `drishti.engines.memory-lake.compaction.headroom-mb` | integer | `512` |  | memory kept free for a rewrite's new files beside the old (at most a quarter of the store): compaction never causes an eviction | restart | expert |
| `drishti.engines.memory-lake.compaction.small-file-mb` | integer | `8` |  | files below this are merged | restart | expert |
| `drishti.engines.memory-lake.compaction.dead-rows` | number | `0.2` |  | a merge-mode table is rewritten when this share of its rows was replaced since its last rewrite | restart | expert |
| `drishti.engines.memory-lake.compaction.resort-after` | integer | `20` |  | appends after which a table is rewritten sorted by its sort-by | restart | expert |
| `drishti.engines.memory-lake.compaction.every-seconds` | integer | `60` |  | how often the compactor looks, besides after every commit | restart | expert |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.dataload.enabled` | boolean | `false` | `DRISHTI_DATALOAD_ENABLED` | run the data inbox on this node: files dropped in &lt;dir&gt;/inbox with a .ready marker are loaded into the lake every interval; off as shipped | restart | admin |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.pivot.enabled` | boolean | `true` | `DRISHTI_PIVOT_ENGINE_ENABLED` | run the pivot engine on this node: /api/v1/pivot, PIVOT, Views -&gt; Pivot, drishti.py pivot (live) | live | admin |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.flight.enabled` | boolean | `false` | `DRISHTI_FLIGHT_ENABLED` | answer Arrow Flight on this node; off as shipped: turning it on needs a restart (the port opens at start) | restart | admin |
| `drishti.engines.flight.bind` | string | `0.0.0.0` | `DRISHTI_FLIGHT_BIND` | the address the port opens on (0.0.0.0: every interface) | restart | admin |
| `drishti.engines.flight.port` | integer | `18815` | `DRISHTI_FLIGHT_PORT` | the Flight port (gRPC over HTTP/2); open it in firewalls, TCP pass-through in load balancers | restart | admin |
| `drishti.engines.flight.advertise` | string | empty | `DRISHTI_FLIGHT_ADVERTISE` | the address clients are given in GetFlightInfo; empty: the node's real address (never localhost or 0.0.0.0) | restart | admin |
| `drishti.engines.flight.tls.certificate` | string | `<config>/tls/server.pem` | `DRISHTI_FLIGHT_TLS_CERT` | the certificate chain the port presents | restart | admin |
| `drishti.engines.flight.tls.private-key` | string | `<config>/tls/server.key` | `DRISHTI_FLIGHT_TLS_KEY` | its private key, PKCS#8 PEM (secret) | restart | admin |
| `drishti.engines.flight.tls.client-ca` | string | empty | `DRISHTI_FLIGHT_TLS_CLIENT_CA` | a CA bundle: set it and every client must present a certificate it signed (mutual TLS) | restart | admin |
| `drishti.engines.flight.memory.total-mb` | integer | `4096` | `DRISHTI_FLIGHT_MEMORY_MB` | every Flight read of this node together; the launchers add it to the direct-memory limit (tools/lake/memory\_caps.py) | restart | expert |
| `drishti.engines.flight.memory.request-mb` | integer | `1024` |  | one read at most (a role's limit may be lower) | restart | expert |
| `drishti.engines.flight.batch-rows` | integer | `65536` |  | rows in one record batch sent | restart | expert |
| `drishti.engines.flight.session-minutes` | integer | `60` |  | how long the session given at the handshake lasts before the token is checked again | restart | admin |
| `drishti.engines.flight.readers-hours` | integer | `24` |  | how long finished reads are listed on Admin -&gt; Data out (the audit keeps them for good) | restart | admin |
| `drishti.engines.flight.limits.default` | map | `{ rows: 50000000, gb: 8, minutes: 10, memory-mb: 512 }` |  | a person whose roles name no limits: 50 million rows, 8 GB, 10 minutes, 512 MB of Arrow memory per read | restart | admin |
| `drishti.engines.flight.limits.roles` | map | `{}` |  | e.g. risk-manager: { rows: 200000000, gb: 32, minutes: 30, memory-mb: 1024 } | restart | admin |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.openblas.enabled` | boolean | `false` | `DRISHTI_OPENBLAS_ENABLED` | off as shipped (the Java kernels, the same figures); on: linear algebra on the bundled OpenBLAS on this node (live, no restart) for faster many-scope sums | live | expert |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.capacity.enabled` | boolean | `true` |  | run the capacity engine on this node (Admin -&gt; Engines); false: gone everywhere | restart | admin |
| `drishti.engines.capacity.triggers` | list | empty |  | what makes the engine run: an ask (request) only; no work at start (the engine loads no data) | restart | admin |
| `drishti.engines.capacity.limits.memory-share` | number | `0.002` |  | its floor: 0.2% of the heap (3 MB at 1536m), always its own | restart | expert |
| `drishti.engines.capacity.limits.memory-mb` | integer | `16` |  | the ceiling with the loan from the engines pool | restart | expert |
| `drishti.engines.capacity.access.visibility` | string | `row-rules` |  | who sees which rows: row-rules (it holds no rows) | restart | admin |
| `drishti.engines.capacity.access.direct` | string | `all` |  | who may ask its routes directly: all (who may open it) or admin (administrators only) | restart | admin |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.indicators.enabled` | boolean | `true` |  | run the indicators engine on this node (Admin -&gt; Engines); false: gone everywhere | restart | admin |
| `drishti.engines.indicators.inputs.observation` | map | `{ kinds: [ macro-indicator ], field: HISTORY }` |  | the observations: the items of each indicator's yearly HISTORY | restart | admin |
| `drishti.engines.indicators.triggers` | list | empty |  | what makes the engine run: an ask (request) only; no work at start (the engine loads no data) | restart | admin |
| `drishti.engines.indicators.limits.memory-share` | number | `0.004` |  | its floor: 0.4% of the heap, always its own | restart | expert |
| `drishti.engines.indicators.limits.memory-mb` | integer | `32` |  | the ceiling with the loan from the engines pool | restart | expert |
| `drishti.engines.indicators.access.visibility` | string | `row-rules` |  | who sees which rows: row-rules (the row rules of the person, by ECONOMY) | restart | admin |
| `drishti.engines.indicators.access.direct` | string | `all` |  | who may ask its routes directly: all (who may open it) or admin (administrators only) | restart | admin |

| Key | Type | Default | Env var | Meaning | Restart or live | Tier |
| --- | --- | --- | --- | --- | --- | --- |
| `drishti.engines.python.enabled` | boolean | `false` | `DRISHTI_COMPUTE_ENABLED` | follows compute.enabled (config/compute/compute.yaml, off as shipped); Admin -&gt; Engines switches it on this node; false: gone everywhere | restart | admin |
| `drishti.engines.python.inputs.code` | map | `{ kinds: [ code-item ] }` |  | the approved code items (platform/code-item@1) arrive with the first caller lane (W3) | restart | admin |
| `drishti.engines.python.options.workers-min` | integer | `0` |  | no worker is kept warm at rest | restart | expert |
| `drishti.engines.python.options.workers-max` | integer | `4` |  | as many as this node should run | restart | expert |
| `drishti.engines.python.triggers` | list | empty |  | what makes the engine run: an ask (request) only; no work at start (the engine loads no data) | restart | admin |
| `drishti.engines.python.limits.memory-share` | number | `0.002` |  | its floor: 0.2% of the heap, always its own (the workers are RAM outside the heap) | restart | expert |
| `drishti.engines.python.limits.memory-mb` | integer | `16` |  | the ceiling with the loan from the engines pool | restart | expert |
| `drishti.engines.python.access.visibility` | string | `row-rules` |  | who sees which rows: row-rules (frames are read as the person who asks) | restart | admin |
| `drishti.engines.python.access.direct` | string | `all` |  | who may ask its routes directly: all (who may open it) or admin (administrators only) | restart | admin |


---

Guide › R3 Module settings · [‹ previous](R2-folder-standard.md) · [contents](README.md) · [next ›](R4-module-cli-commands.md)
