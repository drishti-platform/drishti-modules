---
title: Settings
audience: module developers
summary: "Settings: chapter 10 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 10 Settings · [‹ previous](09-bi-lenses-homes.md) · [contents](README.md) · [next ›](11-health-and-doctor.md)

# Settings

## Where settings live: layered ini, site files, engine files

Settings come from layers, and a later layer wins. The whole list, with each key's default, is the server's
[configuration reference](https://github.com/drishti-platform/drishti/blob/main/docs/admin/CONFIGURATION.md); the settings of modules are in
[R3](R3-module-settings.md). The layers that matter to a module:

```
pack.yaml  <  application.yaml  <  application.local.yaml  <  Admin override rows  <  environment  <  --arguments
```

A **settings file** (`.ini`) is `key=value` lines named by full path. Several are separated by commas and a later one beats an earlier one, so keep
passwords in a last `secrets.ini`.

```ini
## acme.ini
[roots]
drishti.modules.home=/path/to/drishti/modules,/path/to/acme/modules

[lake.library]
root=/path/to/lakes/library

[modules]
drishti.module.book_library.loan-days=21
```

```bash
python tools/drishti.py --settings /path/to/base.ini --settings /path/to/acme.ini start server
python tools/drishti.py --app acme start server        # base.ini, acme.ini, secrets.ini from the folder DRISHTI_ENVS
```

Three more places:

- **Site folder** (`drishti.site.dir`): the site's connectors, lakes, module switches, engine settings and overrides. The release folder is never
  written.
- **Engine files**: a module's `engines/<id>.yaml` holds the host settings of an engine; a site's `config/engines/<id>.yaml` sits above it
  ([04](04-python-engines.md), [07](07-java-modules.md)).
- **Module file overrides** (`drishti.overrides.dir`): a file at `<module>/<path>` in this folder replaces the module's file at start (a Sutra, a
  pack's YAML, `console/plugin.yaml`; never `module.yaml`, `java/` or connector templates). **Admin → Health** lists every overridden file.

Never put a credential in a module. A module names placeholders such as `${DRISHTI_LAKE_ENABLED:true}`; the site supplies the values.

## Module switches

| What | How |
|---|---|
| Switch a module on or off for everyone | **UI**: Admin → Modules (a reason is required). The switch is kept in the database, no file is written |
| Switch it off for one run | `drishti.modules.<id>.enabled=false` (or `DRISHTI_MODULES_<ID>_ENABLED`) at launch; it beats the Admin switch |
| Change the site default | `config/modules/<id>.yaml`: `enabled: false` |
| Keep it out of your own menus | **UI**: **My modules** (`MODULE <GO>`), or `MODULE <id> OFF <GO>`. It changes only what is listed |
| Decide who may use it | **UI**: Admin → Roles; `drishti.modules.entitlement.default=closed` gives a module to nobody until a role is granted |
| Decide whether it starts active | `drishti.modules.<id>.activation` = `always`, `on` or `off` |

```bash
python tools/drishti.py module list --loaded           # what the server booted
python tools/drishti.py module status greet_py         # its state on every node and what is waiting
```

A module is on when its package is in a modules folder, the licence allows it, it is enabled and every module it requires is on. Removing a package
removes it from the install; switching it off keeps it installed. Which layer decided a switch is shown in Admin. The details are in the server's
[switches document](https://github.com/drishti-platform/drishti/blob/main/docs/architecture/SWITCHES.md).

<!-- screenshot: Admin → Modules with a module's switch and the layer that decided it -->

## Reading settings in Python and Java

A module declares the settings it accepts, so that Admin can show them and the server can refuse a retired name:

```yaml
## module.yaml
settings:
  items:
    - {key: loan-days, type: int, group: Lending, meaning: "Days a loan runs before it is late"}
```

The full key is `drishti.module.<id>.<key>` (here `drishti.module.book_library.loan-days`); the environment form is
`DRISHTI_MODULE_BOOK_LIBRARY_LOAN_DAYS`. `type` is `string`, `int`, `number`, `boolean` or `list`. A setting that was once a server key names the old
key in `retired:`, and a site that still sets the old one stops at start with the new name. A setting that no longer exists goes under
`settings.gone`.

**UI**: Admin → Modules, the module's settings. **CLI**: there is no `drishti.py` command for them; an administrator can read them with the server's
API, `GET /api/v1/admin/modules/<id>/settings`.

**Java** reads them from the module's context:

```java
public void start(ModuleContext context) {
    int days = context.settings().get("loan-days").map(Integer::parseInt).orElse(21);
}
```

`ModuleSettings` also offers `all()` and `bind(Record.class)`, which binds them to a record. A module gets no secrets: connector credentials stay
with the kernel.

**Python** engines receive their inputs, parameters and options from the host, not from the environment: declare them in the engine's descriptor and
settings ([04](04-python-engines.md#descriptor-settings-and-digest)). A site changes them in `config/engines/<id>.yaml`. A module's command-line
group runs with the settings of `--settings`.

## How the settings reference is generated (R3)

[R3 Module settings](R3-module-settings.md) is generated from the server's configuration catalogue, filtered to module and engine keys. Do not edit
it by hand. When a key is missing or wrong there, correct it where it is declared and generate the page again.

---
Guide › 10 Settings · [‹ previous](09-bi-lenses-homes.md) · [contents](README.md) · [next ›](11-health-and-doctor.md)
