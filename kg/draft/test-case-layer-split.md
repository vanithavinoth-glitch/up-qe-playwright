# Test-case split by what is needed to verify it

Source: `Flex Platform - Test Cases.xlsx`, sheet `Unique_Test_Cases`. The header says 47 compressed test cases; I found **42 rows** (41 distinct IDs; TC-26 appears twice with different content; IDs 11, 15, 23, 31, 32, 35-38 and 40 are absent). Confirm with the sheet owner.

**Status: my reading of titles and steps. Not SME-confirmed.** Classification may change once the Steps text is read in full for each case.

Layers (see the coverage discussion):
- **L1 Platform:** verifiable on qe-test from FlexPlus (UI evidence), with dummy `QA_AUTO_` data and, for email, the test mailbox. No device receipt needed.
- **L1+ Platform, with a dependency:** same, but needs something extra: a feature enabled, a second user or tenant, an SME rule, an inbound SMS channel, or a test-case definition.
- **L2 Connector/adapter:** needs a vendor connector, a simulator or a mock to prove what a device or OEM received. Not verifiable from FlexPlus alone.
- **Out of scope:** not applicable to the FlexPlus-only decision.

## Summary

| Layer | Count | Cases |
|---|---:|---|
| L1 Platform, ready | 21 | TC-01, 03, 04, 05, 06, 07, 08, 10, 12, 13, 14, 16, 17, 18, 20, 21, 24, 25, 26 (scheduled-status row), 49, 51 |
| L1+ Platform, with a dependency | 12 | TC-19, 22, 27, 28, 29, 30, 33, 34, 39, 41, 42, 48 |
| L2 Connector/adapter | 8 | TC-02, 43, 44, 45, 46, 47, 50, 26 (DERAPI early-start row) |
| Out of scope (DROMS only) | 1 | TC-09 |
| **Total rows** | **42** | |

## L1 Platform, ready

| TC | Pri | What it checks | Evidence | Notes |
|---|---|---|---|---|
| TC-01 | P0 | DLC, scope resolution, exactly-once, no notification | UI status, event report | "Exactly once" needs a count view (SME Q4). Run on qe-test now that DLC is offered. |
| TC-03 | P1 | BDR, accounts notified, no control signal, no feedback | Notification report/CSV, test mailbox | Already run once: PASS WITH GAPS. Rerun with lead above 15 minutes. |
| TC-04 | P0 | Notifications only when the trigger is enabled | Notification report, mailbox | DROMS portion out of scope. |
| TC-05 | P0 | Event created within 15 minutes of start, no lead-time error | UI validation, status | Resideo note: device-side verification is L2. |
| TC-06 | P1 | 15 min to 4 h lead, no notification in the past | Notification times, mailbox | |
| TC-07 | P1 | Duration extremes, no duplicate dispatch | Event report | 10-hour events make runs long. |
| TC-08 | P0 | Scope resolved from the event's own dispatch type, immutable | UI, event detail | |
| TC-10 | P0 | Dispatch at primary-subscription resource type, no double dispatch | Targeted resources view | Needs subscriptions at more than one level. |
| TC-12 | P2 | Removed participants excluded | Targeted resources, feedback | |
| TC-13 | P0 | Event inherits notification config from template | Template and event detail | |
| TC-14 | P0 | Config changed at scheduling diverges from template | Template and event detail | |
| TC-16 | P0 | No notifications configured, still dispatches | Event status, notification report empty | |
| TC-17 | P1 | Trigger-to-notification matrix | Notification report, mailbox | Blocked in part by the unresolved N versus S trigger question. |
| TC-18 | P2 | Ad hoc notification on an active event | Notification report, mailbox | |
| TC-20 | P0 | Deleted event: no dispatch, notifications withdrawn | Event status, notification report | |
| TC-21 | P0 | Cancel at increasing proximity to start | Event status | Timing-sensitive. |
| TC-24 | P1 | Reschedule re-anchors notifications | Notification times | |
| TC-25 | P2 | Add/remove resources on a pending or active event | Targeted resources, notifications | |
| TC-26 (row 1) | P2 | Scheduled event: no dispatch yet, editable | Event stage | Stages are documented (Idle, Pending, Active). |
| TC-49 | none | Empty groups | UI, event status | No priority or steps written in the sheet. |
| TC-51 | none | Device-level report | Device-level report | No priority or steps written. |

## L1+ Platform, with a dependency

| TC | What it checks | What it needs |
|---|---|---|
| TC-19 | Opt-out outcomes during an active event | An inbound SMS or email reply channel to submit opt-outs. Without it, only the UI opt-out path (events_inv.dita) can be run. |
| TC-22 | Cancel an active event, release signal reaches every resource | Status and end time are L1. "Release signal reaches" is L2. |
| TC-27 | DROMS versus FlexPlus equivalence | The DROMS half is out of scope. The FlexPlus half is L1. |
| TC-28 | Dispatch independent of the creating principal | Two principals: the service account FlexPlus uses by default and a named tenant user. |
| TC-41 | Concurrent events in one program | The overlap rule (unique device set per event) confirmed by an SME. |
| TC-29 | All three types on DROMS and FlexPlus | Same: FlexPlus half only. |
| TC-30 | PCD parent event | PCD enabled for the tenant, a six-hour scheduling buffer. |
| TC-33 | PCD child events do the dispatch, parent aggregates feedback | PCD enabled, plus feedback views. |
| TC-34 | No dispatch across tenant or environment boundary | A second tenant. (A cross-tenant user variable exists in `.env`, by name only.) The "four production environments" part is not applicable on qe-test. |
| TC-39 | Dispatch from 1 resource to 132,103 | Small counts are L1. The full-scale case needs load tooling and data volume. |
| TC-42 | Resource in two programs' events, stacking rule | An SME rule for the stacking, and two programs. |
| TC-48 | Virtual devices | The sheet has no steps. Define the case first. |

## L2 Connector/adapter

| TC | What it checks | Why it is not a FlexPlus check |
|---|---|---|
| TC-02 | AFC battery discharge signal, charge/discharge mode in feedback | Needs the connector's response. |
| TC-43 | Mixed fleet, each vendor receives its own protocol | Vendor protocol translation. |
| TC-44 | Single-model fleets, correct adapter invoked | Adapter-level. |
| TC-45 | Partial adapter failure, simulator-injected | Needs a simulator. |
| TC-46 | OpenADR devices get a signal, not via connectors | Needs an OpenADR client or simulator. |
| TC-47 | Storage with solar, batteries discharge | Device behavior. |
| TC-50 | OpenADR sending of pending events | Needs an OpenADR client or simulator. |
| TC-26 (row 2) | Early-start dispatch with DERAPI connectors (setpoint sent twice, OEM applies the second) | OEM-side behavior. |

## Out of scope

| TC | Reason |
|---|---|
| TC-09 | Platform column is DROMS only. FlexPlus-only decision. |

## Questions this raises for the SME

1. Is the "47" in the sheet header correct, or are cases missing from the Unique_Test_Cases sheet? (IDs 11, 15, 23, 31, 32, 35-38, 40.)
2. Which L2 cases already have connector-level tests elsewhere, and who owns them?
3. Is there an OpenADR or vendor simulator in any environment (TC-45 mentions one)?
4. TC-48, 49, 50 and 51 have no priority or steps. Who defines them?
5. What is TC-26's second row (DERAPI) meant to be? It reuses the ID.
