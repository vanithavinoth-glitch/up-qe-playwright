# S-04: Subscribe resources to a program

**Status:** proposed. **Confidence:** low; one inferred API program dependency. **Variants:** FlexPlus UI account-level primary subscription, and REST API resource subscription. These paths differ; this is not a parity claim.

## Stage 1 context (2026-11-27) — evidence added, steps unchanged

[prog/_index.dita](../../../documentation/src/xmlsrc/prog/_index.dita) ([extracted](../../extracted/src/xmlsrc/prog/_index.dita.json)) adds documented context around subscriptions, without changing any S-04 step or prerequisite:

- A single participant can hold subscriptions to multiple programs "at the account or service point level, with different devices being enrolled in different programs". This confirms service-point-level subscriptions exist conceptually, but still provides no FlexPlus UI procedure for them (open question below stands).
- All program types support sharing of service points and accounts across programs.
- Overlapping events from programs with shared resources are supported "provided each event targets a unique set of devices". This is an event-time constraint downstream of S-04 (relevant to EVT-01 through EVT-04), recorded here because it is a documented consequence of multi-program subscription.
- A contract is associated with each program; "participants agree to the contract's terms and conditions when they enroll in the program." How contract acceptance surfaces in the UI or API subscription flow is not documented in the reviewed sources.

## Stage 7a addition (2026-12-03): CSV variant, evidence added; UI and API steps unchanged

[uploading/ressub_csv.dita](../../../documentation/src/xmlsrc/uploading/ressub_csv.dita) ([extracted](../../extracted/src/xmlsrc/uploading/ressub_csv.dita.json)) documents a third, bulk route: Flex-standard CSV `CT` records, uploaded by the [S-08](s-08-bulk-csv-upload.md) procedure. It is kept separate from the FlexPlus UI and REST API routes above.

- **Way 1, with a `contract_identifier` column:** header `type,action,contract_identifier,resource_type,resource_identifier,...`; actions add, edit, del, add_or_update.
- **Way 2, without that column:** a subscription is identified by `resource_identifier` plus `program_identifier` (optionally `subscription_active_through_date`). `CT_2` records support edit and del only.
- **Fields that subscribe a resource to a program (for add):** `resource_type` (A = account, S = service point, D = device), `resource_identifier`, `program_identifier`; `start_date` and `end_date` are optional (format YYYY-MM-DD, default start today). `contract_params` and `contract_constraints` are optional; constraints are "set up" by the Flex Program Manager.
- **Legacy:** `P` records (participant subscription) are "valid only for legacy Flex installations"; the topic recommends `CT`.
- **Conflicts kept (see gaps.md):** the intro says "two ways" but lists three bullets; "row 3" is referenced but the table has no numbered rows; recordtype_csv lists `C` for Resource Subscriptions while ressub_csv and sample_csv use `CT`; the example `contract_params` has no colon while sample_csv uses key:value; the topic does not mention the `version:v3` header.
- **Not documented:** upload UI path and who may upload for this record type; outcome; whether the program must accept subscriptions at the chosen resource level (the UI route states that; the CSV topic does not).

Graph: `csv-subscribe-with-contract-id` and `csv-subscribe-without-contract-id` are `PART_OF` S-04 (implied, medium). `program_id` is required in the API create schema (verified in `flex_apis.yaml`, and marked Y in `subscriptions_create.md`); earlier text on this page saying otherwise was wrong and has been corrected.

## Ordered steps

1. Ensure the program accepts subscriptions at the selected resource level.
2. UI path: in `Programs > Subscriptions`, choose the program, add an account under Accounts, select it, and subscribe. This documents the account-level primary route only.
3. API path: create a subscription with `POST /api/configuration/v1/subscriptions`; choose a supported resource type and identifiers as specified by the request schema.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| UI primary subscription | Program and account exist; program accepts account-level subscriptions. | [create_accounts.dita](../../../documentation/src/xmlsrc/accounts/create_accounts.dita), “ensure the program is configured to accept subscriptions at an account level”; stated; high |
| API subscription | `start_date`, `resource_id`, `resource_type`, `program_id` and `subscription_type` are required by the schema. | [flex_apis.yaml](../../../documentation/src/api-ref/specification/flex_apis.yaml), SubscriptionCreateRequest `required` list on `data.attributes`; stated; high |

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
| REQUIRES subscribe-resource-api -> create-program-api | The create request schema requires `program_id`, so a program must exist before the API subscription; the dependency is stated by the schema, not just inferred from the journey goal. | SubscriptionCreateRequest (`required` list on `data.attributes`); flex_apis.yaml; `subscriptions_create.md` marks `program_id` as required (Y) | stated | high | [ ] approve [ ] reject [ ] needs-info | Corrected 2026-12-03 (earlier text said `program_id` was not schema-required; verified in the spec). |

## Post-stage-8 step 1 (2026-12-04): legacy v3 subscriptions API (pointer; steps unchanged)

[subscriptions-v3.md](../../../documentation/src/docs/apis/subscriptions-v3.md) documents `POST /api/v3/subscriptions` (required: `type`, `start_date`, `resource_id`, `resource_type`, `program_id`, `subscription_type`; success documented as 200), view, update, search and delete. Node `api-legacy-v3-subscriptions` (RELATED_TO S-04, implied, low; REQUIRES `api-legacy-v3-programs`, stated by the `program_id` row). Differences kept as conflicts: `start_date` required here, not required in the current extraction; view and update request lines end `{subscription_id|` (source typo); the Search example already uses the current `/api/configuration/v1/subscriptions/search` path; programs-v3 create documents 201 while this page documents 200. See [gaps.md](../gaps.md).

## Open questions

- Which resource types and request fields are supported by the current tenant/API version?
- The API create schema requires `program_id` and `subscription_type` (`bulk` Secondary examples in `subscriptions_create.md` omit `parent_subscription_id`, which that page also marks required for secondary subscriptions): which rule applies to bulk Secondary subscriptions?
- What is the approved UI procedure for service-point or device subscriptions? Do not infer it from the account-level route. (`prog/_index.dita` confirms account- and service-point-level subscriptions exist, but documents no procedure.)
- How is the unique-device-set constraint for overlapping events across shared-resource programs enforced or validated at subscription or scheduling time?
- Where does contract acceptance ("participants agree to the contract's terms and conditions when they enroll") appear in the UI or API subscription flow?
- What post-subscription verification should an operator use?
- (Stage 7a) For CSV subscription uploads: which roles may upload, does the FlexPlus Upload CSV page accept `CT` records, and is `CT` or `C` the correct type code for Resource Subscriptions (recordtype_csv vs ressub_csv)?
