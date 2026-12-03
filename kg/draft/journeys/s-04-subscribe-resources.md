# S-04: Subscribe resources to a program

**Status:** proposed. **Confidence:** low; one inferred API program dependency. **Variants:** FlexPlus UI account-level primary subscription, and REST API resource subscription. These paths differ; this is not a parity claim.

## Stage 1 context (2026-11-27) — evidence added, steps unchanged

[prog/_index.dita](../../../documentation/src/xmlsrc/prog/_index.dita) ([extracted](../../extracted/src/xmlsrc/prog/_index.dita.json)) adds documented context around subscriptions, without changing any S-04 step or prerequisite:

- A single participant can hold subscriptions to multiple programs "at the account or service point level, with different devices being enrolled in different programs". This confirms service-point-level subscriptions exist conceptually, but still provides no FlexPlus UI procedure for them (open question below stands).
- All program types support sharing of service points and accounts across programs.
- Overlapping events from programs with shared resources are supported "provided each event targets a unique set of devices". This is an event-time constraint downstream of S-04 (relevant to EVT-01 through EVT-04), recorded here because it is a documented consequence of multi-program subscription.
- A contract is associated with each program; "participants agree to the contract's terms and conditions when they enroll in the program." How contract acceptance surfaces in the UI or API subscription flow is not documented in the reviewed sources.

## Ordered steps

1. Ensure the program accepts subscriptions at the selected resource level.
2. UI path: in `Programs > Subscriptions`, choose the program, add an account under Accounts, select it, and subscribe. This documents the account-level primary route only.
3. API path: create a subscription with `POST /api/configuration/v1/subscriptions`; choose a supported resource type and identifiers as specified by the request schema.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| UI primary subscription | Program and account exist; program accepts account-level subscriptions. | [create_accounts.dita](../../../documentation/src/xmlsrc/accounts/create_accounts.dita), “ensure the program is configured to accept subscriptions at an account level”; stated; high |
| API subscription | `start_date`, `resource_id`, and `resource_type` are required by the schema; `program_id` is present but not listed as required. | [flex_apis.yaml](../../../documentation/src/api-ref/specification/flex_apis.yaml), SubscriptionCreateRequest required list; stated; high for fields, low for program dependency |

**API operation:** `POST /api/configuration/v1/subscriptions`.

**Other subscription API operations (stage 5 redo, mapped by resource name):** `POST /api/configuration/v1/subscriptions/search` and `PATCH /api/configuration/v1/subscriptions/{subscription_id}` (medium); `DELETE` and `GET` subscription operations (medium); contract-commitments operations (`POST/PATCH /api/configuration/v1/contract-commitments`, `GET`/`DELETE` by id; low, only a resource-name parallel). `program_id` is required in the create request. No step or prerequisite change.

**Outcome check:** API specifies a successful response; the UI procedure's Subscribe action has no explicit success assertion in the extracted topic. UI check is undocumented.

## Flow

```mermaid
flowchart TD
  P[Program configured for resource level] --> U[UI: subscribe account]
  A[Account exists] --> U
  P --> R[API: create resource subscription]
  X[Selected resource exists] --> R
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| subscribe-account-ui | FlexPlus UI supports primary account subscription. | “Click the plus icon next to Accounts”; create_accounts.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| subscribe-resource-api | API creates subscriptions for supported resource types. | “The POST request helps you create a new subscription.”; flex_apis.yaml | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES subscribe-account-ui -> create-program-ui | Program must accept account-level subscriptions. | “configured to accept subscriptions at an account level”; create_accounts.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES subscribe-resource-api -> create-program-api | Program association is inferred from the journey goal; `program_id` is not schema-required. | SubscriptionCreateRequest; flex_apis.yaml | inferred | low | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- Which resource types and request fields are supported by the current tenant/API version?
- Does the API permit a subscription without `program_id`, and if so, how is the program association made?
- What is the approved UI procedure for service-point or device subscriptions? Do not infer it from the account-level route. (`prog/_index.dita` confirms account- and service-point-level subscriptions exist, but documents no procedure.)
- How is the unique-device-set constraint for overlapping events across shared-resource programs enforced or validated at subscription or scheduling time?
- Where does contract acceptance ("participants agree to the contract's terms and conditions when they enroll") appear in the UI or API subscription flow?
- What post-subscription verification should an operator use?
