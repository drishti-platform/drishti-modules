# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The payments module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/payments/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

RAILS = ["WIRE", "ACH", "SEPA", "CHEQUE", "INSTANT", "CARD"]
K_ = {
    "payment-cutoff": K("PAYCT", "Payment cut-off", "The daily cut-off time of a rail and currency at its settlement system.", "CUTOFF_ID", "PCT", """
CUTOFF_ID id R Cut-off id: PCT-, the rail and the currency
RAIL code R WIRE, ACH, SEPA, CHEQUE, INSTANT or CARD
CURRENCY code R ISO 4217 currency
CUTOFF_TIME text R Local time HH:MM after which a payment misses the day
TIME_ZONE text R IANA time zone of the cut-off
SETTLEMENT_SYSTEM text R The settlement system or scheme (invented in the sample)
BUSINESS_DAYS_ONLY flag R Whether the rail runs only on business days
""", dated="dated snapshot", enums={"RAIL": RAILS}, name="SETTLEMENT_SYSTEM", see=["payment", "payment-settlement"], bi=["RAIL", "CURRENCY", "CUTOFF_TIME"], retention=40, rows_open=True),
    "payment": K("PAYPM", "Payment", "One payment with its rail, direction, amount, parties, status and cut-off; the fraud score is as the fraud engine supplied it.", "PAYMENT_ID", "PMT", """
PAYMENT_ID id R Payment id: PMT-, the date and a number
RAIL code R WIRE, ACH, SEPA, CHEQUE, INSTANT or CARD
DIRECTION code R IN or OUT
STATUS code R INITIATED, VALIDATED, SENT, SETTLED, REJECTED or RETURNED
AMOUNT amount R Amount in the payment currency
CURRENCY code R ISO 4217 currency
AMOUNT_USD amount(USD) R Amount in US dollars at the supplied rate
ORIGINATOR_NAME text R:redact Name of the originator (invented in the sample)
BENEFICIARY_NAME text R:redact Name of the beneficiary (invented in the sample)
ORIGIN_COUNTRY code R Country of the originator
DEST_COUNTRY code R Country of the beneficiary
CHANNEL code R ONLINE, BRANCH, HOST_TO_HOST or API
INITIATED_AT timestamp R When it was initiated (UTC)
SETTLED_AT timestamp O When it settled (UTC)
CUTOFF_ID id R The cut-off that applies to it
FRAUD_SCORE amount O Fraud score as supplied by the fraud engine; never computed here
FRAUD_FLAG flag R Whether the fraud engine flagged it
""", audit=True, links={"CUTOFF_ID": "payment-cutoff"}, enums={"RAIL": RAILS, "DIRECTION": ["IN", "OUT"], "STATUS": ["INITIATED", "VALIDATED", "SENT", "SETTLED", "REJECTED", "RETURNED"], "CHANNEL": ["ONLINE", "BRANCH", "HOST_TO_HOST", "API"]},
                ranges={"AMOUNT": (0, None), "FRAUD_SCORE": (0, 100)}, name="RAIL", rules=[{"type": "order", "a": "INITIATED_AT", "b": "SETTLED_AT", "text": "a payment settles after it is initiated"}],
                see=["payment-exception", "payment-fraud-flag", "payment-cutoff"], bi=["RAIL", "DIRECTION", "STATUS", "CHANNEL", "ORIGIN_COUNTRY", "DEST_COUNTRY", "AMOUNT_USD", "FRAUD_SCORE"]),
    "payment-exception": K("PAYEX", "Payment exception", "A payment that needs attention: missed cut-off, repair, hold, funds, duplicate or format error, with its owner and age.", "EXCEPTION_ID", "PEX", """
EXCEPTION_ID id R Exception id: PEX- and a number
PAYMENT_ID id R The payment
EXCEPTION_TYPE code R MISSED_CUTOFF, REPAIR_NEEDED, SANCTIONS_HOLD, INSUFFICIENT_FUNDS, DUPLICATE or FORMAT_ERROR
RAISED_AT timestamp R When it was raised (UTC)
STATUS code R OPEN, IN_REPAIR, RESOLVED or WRITTEN_OFF
OWNER_ID text R Who works it
AGE_HOURS integer R Hours since it was raised, as the operations system supplied it
RESOLUTION text O How it was resolved
""", audit=True, links={"PAYMENT_ID": "payment"}, enums={"EXCEPTION_TYPE": gen.EXC, "STATUS": ["OPEN", "IN_REPAIR", "RESOLVED", "WRITTEN_OFF"]}, ranges={"AGE_HOURS": (0, None)}, name="EXCEPTION_TYPE",
                         see=["payment"], bi=["EXCEPTION_TYPE", "STATUS", "OWNER_ID", "AGE_HOURS"]),
    "payment-fraud-flag": K("PAYFR", "Payment fraud flag", "A flag the fraud engine put on a payment with its score, reason and disposition, all as supplied.", "FLAG_ID", "PFF", """
FLAG_ID id R Flag id: PFF- and a number
PAYMENT_ID id R The payment
FLAG_SOURCE text R The fraud engine that flagged it
SCORE amount R Score as supplied; never computed here
REASON code R NEW_BENEFICIARY, UNUSUAL_AMOUNT, UNUSUAL_COUNTRY or VELOCITY
DISPOSITION code R RELEASED, HELD, REJECTED or UNDER_REVIEW
FRAUD_ALERT_REF id O The alert in the `fraud` module (a supplied key)
""", audit=True, links={"PAYMENT_ID": "payment"}, enums={"REASON": ["NEW_BENEFICIARY", "UNUSUAL_AMOUNT", "UNUSUAL_COUNTRY", "VELOCITY"], "DISPOSITION": ["RELEASED", "HELD", "REJECTED", "UNDER_REVIEW"]},
                             ranges={"SCORE": (0, 100)}, name="REASON", see=["payment"], bi=["REASON", "DISPOSITION", "SCORE"]),
    "payment-flow": K("PAYFL", "Payment flow", "A day's payments of a rail and currency: count, value, rejects, returns and the straight-through rate as supplied.", "FLOW_ID", "PFL", """
FLOW_ID id R Flow id: PFL-, the rail, the currency and the date
FLOW_DATE date R The business date
RAIL code R The rail
CURRENCY code R ISO 4217 currency
PAYMENT_COUNT integer R Payments of the day
VALUE_USD amount(USD) R Value in US dollars as supplied
REJECT_COUNT integer R Rejected payments
RETURN_COUNT integer R Returned payments
STP_RATE_PCT amount R Straight-through processing rate in percent as the operations system supplied it
""", enums={"RAIL": RAILS}, ranges={"STP_RATE_PCT": (0, 100)}, name="RAIL", see=["payment"], bi=["RAIL", "CURRENCY", "FLOW_DATE", "PAYMENT_COUNT", "VALUE_USD", "REJECT_COUNT", "RETURN_COUNT"]),
    "payment-settlement": K("PAYST", "Payment settlement", "A settlement system's gross and net position for a day, in US dollars as supplied.", "SETTLEMENT_ID", "PST", """
SETTLEMENT_ID id R Settlement id: PST-, the cut-off and the date
SETTLEMENT_DATE date R The business date
CUTOFF_ID id R The rail and currency
SYSTEM text R The settlement system
CURRENCY code R ISO 4217 currency
GROSS_IN_USD amount(USD) R Gross inflows as supplied
GROSS_OUT_USD amount(USD) R Gross outflows as supplied
NET_USD amount(USD) R Net position as supplied (negative when the bank pays)
STATUS code R PENDING or SETTLED
""", links={"CUTOFF_ID": "payment-cutoff"}, enums={"STATUS": ["PENDING", "SETTLED"]}, name="SYSTEM", see=["payment-cutoff", "payment-flow"], bi=["SYSTEM", "CURRENCY", "STATUS", "GROSS_IN_USD", "GROSS_OUT_USD", "NET_USD"]),
}

S = {
    "version": "0.1.3", "changes": [("0.1.3", 'The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them.'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "payments", "domain": "payments", "code": "PAY", "title": "Payments", "menu": "payments", "icon": "arrow-left-right", "personal": True,
    "about": "Payment flows, cut-offs, exceptions, settlement positions and fraud flags as supplied",
    "intro": "Payments as the operations systems supply them: individual payments with their status and cut-off, the exceptions that need repair, the fraud flags with their scores, daily flows by rail and currency, and the settlement positions. "
             "**The module does not score, route or repair.** Fraud scores and dispositions are the fraud engine's; the module shows, explains and routes.",
    "what": "A set of six kinds with a lens, a Home and BI models. A payment is the centre: its cut-off says whether it was late, its exceptions and fraud flags point back to it, the flows aggregate by rail and currency "
            "and the settlement positions show what is due. A fraud flag can carry a key into the `fraud` module (optional). Originator and beneficiary names are masked for readers without the `raw` permission.",
    "lens_title": "Drishti Payments", "lens_about": "Payments, cut-offs, exceptions, flows and settlement as the operations systems supply them. Nothing is scored or repaired here",
    "home_about": "Exceptions by age and owner, flows against the cut-off, rejects and returns, settlement positions: freshness by table and what needs you",
    "placeholder": "PAYPM <payment id>, PAYEX <exception id>, PAYCT <cut-off id>  then <GO>",
    "optional": {"fraud": ">=0.1 <1", "geography": ">=0.1 <1", "reference_data": ">=1.0 <2"}, "optional_kinds": {"fraud": ["fraud-alert"], "geography": ["country"], "reference_data": ["party"]},
    "dep_optional": "`fraud` (the alert behind a flag), `geography` (country joins), `reference_data` (parties); without them those joins are off and say which data was not found.",
    "customer_source": "The payment hub, the rails' gateways, the operations repair queue and the fraud engine (exports as JSONL)",
    "sources_text": "No public source. A site loads the payment hub's payments, its cut-off table, the repair queue's exceptions, the fraud engine's flags and the settlement systems' positions, one JSONL file per table and business date.",
    "joins": "- `payment-fraud-flag.FRAUD_ALERT_REF` holds the id of a `fraud-alert` (supplied; the join works when `fraud` is installed).\n- `ORIGIN_COUNTRY` and `DEST_COUNTRY` join to `geography.country`.",
    "as_supplied": "FRAUD_SCORE, SCORE, DISPOSITION, STP_RATE_PCT and the settlement positions are the supplying systems' own; the module never scores, re-routes or re-computes them.",
    "safety": ["**Fraud scores and dispositions are as supplied.** The module shows, explains and routes; it does not score or decide.", "**Names are masked by default** and **every view of a payment, exception and flag is audited** (`audit: every-view`).", "**Synthetic data only** is committed."],
    "roles": [("payments-operator", list(K_), {}), ("payments-viewer", list(K_), {"payment": "AMOUNT_USD < 1000000"})],
    "use_text": "**Following a payment.** `PAYPM <id>` shows a payment with status, rail, amounts, cut-off and the fraud score as supplied; `PAYEX <id>` its exception with owner and age; `PAYFR <id>` its fraud flag; `PAYCT <id>` the cut-off that applies. "
                "`PAYFL <id>` is a day's flow of a rail and currency; `PAYST <id>` a settlement position. The Home counts open exceptions by age.",
    "tutorial_goal": "follow a payment to its cut-off, its exception and its fraud flag.",
    "scenarios": [
        ("Cut-offs", "`PAYCT PCT-WIRE-USD` shows the cut-off time, time zone and settlement system of USD wires.", "python tools/drishti.py payments tally payment-cutoff --by RAIL"),
        ("A payment and its status", "`PAYPM <id>` shows the payment; the names are `•••` without `raw`. The status moves from INITIATED to SETTLED, REJECTED or RETURNED.", "python tools/drishti.py payments tally payment --by STATUS --sum AMOUNT_USD"),
        ("Exceptions", "`PAYEX <id>` shows why a payment needs attention and who owns it. A MISSED_CUTOFF exception is raised for a payment initiated after its cut-off.", "python tools/drishti.py payments tally payment-exception --by EXCEPTION_TYPE"),
        ("Fraud flags, flows and settlement", "`PAYFR <id>` shows the score and disposition as the fraud engine supplied them; `PAYFL` the day's STP rate; `PAYST` the net settlement position.", "python tools/drishti.py payments tally payment-fraud-flag --by DISPOSITION\npython tools/drishti.py payments tally payment-settlement --by SYSTEM --sum NET_USD"),
    ],
    "next_text": "Bind your payment hub's feed to `payment`; install `fraud` and open the alert behind a flag from its `FRAUD_ALERT_REF`.",
    "tally": ("payment", "STATUS", "AMOUNT_USD"),
    "rachana_text": "its functions are the calc functions above; exceptions join to payments: `join payment-exception to payment on PAYMENT_ID`.",
    "genui": [("payment_status", "a payment with its cut-off and exceptions (masked)", ["payment", "payment-cutoff", "payment-exception"]), ("payment_flows", "daily flows and STP rates by rail", ["payment-flow"]),
              ("payment_fraud_flags", "fraud flags with their supplied scores", ["payment-fraud-flag"])],
    "presets": [{"id": "payments-by-rail", "title": "Payments by rail and status", "word": "PAYPMP", "source": "bi.payments_payment", "detail": "Payment value by rail and status", "rows": ["RAIL"], "columns": ["STATUS"], "values": ["Payment value (USD)"]},
                {"id": "exceptions-by-type", "title": "Exceptions by type and status", "word": "PAYEXP", "source": "bi.payments_payment_exception", "detail": "Exceptions by type and status", "rows": ["EXCEPTION_TYPE"], "columns": ["STATUS"], "values": ["Exceptions"]},
                {"id": "settlement-by-system", "title": "Settlement by system", "word": "PAYSTP", "source": "bi.payments_payment_settlement", "detail": "Net position by settlement system", "rows": ["SYSTEM"], "columns": ["CURRENCY"], "values": ["Net position (USD)"]}],
    "models": [
        {"name": "payment-activity", "title": "Payment activity", "description": "Payments by rail, direction, status, channel and country.", "tables": [("pay", "payments_payment", "fact")],
         "measures": [("Payments", "count(pay)", None, "How many payments."), ("Payment value (USD)", "sum(pay.AMOUNT_USD)", "amount0", "Sum in US dollars at the supplied rate."), ("Average fraud score", "avg(pay.FRAUD_SCORE)", None, "Simple average of the supplied scores; not a new score.")]},
        {"name": "exception-queue", "title": "Exception queue", "description": "Exceptions by type, status, owner and age; fraud flags by disposition.", "tables": [("exc", "payments_payment_exception", "fact"), ("flags", "payments_payment_fraud_flag", "fact")],
         "measures": [("Exceptions", "count(exc)", None, "How many exceptions."), ("Average age (hours)", "avg(exc.AGE_HOURS)", None, "Simple average age as supplied."), ("Fraud flags", "count(flags)", None, "How many flags.")]},
        {"name": "flow-and-settlement", "title": "Flow and settlement", "description": "Daily flows by rail and the settlement positions.", "tables": [("flow", "payments_payment_flow", "fact"), ("sett", "payments_payment_settlement", "fact")],
         "measures": [("Flow count", "sum(flow.PAYMENT_COUNT)", None, "Payments in the daily flows."), ("Net position (USD)", "sum(sett.NET_USD)", "amount0", "Net settlement position as supplied.")]}],
    "glossary": [("Rail", "A payment network or scheme: wire, ACH, SEPA, cheque, instant, card.", [], "PAYPM"), ("Cut-off", "The time after which a payment is processed the next business day.", [], "PAYCT"), ("STP", "Straight-through processing: a payment that needs no manual touch.", ["straight-through"], None),
                 ("Exception", "A payment that needs repair or a decision.", [], "PAYEX"), ("Settlement", "The final exchange of funds between banks.", [], "PAYST"), ("Return", "A payment sent back by the receiving bank.", [], None), ("Fraud flag", "A flag the fraud engine put on a payment.", [], "PAYFR")],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `payments`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add payments-<version>.dmod --reason "add payments"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: payments
landing: "home:payments"
requires:
  optional:
    fraud: ">=0.1 <1"
    geography: ">=0.1 <1"
    reference_data: ">=1.0 <2"
provides:
  kinds:
    payments: [payment-cutoff, payment, payment-exception, payment-fraud-flag, payment-flow, payment-settlement]
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `payments` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
python tools/drishti.py payments verify
python tools/drishti.py payments build --lake <lake folder>
```

Printed:

```
payment-cutoff: 16 rows checked
payment: 774 rows checked
payment-exception: 332 rows checked
payment-fraud-flag: 108 rows checked
payment-flow: 110 rows checked
payment-settlement: 110 rows checked
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.payments]
root = <lake folder>
```

`verify` prints the rows per kind (16 payment-cutoff, 774 payment, 332 payment-exception, 108 payment-fraud-flag, 110 payment-flow, 110 payment-settlement). `build` writes Delta tables `payments.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Cut-offs',
     "parts": [
         ('ui', """`PAYCT PCT-WIRE-USD` shows the cut-off time, time zone and settlement system of USD wires.

The `payment-cutoff` record page (example `PAYCT PCT-WIRE-USD`) shows: Rail, Currency, Cutoff time, Time zone, Settlement system."""),
         ('cli', """```
python tools/drishti.py payments tally payment-cutoff --by RAIL
```

Printed:

```
WIRE                               6
ACH                                2
SEPA                               2
CHEQUE                             2
INSTANT                            2
CARD                               2
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: payment-cutoff
mnemonic: PAYCT
key: [CUTOFF_ID]
id-pattern: [^PCT-]
dated-by: business_date
fields:
  - {name: CUTOFF_ID, type: id, presence: required}
  - {name: RAIL, type: text, presence: required, enum: [WIRE, ACH, SEPA, CHEQUE, INSTANT, CARD]}
  - {name: CURRENCY, type: text, presence: required}
  - {name: CUTOFF_TIME, type: text, presence: required}
```"""),
     ]},
    {"title": 'A payment and its status',
     "parts": [
         ('ui', """`PAYPM <id>` shows the payment; the names are `•••` without `raw`. The status moves from INITIATED to SETTLED, REJECTED or RETURNED.

The `payment` record page (example `PAYPM PMT-20261123-00001`) shows: Rail, Direction, Status, Amount, Currency."""),
         ('cli', """```
python tools/drishti.py payments tally payment --by STATUS --sum AMOUNT_USD
```

Printed:

```
SETTLED                          609      62,311,596.60
REJECTED                          46       3,885,866.03
SENT                              45       4,460,840.85
VALIDATED                         40       3,612,247.61
RETURNED                          34       4,180,104.22
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: payment
mnemonic: PAYPM
key: [PAYMENT_ID]
id-pattern: [^PMT-]
dated-by: business_date
audit: every-view
fields:
  - {name: PAYMENT_ID, type: id, presence: required}
  - {name: RAIL, type: text, presence: required, enum: [WIRE, ACH, SEPA, CHEQUE, INSTANT, CARD]}
  - {name: DIRECTION, type: text, presence: required, enum: [IN, OUT]}
  - {name: STATUS, type: text, presence: required, enum: [INITIATED, VALIDATED, SENT, SETTLED, REJECTED, RETURNED]}
  - {name: ORIGINATOR_NAME, type: text, presence: required, mask: redact}
  - {name: BENEFICIARY_NAME, type: text, presence: required, mask: redact}
```"""),
     ]},
    {"title": 'Exceptions',
     "parts": [
         ('ui', """`PAYEX <id>` shows why a payment needs attention and who owns it. A MISSED_CUTOFF exception is raised for a payment initiated after its cut-off.

The `payment-exception` record page (example `PAYEX PEX-000001`) shows: Exception type, Status, Owner id, Age hours, Resolution."""),
         ('cli', """```
python tools/drishti.py payments tally payment-exception --by EXCEPTION_TYPE
```

Printed:

```
MISSED_CUTOFF                    272
DUPLICATE                         17
SANCTIONS_HOLD                    13
INSUFFICIENT_FUNDS                11
REPAIR_NEEDED                     10
FORMAT_ERROR                       9
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: payment-exception
mnemonic: PAYEX
key: [EXCEPTION_ID]
id-pattern: [^PEX-]
dated-by: business_date
audit: every-view
fields:
  - {name: EXCEPTION_ID, type: id, presence: required}
  - {name: PAYMENT_ID, type: id, presence: required, link: payment}
  - {name: EXCEPTION_TYPE, type: text, presence: required, enum: [MISSED_CUTOFF, REPAIR_NEEDED, SANCTIONS_HOLD, INSUFFICIENT_FUNDS, DUPLICATE, FORMAT_ERROR]}
  - {name: RAISED_AT, type: timestamp, presence: required}
```"""),
     ]},
    {"title": 'Fraud flags, flows and settlement',
     "parts": [
         ('ui', """`PAYFR <id>` shows the score and disposition as the fraud engine supplied them; `PAYFL` the day's STP rate; `PAYST` the net settlement position.

The `payment-fraud-flag` record page (example `PAYFR PFF-000001`) shows: Flag source, Score, Reason, Disposition. The `payment-flow` record page (example `PAYFL PFL-ACH-USD-20261123`) shows: Flow date, Rail, Currency, Payment count, Value usd."""),
         ('cli', """```
python tools/drishti.py payments tally payment-fraud-flag --by DISPOSITION
python tools/drishti.py payments tally payment-settlement --by SYSTEM --sum NET_USD
```

Printed:

```
$ python tools/drishti.py payments tally payment-fraud-flag --by DISPOSITION
RELEASED                          42
UNDER_REVIEW                      34
HELD                              22
REJECTED                          10

$ python tools/drishti.py payments tally payment-settlement --by SYSTEM --sum NET_USD
synthetic-ach                     14        -889,440.74
synthetic-card-settlement         14      -2,653,839.13
synthetic-cheque-clearing         14        -850,851.83
synthetic-sepa                    14      -4,563,406.51
synthetic-gbp-rtgs                14        -706,168.82
synthetic-wire-rtgs               14      -1,675,497.74
synthetic-instant                 13      -3,244,595.11
synthetic-eur-rtgs                13        -226,123.79
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: payment-fraud-flag
mnemonic: PAYFR
key: [FLAG_ID]
id-pattern: [^PFF-]
dated-by: business_date
audit: every-view
fields:
  - {name: FLAG_ID, type: id, presence: required}
  - {name: PAYMENT_ID, type: id, presence: required, link: payment}
  - {name: FLAG_SOURCE, type: text, presence: required}
  - {name: SCORE, type: amount, presence: required}
---
kind: payment-flow
mnemonic: PAYFL
key: [FLOW_ID]
id-pattern: [^PFL-]
dated-by: business_date
fields:
  - {name: FLOW_ID, type: id, presence: required}
  - {name: FLOW_DATE, type: date, presence: required}
  - {name: RAIL, type: text, presence: required, enum: [WIRE, ACH, SEPA, CHEQUE, INSTANT, CARD]}
  - {name: CURRENCY, type: text, presence: required}
```"""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `PAYPMP` (payment value by rail and status); `PAYEXP` (exceptions by type and status); `PAYSTP` (net position by settlement system). The BI models are "Payment activity", "Exception queue", "Flow and settlement" (`tables/payments/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py payments tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  payments-by-rail:
    title: Payments by rail and status
    word: PAYPMP
    source: bi.payments_payment
    views:
    - id: payments-by-rail-default
      rows: [RAIL]
      columns: [STATUS]
      values:
      - {measure: Payment value (USD), as: Payment value (USD)}
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/payments/tools/generate_data.py --out <test-data folder> --end 2026-12-04 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Bind your payment hub's feed to `payment`; install `fraud` and open the alert behind a flag from its `FRAUD_ALERT_REF`."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
