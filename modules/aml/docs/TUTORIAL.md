<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# aml: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow an alert to its case, its two-person decision and its report. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here. Commands run from a Drishti install; the module's own folder holds the YAML shown.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `aml`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add aml-0.1.0.dmod --reason "add aml"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: aml
landing: "home:aml"
requires:
  optional:
    reference_data: ">=1.0 <2"
    watchlists: ">=0.1 <1"
    geography: ">=0.1 <1"
provides:
  kinds:
    aml: [aml-customer, aml-account, aml-transaction, aml-alert, aml-case, aml-case-decision, aml-report]
```

## Step 2. Check and load the sample

**In the UI:** switch to the Drishti AML lens or type `module aml`: the Home shows the freshness of each table and the loads once the data is in.

**From the command line:**

```
python tools/drishti.py aml verify
python tools/drishti.py aml build --lake <lake folder>
```

`verify` checks keys, `business_date`, `source` and the module's rules, and prints the rows per kind:

```
aml-customer: 120 rows checked
aml-account: 236 rows checked
aml-transaction: 1062 rows checked
aml-alert: 132 rows checked
aml-case: 24 rows checked
aml-case-decision: 52 rows checked
aml-report: 1 rows checked
```

`build` writes Delta tables `aml.<kind>` partitioned by `business_date`.

**YAML:** bind the lake in your `.ini`:

```ini
[lake.aml]
root = <lake folder>
```

## Step 3. Open an alert

**In the UI:** type `AMLAL <alert id>` (an id from `AMLSCN`, for example `AAL-000004`). The alert shows its scenario, the score as supplied, the severity, the amount, the engine, the linked case and the matched list entry. The customer's name is `•••` until your role has `raw`.

**From the command line:**

```
python tools/drishti.py aml tally aml-alert --by SCENARIO
```

```
ROUND_AMOUNTS                     23
WATCHLIST_NAME_HIT                23
STRUCTURING                       19
DORMANT_REACTIVATION              19
HIGH_RISK_JURISDICTION            17
RAPID_MOVEMENT                    17
CASH_INTENSIVE                    14
```

```
python tools/drishti.py aml tally aml-alert --by STATUS --sum TOTAL_AMOUNT_USD
```

```
LINKED_TO_CASE                    62       4,524,536.59
CLOSED_NO_ACTION                  29         385,457.36
OPEN                              25         406,346.80
IN_REVIEW                         16         139,042.14
```

**YAML:** the contract `packs/aml/contracts/aml-alert.contract.yaml` names the command word, the key and the audit; the score is declared as supplied:

```yaml
kind: aml-alert
mnemonic: AMLAL
key: [ALERT_ID]
audit: every-view
fields:
  - {name: SCORE, type: amount, presence: required, description: Score as supplied by the monitoring engine; never computed or adjusted here}
```

## Step 4. From the alert to the case

**In the UI:** from an alert with a `CASE_ID`, open the case with `AMLCS <case id>`: the owner, priority, due date, number of alerts and total amount. Cases follow your region row rule.

**From the command line:**

```
python tools/drishti.py aml tally aml-case --by STATUS
```

```
CLOSED                             9
UNDER_REVIEW                       9
OPEN                               2
PENDING_REPORT                     2
ESCALATED                          2
```

`python tools/drishti.py aml lookup aml-case <case id> --json` prints one case from a running server, as you.

**YAML:** the row rule that limits you to your region is a site setting (`config/application.yaml`):

```yaml
drishti:
  security:
    roles:
      aml-investigator:
        rows:
          aml-case: "REGION in $user.regions"
```

## Step 5. The four-eyes decision

**In the UI:** open a decision with `AMLDC <decision id>`: the maker, the checker and when each acted. A decision still `PENDING_CHECK` has no checker yet. The checker is never the maker.

**From the command line:**

```
python tools/drishti.py aml verify --only aml-case-decision
```

```
aml-case-decision: 52 rows checked
```

`verify` fails the data when a checker equals the maker. Routing the decision through the Approvals queue is **planned**; today the module records and checks both people.

**YAML:** the contract marks the rationale as personal and every view as audited (`aml-case-decision.contract.yaml`):

```yaml
kind: aml-case-decision
mnemonic: AMLDC
key: [DECISION_ID]
audit: every-view
fields:
  - name: RATIONALE
    mask: redact
    sensitivity: personal
```

## Step 6. Reports

**In the UI:** `AMLRP <report id>` shows a SAR or STR with its jurisdiction, regulator, filing state and the regulator's reference. A report's approver differs from its preparer.

**From the command line:**

```
python tools/drishti.py aml tally aml-report --by STATUS
```

```
FILED                              1
```

**YAML:** the filing state is a closed list in the contract (`aml-report.contract.yaml`): `DRAFT`, `PENDING_APPROVAL`, `FILED`, `ACKNOWLEDGED`.

## Step 7. Pivot and BI

**In the UI:** open a pivot preset: `AMLSCN` (alerts by scenario and severity), `AMLBRD` (cases by status and region), `AMLFLW` (transaction value by type and channel). The BI models are "Alert review", "Case board", "Transaction mix" and "Decision and report flow" (`tables/aml/`).

**From the command line:** the presets are opened from the command box (`AMLSCN BY SCENARIO`); the same counts come from `aml tally` as in steps 3 and 4.

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  cases-by-status:
    title: Cases by status and region
    word: AMLBRD
    source: bi.aml_aml_case
    views:
      - id: cases-by-status-default
        rows: [STATUS]
        columns: [REGION]
        values:
          - {measure: Cases, as: Cases}
```

## Step 8. Regenerate the sample (build-time)

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/aml/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/aml/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Install `watchlists` and `reference_data` and join an alert's `LIST_ENTRY_REF` to its watch-list entry and a customer to its party. Bind your monitoring engine's output to `aml-alert`.
