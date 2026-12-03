# S-01: Create the resource hierarchy

**Status:** proposed. **Variant:** FlexPlus UI and REST API; distinct paths, not a parity claim.

## Ordered steps

1. Create an account in FlexPlus (`Resources > Accounts > Add Account`) or use `POST /api/configuration/v1/accounts`. FlexPlus requires Identifier; the API operation is documented, but API field details are not fully assessed here.
2. Create a service point in FlexPlus (`Resources > Service Points`) or use `POST /api/configuration/v1/service-points`. Supply Identifier and Account Id in the UI.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Create account | No documented journey prerequisite. | [create_accounts.dita](../../../documentation/src/xmlsrc/accounts/create_accounts.dita), “Only the Identifier field is a mandatory field.”; stated; high |
| Create service point | Account exists. | [create_sps.dita](../../../documentation/src/xmlsrc/service_points/create_sps.dita), “You must add an account before you can add a service point.”; stated; high |

**API operations:** `POST /api/configuration/v1/accounts`; `POST /api/configuration/v1/service-points` in [flex_apis.yaml](../../../documentation/src/api-ref/specification/flex_apis.yaml).

**Other account and service-point API operations (stage 5 redo, mapped by resource name, medium):** accounts: `POST .../accounts/search`, `GET .../accounts`, `GET`/`DELETE .../accounts/{account_id}`, `PATCH .../accounts`, `GET .../accounts/{account_id}/events`; service points: `GET .../service-points`, `GET`/`DELETE`/`PATCH .../service-points/{service_point_id}`, `POST .../service-points/search`, `PATCH .../{service_point_id}/transfer`. No step or prerequisite change.

**Outcome check:** UI topics say Flex creates each resource after Submit; API endpoints document successful responses. Verify the created account/service point in the UI or returned API data. This check is an operational assertion, not a documented test procedure.

## Flow

```mermaid
flowchart TD
  A[Create account: UI or API] --> B[Create service point: UI or API]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| create-account | Create an account; Identifier is mandatory in UI. | “Only the Identifier field is a mandatory field.”; create_accounts.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| create-service-point | Create a service point after an account. | “You must add an account before you can add a service point.”; create_sps.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES create-service-point -> create-account | Account creation precedes service-point creation. | Same quote; create_sps.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- Which API request fields are required for these operations beyond what the route-level summary shows?
- What tenant roles and access rights are required to create either resource?
