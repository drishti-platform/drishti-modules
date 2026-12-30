---
title: Security
audience: module developers and administrators
summary: "Security: chapter 12 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 12 Security · [‹ previous](11-health-and-doctor.md) · [contents](README.md) · [next ›](13-testing.md)

# Security

A module adds to the platform's security and never replaces it: the server decides who may sign in, which modules they are entitled to, which words
they may run and which rows they see. A module declares; the server enforces.

## Roles and entitlement of commands

Four layers, each narrowing the one before:

| Layer | Question | Decided by |
|---|---|---|
| Licence | which modules may this customer run? | the licence |
| Module | does the capability exist here? | installed, licensed and switched on |
| Entitlement | who may use the module, and which words? | roles: lenses and single functions granted or denied |
| Rows | which data do they see? | row rules, masks and node grants |

A person who is not entitled gets a refusal in words, not an empty page, and the module's words, menus, Help and API answer them as absent or
forbidden. Your module takes no decision of its own: reach data only through the platform's reads (`Kinds` rows are always read **as the person**),
and put nothing sensitive in a page that the server did not give the person.

| Way | What to do |
|---|---|
| UI | Admin → Modules → **Access** tab: modules by roles (granted, denied, Everyone) and each module's activation policy |
| CLI | grant at installation with `--entitle` (below); check the result with `python tools/drishti.py doors --role <role>` ([chapter 11](11-health-and-doctor.md)) |
| YAML | a distribution file lists the modules offered: `- {id: book_library, required: false}`; it cannot widen the licence |

<!-- screenshot: Admin, Modules, Access tab -->

The model is described in full in chapter 19 of
[Kernel and modules](https://github.com/drishti-platform/drishti/blob/main/docs/architecture/KERNEL_AND_MODULES.md).

## module add and remove with --entitle

Adding a module to a running single server, or removing one, needs an administrator holding `modules:install` (a personal API token never has it)
and a reason that is kept in the audit log. A new module is entitled to **administrators only** until roles are granted; `--entitle` grants them
at once.

| Way | What to do |
|---|---|
| UI | Admin → Modules → **Available** → Add; **Installed** → Remove from the set |
| CLI | `python tools/drishti.py module list --available`, then `module add <id> --reason "..." --entitle admins\|everyone\|role,role`, `module remove <id> --reason "..."`, `module status <id>` |
| YAML | the `.dmod` in the folder named by `drishti.modules.home` (or a `modules:` entry of the distribution) is what a restart loads |

```bash
python tools/drishti.py module add acme --reason "the desk opens in March" --entitle risk,ops
python tools/drishti.py module status acme
```

A cluster changes its module set by putting the same file on every node and restarting one node at a time. Removing a module removes its words,
pages and Help; its data stays in the lake. Deployment steps are in [chapter 14](14-packaging-release.md).

## Four eyes in production

On a production installation (`drishti.profile: production`, or `drishti.modules.four-eyes: on`) adding or removing a module is a **proposal**: it
runs only when a second administrator approves it. The proposer can withdraw it, never approve it. Data bindings and settings changes use the same
inbox.

| Way | What to do |
|---|---|
| UI | the Approvals inbox, kind `module` |
| CLI | `python tools/drishti.py approvals list`, `approvals approve module <id> --comment "..."`, `approvals reject module <id> --comment "..."`, `approvals withdraw module <id>` |
| YAML | `drishti.modules.four-eyes: auto` (follows the profile), `on` or `off` |

<!-- screenshot: Approvals inbox with a proposed module add -->

Server computations your module adds that need a second pair of eyes (a proposed change, a sign-off) go to the same queue, never to a screen of
your own.

## Node limits

Some modules limit which **nodes of a hierarchy** a role may see (for example `drishti.var.access.<role>[<node>]: aggregate|positions` for VaR).
The host builds the grants from the caller's own roles and gives them to the engine; an engine obeys them as described in
[chapter 7](07-java-modules.md#node-limits-an-engine-must-obey).

```ini
 # settings file: a role with no entry sees no node
drishti.var.access.market-risk[MGMT~BANK]=positions
```

- **With security switched off there are no roles, so everyone sees every node**, whatever the entries say. The server logs a warning at start and
  Admin → Health shows it. Keep security on wherever node limits must apply.
- With security on and no entry for a role, the role sees what the engine file's `unlisted:` says: `none` unless changed.
- Admin → Health names the roles that open the module but have no entry.

## Secrets as placeholders only

A module never contains a password, key, token, host or data-source URL. A connector template in a pack names the plugin and the kinds, and every
host, user and secret in it is a placeholder the site fills:

```yaml
 # pack.yaml
connectors:
  acme-db:
    plugin: jdbc
    kinds: [ position ]
    settings:
      url: ${ACME_DB_URL}
      user: ${ACME_DB_USER}
      password: ${ACME_DB_PASSWORD}
```

The site's override lives in `config/connectors/<name>.yaml` or Admin → Connectors (CLI: `python tools/drishti.py connector apply`). A credential
setting there may only be an environment variable or a `file:/path` reference. A module has no API to read settings or secrets; it receives rows.
Passwords are never printed by any command.

## C9

Conformance check C9 refuses a package that holds a private key or access key, a `jdbc:` URL, or a `plugin`, `connector`, `password`, `secret`,
`token` or `api-key` key anywhere outside a pack's `connectors:` templates, and native files in the module's Python. Fix it by naming a kind
(`from: {kind: ...}`) instead of a connector. All checks are listed in [R7](R7-conformance-checks.md); run them with
[chapter 13](13-testing.md).

```bash
python tools/drishti.py module check dist/<id>-<version>.dmod
```

## Session isolation

The server serves many people at once. Nothing of one person may reach another:

- no per-person state in a static field, a singleton or a shared cache unless the key holds the person or their visibility signature;
- one row rule, one answer: every read applies the person's rules, in Java, Python and pages alike;
- a module's console templates and pages are given only what the person may see.

Conformance check C12 runs two people with different row rules at once and fails on any crossed data. Test the same in your own tests
([chapter 13](13-testing.md)). The other protections come from the platform: modules load in their own class loader, Python runs in a sandbox with
no network, pages obey a content security policy that forbids inline script, and every install, switch and run is audited with the module's id and
version. Module files are verified against their hash list at start; who may put a file in the modules folder is decided by the operating system's
permissions.

---
Guide › 12 Security · [‹ previous](11-health-and-doctor.md) · [contents](README.md) · [next ›](13-testing.md)
