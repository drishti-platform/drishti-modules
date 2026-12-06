# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The fraud module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/fraud/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import gen_fraud_sample as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

REG = ["NA", "EMEA", "APAC", "LATAM"]
ALL = ["fraud-event", "fraud-alert", "fraud-rule-hit", "fraud-queue", "fraud-chargeback", "fraud-loss"]
K_ = {
    "fraud-event": K("FRDEV", "Fraud event", "A card, account, application, payment or cheque event the fraud engine looked at, with the score and disposition as supplied.", "EVENT_ID", "FEV", """
EVENT_ID id R Event id: FEV-, the date and a number
EVENT_TYPE code R CARD_NOT_PRESENT, ACCOUNT_TAKEOVER, APPLICATION, PAYMENT_SCAM or CHECK
CHANNEL code R ONLINE, MOBILE, POS, BRANCH or CALL_CENTRE
REGION code R Region of the event (the row-rule field)
CUSTOMER_REF text R:hash Opaque reference of the customer (hashed; never a name)
CARD_LAST4 text O:last4 Last four digits of the card, for card events
OCCURRED_AT timestamp R When the event happened (UTC)
AMOUNT amount R Amount in the event currency
CURRENCY code R ISO 4217 currency
AMOUNT_USD amount(USD) R Amount in US dollars as supplied
MERCHANT_NAME text O Merchant for a card event (invented in the sample)
COUNTRY_ISO2 code R Country of the event (joins to geography)
DISPOSITION code R GENUINE, SUSPECTED, UNDER_REVIEW or CONFIRMED_FRAUD, as the source supplied
SCORE amount R Fraud score as supplied by the engine; never computed here
ENGINE text R Engine that supplied the score
LIST_ENTRY_REF id O Watch-list entry matched by the engine (a supplied key into watchlists)
""", audit=True, enums={"EVENT_TYPE": gen.TYPES, "CHANNEL": ["ONLINE", "MOBILE", "POS", "BRANCH", "CALL_CENTRE"], "REGION": REG,
                         "DISPOSITION": ["GENUINE", "SUSPECTED", "UNDER_REVIEW", "CONFIRMED_FRAUD"]}, ranges={"AMOUNT": (0, None), "SCORE": (0, 100)}, name="EVENT_TYPE",
                    see=["fraud-alert", "fraud-loss"], bi=["EVENT_TYPE", "CHANNEL", "REGION", "DISPOSITION", "COUNTRY_ISO2", "AMOUNT_USD", "SCORE"]),
    "fraud-alert": K("FRDAL", "Fraud alert", "An alert on an event, in an investigator queue, with its analyst and, for a confirmed fraud, a second reviewer.", "ALERT_ID", "FAL", """
ALERT_ID id R Alert id: FAL- and a number
EVENT_ID id R The event it is about
REGION code R Region (the row-rule field)
RAISED_AT timestamp R When raised (UTC)
SCORE amount R Score as supplied
SEVERITY code R LOW, MEDIUM or HIGH as supplied
STATUS code R OPEN, IN_REVIEW, CLOSED_FRAUD or CLOSED_GENUINE
QUEUE_ID id R The investigator queue
RULE_HITS integer R Rules that fired, as supplied
ANALYST_ID text O The analyst who took it
REVIEWER_ID text O The second person who confirmed a fraud closure (four eyes)
""", audit=True, links={"EVENT_ID": "fraud-event", "QUEUE_ID": "fraud-queue"}, enums={"REGION": REG, "SEVERITY": ["LOW", "MEDIUM", "HIGH"],
                                                                                    "STATUS": ["OPEN", "IN_REVIEW", "CLOSED_FRAUD", "CLOSED_GENUINE"]},
                    ranges={"SCORE": (0, 100)}, name="QUEUE_ID", rules=[{"type": "differ", "a": "ANALYST_ID", "b": "REVIEWER_ID", "text": "four eyes: the reviewer must differ from the analyst"},
                                                                            {"type": "present", "a": "REVIEWER_ID", "when": ["STATUS", ["CLOSED_FRAUD"]], "text": "a fraud closure names its second reviewer"}],
                    see=["fraud-event", "fraud-rule-hit", "fraud-queue"], bi=["STATUS", "SEVERITY", "QUEUE_ID", "REGION", "SCORE"]),
    "fraud-rule-hit": K("FRDRH", "Rule hit", "One rule that fired on an alert, with the weight and action the rule engine supplied.", "HIT_ID", "FRH", """
HIT_ID id R Hit id: FRH- and a number
ALERT_ID id R The alert
RULE_ID text R The rule's id in the rule engine
RULE_NAME text R The rule's name
HIT_AT timestamp R When it fired (UTC)
WEIGHT amount R Weight as supplied by the rule engine
ACTION code R DECLINE, REVIEW, STEP_UP or ALLOW, as the rule engine supplied
""", audit=True, links={"ALERT_ID": "fraud-alert"}, enums={"ACTION": ["DECLINE", "REVIEW", "STEP_UP", "ALLOW"]}, name="RULE_NAME", see=["fraud-alert"], bi=["RULE_ID", "ACTION", "WEIGHT"]),
    "fraud-queue": K("FRDQU", "Investigator queue", "A work queue of fraud alerts with its team, skill and service-level target.", "QUEUE_ID", "FQU", """
QUEUE_ID id R Queue id: FQU- and a number
NAME text R Queue name
TEAM text R Owning team
SKILL code R senior or standard
SLA_MINUTES integer R Minutes within which an alert should be picked up
ANALYST_COUNT integer R Analysts staffed on the queue
""", dated="dated snapshot", enums={"SKILL": ["senior", "standard"]}, ranges={"SLA_MINUTES": (0, None)}, see=["fraud-alert"], bi=["NAME", "TEAM", "SKILL", "SLA_MINUTES", "ANALYST_COUNT"], retention=40),
    "fraud-chargeback": K("FRDCB", "Chargeback", "A chargeback received against a fraud event, with its reason code, deadline and status.", "CHARGEBACK_ID", "FCB", """
CHARGEBACK_ID id R Chargeback id: FCB- and a number
EVENT_ID id R The disputed event
REASON_CODE text R The scheme's reason code
RECEIVED_ON date R Date received
AMOUNT_USD amount(USD) R Disputed amount in US dollars as supplied
STATUS code R RECEIVED, REPRESENTED, WON or LOST
DEADLINE_DATE date R Date the response is due
""", audit=True, links={"EVENT_ID": "fraud-event"}, enums={"STATUS": ["RECEIVED", "REPRESENTED", "WON", "LOST"]}, ranges={"AMOUNT_USD": (0, None)}, name="REASON_CODE",
                         rules=[{"type": "order", "a": "RECEIVED_ON", "b": "DEADLINE_DATE", "text": "the deadline is after the receipt"}], see=["fraud-event", "fraud-loss"],
                         bi=["STATUS", "REASON_CODE", "AMOUNT_USD"]),
    "fraud-loss": K("FRDLS", "Fraud loss", "A booked loss against a confirmed fraud event, as the finance system supplied it.", "LOSS_ID", "FLS", """
LOSS_ID id R Loss id: FLS- and a number
EVENT_ID id R The event
LOSS_TYPE code R GROSS, RECOVERY or WRITE_OFF
AMOUNT_USD amount(USD) R Amount in US dollars as booked
BOOKED_ON date R Booking date
CATEGORY code R The fraud type of the event
""", audit=True, links={"EVENT_ID": "fraud-event"}, enums={"LOSS_TYPE": ["GROSS", "RECOVERY", "WRITE_OFF"], "CATEGORY": gen.TYPES}, ranges={"AMOUNT_USD": (0, None)}, name="CATEGORY",
                     see=["fraud-event", "fraud-chargeback"], bi=["LOSS_TYPE", "CATEGORY", "AMOUNT_USD"]),
}
ROLES_KINDS = list(K_)

S = {
    "id": "fraud", "domain": "fraud", "code": "FRD", "title": "Fraud", "menu": "fraud", "icon": "exclamation-diamond", "home": "fraud", "fincrime": True, "personal": True,
    "about": "Fraud events, alerts, rule hits, investigator queues, chargebacks and losses for card, account, application and payment fraud; scores as supplied",
    "intro": "Card, account-takeover, application, payment-scam and cheque fraud: the events a fraud engine scored, the alerts and rule hits it raised, the investigator queues, chargebacks and booked losses. "
             "**Drishti shows, explains and routes; it never scores.** Scores, dispositions and rule actions are as the engine and the analysts supplied them.",
    "what": "A set of fraud data kinds with a lens, a Home and BI models. The event is the centre: an alert, its rule hits, a chargeback and a loss all point back to it. "
            "Queues show where work waits against its service-level target. Customers appear only as hashed references; card numbers only as their last four digits. "
            "An event or alert can carry a key into the `watchlists` module (optional); the module does no matching of its own.",
    "lens_title": "Drishti Fraud", "lens_about": "Fraud events, alerts, queues, chargebacks and losses as the engine and the analysts supply them. Nothing is scored here; every view is audited",
    "home_about": "Alerts by queue against their service level, chargebacks near their deadline, losses booked: freshness by table and what needs you",
    "placeholder": "FRDEV <event id>, FRDAL <alert id>, FRDQU <queue id>  then <GO>",
    "optional": {"reference-data": ">=1.0 <2", "watchlists": ">=0.1 <1", "geography": ">=0.1 <1"}, "optional_kinds": {"reference-data": ["party"], "watchlists": ["watchlist-entry"], "geography": ["country"]},
    "dep_optional": "`watchlists` (the entry an event matched), `reference-data` (the party behind a customer reference), `geography` (country joins); without them those joins are off and say which data was not found.",
    "customer_source": "The bank's fraud engine, rule engine, case tool, chargeback and ledger systems (exports as JSONL)",
    "sources_text": "No public source. A site loads the fraud engine's events and alerts, the rule engine's hits, its queue set-up, the chargeback system's items and the ledger's loss bookings, one JSONL file per table and business date.",
    "joins": "- `fraud-event.LIST_ENTRY_REF` joins to `watchlist-entry` of `watchlists` by the supplied key (no name matching).\n- `CUSTOMER_REF` is an opaque hash; a site that holds the mapping may join it to the `party` kind of `reference-data`.\n- `COUNTRY_ISO2` joins to `geography.country`.",
    "as_supplied": "SCORE, SEVERITY, DISPOSITION and rule WEIGHT and ACTION are the engines' and the analysts' own; the module never computes, adjusts or re-ranks them.",
    "load_note": "Customer references are hashed and card numbers reduced to four digits already in the sample; masks still apply to every reader without the `raw` permission.",
    "safety": ["**Scores and dispositions are as supplied.** The module shows, explains and routes; it does not score or decide.",
               "**Closing an alert as fraud uses four eyes:** the analyst and a different reviewer are both recorded (checked by `verify`).",
               "**Personal data is masked by default** (customer reference hashed, card number last four) and row rules limit a reader to their region.",
               "**Every view is audited** (`audit: every-view` on the event, alert, rule-hit, chargeback and loss contracts).", "**Synthetic data only** is committed."],
    "four_eyes": "An alert closed as fraud records its analyst (`ANALYST_ID`) and a different reviewer (`REVIEWER_ID`); `verify` rejects the same person twice. Enforcing the second approval at the moment of closing, through the framework's Approvals queue, is **planned**.",
    "roles": [("fraud-analyst", ROLES_KINDS, {"fraud-event": "REGION in $user.regions", "fraud-alert": "REGION in $user.regions"}), ("fraud-manager", ROLES_KINDS, {})],
    "use_text": "**Following an event.** `FRDEV <event id>` shows the event with the engine's score and disposition as supplied; its alert (`FRDAL`) shows the queue, the analyst and, for a confirmed fraud, the second reviewer; "
                "`FRDRH` lists the rules that fired and their actions; `FRDCB` and `FRDLS` show the chargeback and the booked loss. `FRDQU` shows a queue's service-level target; the module reports where work waits, it does not assign it.",
    "tutorial_goal": "follow a fraud event to its alert, rule hits, chargeback and loss.",
    "scenarios": [
        ("Look at an event", "**UI:** `FRDEV` with an event id opens it: type, channel, amount, the engine's score as supplied, the disposition. The customer shows as a hash.", "python tools/drishti.py fraud tally fraud-event --by EVENT_TYPE --sum AMOUNT_USD"),
        ("Its alert and rules", "Open the alert of an event (`FRDAL <alert id>`): queue, severity, analyst and reviewer. `FRDRH` shows each rule that fired with its action as the rule engine supplied.", "python tools/drishti.py fraud tally fraud-rule-hit --by RULE_ID"),
        ("Queues and service levels", "`FRDQU FQU-001` shows the senior card queue with its target in minutes and its staffing. The Home counts open alerts by queue.", "python tools/drishti.py fraud tally fraud-alert --by QUEUE_ID"),
        ("Chargebacks and losses", "`FRDCB <id>` shows a chargeback with its reason code and deadline; `FRDLS <id>` the loss booked against the confirmed event.", "python tools/drishti.py fraud tally fraud-chargeback --by STATUS --sum AMOUNT_USD\npython tools/drishti.py fraud verify --only fraud-alert"),
    ],
    "next_text": "Bind your fraud engine's events and alerts to `fraud-event` and `fraud-alert`; install `watchlists` to join the matched entry.",
    "tally": ("fraud-event", "EVENT_TYPE", "AMOUNT_USD"),
    "rachana_text": "no function of its own; events join to watch-list entries when `watchlists` is installed: `join fraud-event to watchlists.watchlist-entry on LIST_ENTRY_REF`.",
    "genui": [("fraud_event_review", "an event with its score as supplied, alert, rule hits", ["fraud-event", "fraud-alert", "fraud-rule-hit"]),
              ("fraud_queue_status", "a queue and its alerts against the service level", ["fraud-queue", "fraud-alert"]),
              ("fraud_loss_view", "chargebacks and booked losses of an event", ["fraud-chargeback", "fraud-loss"])],
    "calc": [("fraud_loss_rate_bps", "fraud_loss_rate_bps(loss, volume)", "booked loss over transaction volume, in basis points", "fraud_loss_rate_bps(LOSS_USD, VOLUME_USD)"),
             ("fraud_alert_precision", "fraud_alert_precision(confirmed, alerts)", "confirmed alerts over alerts, as a fraction", "fraud_alert_precision(CONFIRMED, ALERTS)"),
             ("fraud_minutes_to_sla", "fraud_minutes_to_sla(raised_ts, now_ts, sla_minutes)", "minutes left before the queue's target", "fraud_minutes_to_sla(RAISED_AT, NOW, SLA_MINUTES)")],
    "presets": [{"id": "events-by-type", "title": "Events by type and channel", "word": "FRDTYP", "source": "bi.fraud_fraud_event", "detail": "Events and value by type and channel", "rows": ["EVENT_TYPE"], "columns": ["CHANNEL"], "values": ["Events"]},
                {"id": "alerts-by-queue", "title": "Alerts by queue and status", "word": "FRDQST", "source": "bi.fraud_fraud_alert", "detail": "Alerts by queue and status", "rows": ["QUEUE_ID"], "columns": ["STATUS"], "values": ["Alerts"]},
                {"id": "losses-by-category", "title": "Losses by category and type", "word": "FRDLOS", "source": "bi.fraud_fraud_loss", "detail": "Booked losses by category", "rows": ["CATEGORY"], "columns": ["LOSS_TYPE"], "values": ["Loss (USD)"]}],
    "models": [
        {"name": "event-review", "title": "Event review", "description": "Events by type, channel, region and disposition with the engine's scores as supplied.", "tables": [("events", "fraud_fraud_event", "fact")],
         "measures": [("Events", "count(events)", None, "How many events."), ("Event value (USD)", "sum(events.AMOUNT_USD)", "amount0", "Sum in US dollars as supplied."), ("Average score", "avg(events.SCORE)", None, "Simple average of the engine's scores; not a new score.")]},
        {"name": "alert-workload", "title": "Alert workload", "description": "Alerts by queue, status and severity, and the rules that fired.", "tables": [("alerts", "fraud_fraud_alert", "fact"), ("hits", "fraud_fraud_rule_hit", "fact")],
         "measures": [("Alerts", "count(alerts)", None, "How many alerts."), ("Rule hits", "count(hits)", None, "How many rule hits.")]},
        {"name": "dispute-and-loss", "title": "Disputes and losses", "description": "Chargebacks by status and booked losses by category.", "tables": [("chargebacks", "fraud_fraud_chargeback", "fact"), ("losses", "fraud_fraud_loss", "fact")],
         "measures": [("Chargebacks", "count(chargebacks)", None, "How many chargebacks."), ("Chargeback value (USD)", "sum(chargebacks.AMOUNT_USD)", "amount0", "Disputed value."), ("Loss (USD)", "sum(losses.AMOUNT_USD)", "amount0", "Booked losses as supplied.")]}],
    "glossary": [("Fraud event", "A card, account, application, payment or cheque event the fraud engine looked at.", [], "FRDEV"),
                 ("Disposition", "The outcome of an event as the source supplied it: genuine, suspected, under review or confirmed fraud.", [], None),
                 ("Chargeback", "A dispute the card scheme or the customer's bank raises on a payment.", [], "FRDCB"),
                 ("Rule hit", "One rule of the rule engine that fired on an alert.", [], "FRDRH"),
                 ("Queue", "A work list of alerts for a team of investigators, with a service-level target.", [], "FRDQU"),
                 ("Account takeover", "A third party taking control of a customer's account.", ["ATO"], None),
                 ("Card not present", "A card payment made without the physical card, for example online.", ["CNP"], None)],
    "kinds": K_,
}

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
