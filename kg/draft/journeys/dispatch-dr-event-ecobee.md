# Journey: Dispatch a DR event to ecobee devices in FlexPlus

**Variant:** FlexPlus UI, program type `DR - Direct Load Control`, device model `EcobeePlus`.
**Catalog mapping:** EVT-01 variant (EcobeePlus, DR - Direct Load Control), composing S-01, S-02, SET-02, S-03, S-04 and EVT-01. No separate catalog ID is assigned. Decision recorded in the catalog's "Changes this stage" table (stage 0, 2026-11-27); SMEs may override.
**Journey confidence:** low (one step has no documented FlexPlus procedure).
**Status:** proposed. Pilot draft built from 6 topics and the OpenAPI spec.

## Needs SME attention (read first)

1. **How does a user create a subscription in FlexPlus?** Docs cover only viewing and editing subscriptions. The API (`POST /subscriptions`) and CSV upload exist. Step 5 can't be automated through the UI until this is confirmed.
2. **Is Publish the dispatch?** The docs never use "dispatch" for the Publish click. They only say devices are dispatched when an event runs.
3. **Is the post-bulk-add wait required for small QE data sets?** The documented wait times are for 10,000+ devices.
4. **Does a new program need enabling?** The API has `/programs/{id}/enable` and `/disable`, but no UI topic mentions it.

## Journey (ordered)

```mermaid
flowchart TD
  A[1 Create account] --> B[2 Create service point]
  B --> C[3 Add ecobee device]
  P[4 Create DR-DLC program] --> S
  C --> S[5 Subscribe resource to program<br/>UI path unknown]
  S --> W[wait after bulk add]
  W --> E[6 Schedule event: create draft]
  E --> U[7 Publish]
  U --> V{{Check: event in Events inventory}}
  X[Customer enrolled in ecobee BYOT<br/>and enrollment CSV uploaded] -.external.-> C
```

| # | Step | UI path | API | Prerequisites |
|---|---|---|---|---|
| 1 | Create account | Resources > Accounts > + | `POST /v1/accounts` | none. Only Identifier is mandatory |
| 2 | Create service point | Resources > Service Points > + | `POST /v1/service-points` | step 1. Needs Identifier and Account Id |
| 3 | Add ecobee device | Resources > Devices > Add Device | `POST /v1/devices` | step 2, ecobee BYOT enrollment, enrollment CSV on ZEUS portal |
| 4 | Create program | Programs > List > + | `POST /v1/programs` | none |
| 5 | Subscribe resource | **unknown** | `POST /v1/subscriptions` (`program_id`, `resource_id`, `resource_type`) | steps 3 and 4 |
| 6 | Schedule event | Dashboard > DR Management > Programs > Schedule Event | not found (v2 events path lists GET; creation is likely under v1, to verify) | steps 4 and 5 |
| 7 | Publish event | Summary > Publish | same as 6 | step 6 |
| 8 | Verify | Dashboard > DR Management > Events | `GET /v2/events/{id}` | step 7 |

Constraints that apply: event duration at most 6 hours; summer programs allow cooling events only, winter programs heating only; all devices of an ecobee thermostat group must be in the same program; mandatory events can't be opted out.

## Review table

| ID | Claim | Evidence | Basis | Conf. | Decision | Comment |
|---|---|---|---|---|---|---|
| e1 | Service point requires account | create_sps.dita: "You must add an account before you can add a service point." | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| e2 | Device requires service point | create_sps.dita: "you must add a service point before you can add devices" | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| e3 | Subscription requires program | flex_apis.yaml: `program_id` | implied | high | [ ] approve [ ] reject [ ] needs-info | |
| e4 | Subscription requires an existing resource (device here) | flex_apis.yaml: `resource_id`, `resource_type` | implied | medium | [ ] approve [ ] reject [ ] needs-info | Could be account or service point level instead |
| e5 | Schedule event requires program | schedule_fp.dita: "Select the required program" | implied | medium | [ ] approve [ ] reject [ ] needs-info | |
| e6 | Schedule event requires subscribed resources | schedule_fp.dita: "resources with active subscriptions" | implied | medium | [ ] approve [ ] reject [ ] needs-info | |
| e7 | Publish requires scheduled draft | schedule_fp.dita: "click Publish" | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| e8 | Wait time applies before dispatch after bulk add | ecobee/dispatch.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | Applies to small test data? |
| e9 | Event is verified in Events inventory by stage | events_inv.dita, event_snippets.dita | implied | medium | [ ] approve [ ] reject [ ] needs-info | Which stage right after Publish? |
| n1 | Step 5 (subscribe) UI path | none found | implied | low | [ ] approve [ ] reject [ ] needs-info | Provide UI path or confirm API/CSV only |

## Conflicts and open questions

- Docs list event stages (Draft, Idle, Pending, Active, Completed, Canceled, Deleted) but don't say which stage follows Publish.
- Subscription can be at account, service point or device level, so the account, service point and device steps may not all be needed. A minimal journey could subscribe at account level.
