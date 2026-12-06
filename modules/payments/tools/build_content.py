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
import gen_payments_sample as gen  # noqa: E402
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
""", dated="dated snapshot", enums={"RAIL": RAILS}, name="SETTLEMENT_SYSTEM", see=["payment", "payment-settlement"], bi=["RAIL", "CURRENCY", "CUTOFF_TIME"], retention=40),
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
    "id": "payments", "domain": "payments", "code": "PAY", "title": "Payments", "menu": "payments", "icon": "arrow-left-right", "home": "payments", "personal": True,
    "about": "Payment flows, cut-offs, exceptions, settlement positions and fraud flags as supplied",
    "intro": "Payments as the operations systems supply them: individual payments with their status and cut-off, the exceptions that need repair, the fraud flags with their scores, daily flows by rail and currency, and the settlement positions. "
             "**The module does not score, route or repair.** Fraud scores and dispositions are the fraud engine's; the module shows, explains and routes.",
    "what": "A set of six kinds with a lens, a Home and BI models. A payment is the centre: its cut-off says whether it was late, its exceptions and fraud flags point back to it, the flows aggregate by rail and currency "
            "and the settlement positions show what is due. A fraud flag can carry a key into the `fraud` module (optional). Originator and beneficiary names are masked for readers without the `raw` permission.",
    "lens_title": "Drishti Payments", "lens_about": "Payments, cut-offs, exceptions, flows and settlement as the operations systems supply them. Nothing is scored or repaired here",
    "home_about": "Exceptions by age and owner, flows against the cut-off, rejects and returns, settlement positions: freshness by table and what needs you",
    "placeholder": "PAYPM <payment id>, PAYEX <exception id>, PAYCT <cut-off id>  then <GO>",
    "optional": {"fraud": ">=0.1 <1", "geography": ">=0.1 <1", "reference-data": ">=1.0 <2"}, "optional_kinds": {"fraud": ["fraud-alert"], "geography": ["country"], "reference-data": ["party"]},
    "dep_optional": "`fraud` (the alert behind a flag), `geography` (country joins), `reference-data` (parties); without them those joins are off and say which data was not found.",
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
    "rachana_text": "no function of its own; exceptions join to payments: `join payment-exception to payment on PAYMENT_ID`.",
    "genui": [("payment_status", "a payment with its cut-off and exceptions (masked)", ["payment", "payment-cutoff", "payment-exception"]), ("payment_flows", "daily flows and STP rates by rail", ["payment-flow"]),
              ("payment_fraud_flags", "fraud flags with their supplied scores", ["payment-fraud-flag"])],
    "calc": [("pay_stp_rate", "pay_stp_rate(total, exceptions)", "payments without an exception over all payments, in percent", "pay_stp_rate(PAYMENT_COUNT, REJECT_COUNT)"), ("pay_net_position", "pay_net_position(gross_in, gross_out)", "inflows minus outflows", "pay_net_position(GROSS_IN_USD, GROSS_OUT_USD)"),
             ("pay_minutes_to_cutoff", "pay_minutes_to_cutoff(now_local, cutoff_time)", "minutes left before the cut-off (negative when missed)", "pay_minutes_to_cutoff(NOW, CUTOFF_TIME)")],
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

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
