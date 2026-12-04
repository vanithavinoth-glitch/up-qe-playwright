# S-08: Bulk CSV upload (Flex-standard CSV)

**Status:** proposed. **Added in stage 7a (2026-12-03)** as the next free S- number (S-07 is FlexSaver enrollment); no ID was renumbered. **Confidence:** low (8 inferred edges). **Variants:** FlexPlus UI (Reports > CSV) and REST API (legacy `customer_data`). The classic UI upload is excluded (see Classic exclusions below). Source folder: `uploading/`, 18 of 18 topics extracted.

**Why this is a journey (evidence bar).** More than two linked topics, each step cites a file: [_index](../../../documentation/src/xmlsrc/uploading/_index.dita) (upload procedures), [std_csvformat](../../../documentation/src/xmlsrc/uploading/std_csvformat.dita) (format rules, record order), [recordtype_csv](../../../documentation/src/xmlsrc/uploading/recordtype_csv.dita) (type codes), twelve per-record-type topics, and [uploadcsv_errormsg](../../../documentation/src/xmlsrc/uploading/uploadcsv_errormsg.dita) (errors). It is a shared sub-journey for loading data in bulk; it is not an end-to-end path to a dispatched event.

## Needs SME attention (riskiest first)

1. **Who may upload is stated three ways.** FlexPlus section (conref): "Users with any role can perform add, update, and delete (when applicable) operations on Flex resources" ([_index](../../../documentation/src/xmlsrc/uploading/_index.dita)); classic: Flex Administrator or Participant and Device Manager role; Trane onboarding says to log on "as an application administrator" ([SET-02](set-02-onboard-device.md)). Not reconciled. Per-record-type topics say "not documented".
2. **Version header.** `version:v3,,` (std_csvformat) vs `version:v3,,,` (sample_csv, uploadcsv_errormsg) vs none (most per-record topics) vs ten-column form (devices_csv). The error topic says a missing header causes an ingestion abort; whether it is required in practice is unresolved.
3. **Record-type codes collide.** Contacts and Resource Subscriptions both listed as `C`; Participant Accounts and Customer Move-Outs both `A`; `E`, `RT`, `CT_2` used but not listed. See [gaps.md](../gaps.md).
4. **Ordering beyond account, service point, device is not documented.** Only that order, plus "contacts at any time" and "parent accounts at any time", is stated. Where subscriptions, contract commitments, contract contacts, move-outs, transfers, historical events and EP records fit is not stated; edges for those are `implied` low or absent.
5. **Upload UI path is documented once** ([_index](../../../documentation/src/xmlsrc/uploading/_index.dita)). Every per-record-type topic records "UI path: not documented in this topic". Whether the sample download path (Resources > Accounts > Manage) exists in FlexPlus is not documented.

## Ordered steps

1. **Prepare the file.** First row version header; commas or pipes (not both); UTF-8; 10 MB maximum; a header row before each group; records grouped by record type and action. Evidence: [std_csvformat](../../../documentation/src/xmlsrc/uploading/std_csvformat.dita), "The first row of the file must contain metadata that identifies the CSV version using this flag: version:v3,,". Check: none documented.
2. **Choose the record type code** per group of rows. Evidence: [recordtype_csv](../../../documentation/src/xmlsrc/uploading/recordtype_csv.dita), "Select this record type only when your database does not include contract identifiers." (alternate `_2` types). Legacy `CC` and `P` are "valid only for legacy Flex installations".
3. **Optional: use the sample file** as a header reference ([sample_csv](../../../documentation/src/xmlsrc/uploading/sample_csv.dita): "This sample is provided for illustration only."). Time zones must be copied from [csv_timezones](../../../documentation/src/xmlsrc/uploading/csv_timezones.dita) ("copy the entire entry, including the sample location").
4. **Build rows in the order the sources state.** Table below. Each row's prerequisites are those stated in the named topic.
5. **Upload.** FlexPlus UI: log on, go to Reports > CSV, drag and drop or click the arrow button ([_index](../../../documentation/src/xmlsrc/uploading/_index.dita)). REST API: `POST https://<Flex_UI_FQDN>/api/v1/customer_data/accounts/csv` as multipart/form-data, with the Flex webservices user role. A ZIP may hold several CSV files within the 10 MB limit.
6. **Check the result.** "Flex acknowledges the completed upload on the page, whether the upload was successful or not." plus a CSV Upload Result email to the uploading user ([_index](../../../documentation/src/xmlsrc/uploading/_index.dita)); not tagged FlexPlus or classic. Then read the error table ([uploadcsv_errormsg](../../../documentation/src/xmlsrc/uploading/uploadcsv_errormsg.dita)); one documented trigger is an ingestion abort when the error count is "more than the threshold: 30% of total records".

### Record types and what each topic states (UI and API paths kept separate)

| Record (type code) | Topic | Stated prerequisite or order | Parallel API resource (name only) |
|---|---|---|---|
| Participant account (`A`) | partacct_csv | "When setting up a new participant, create this record first." Parent row before child rows in one file. | API accounts (S-01), not linked |
| Service point (`S`) | sp_csv | Account first (std_csvformat). Time zone required if Flex has multiple time zones. | not linked |
| Device (`D` / `D_2`) | devices_csv | Service point first. Account must already exist. | API devices (SET-02), not linked |
| Contact (`C`) | contacts_csv | "can be added at any time" | `api-fam-contacts` (implied, low) |
| Contact unlink (`C`, action unlink) | contunlink_csv | Contact must exist; group unlinks separately. | not linked |
| Account move (`A`, action move) | partacctmove_csv | New parent account must exist (extractor precondition); move date today or later. | not linked |
| Resource transfer (`RT`) | res_transfer | Service points and devices only. | not linked |
| Resource subscription (`CT`; `CT_2` edit/del only) | ressub_csv | Resource and program exist; see [S-04](s-04-subscribe-resources.md) CSV variant. | API subscriptions (S-04), not linked |
| Contract commitment (`CT_CC` / `CT_CC_2`) | contrcommit_csv | Program Resource Capacity Option = Commitment-Based Shed. | `api-fam-contract-commitments` (implied, low) |
| Contract contact (`CT_CO` / `CT_CO_2`) | contrcont_csv | Existing email or username; edit not supported. | not linked |
| Historical event (`E`) | past_event | Program exists; group IDs when dispatch_granularity is group. | not linked (EVT-05/06 not mentioned) |
| Event participant (`EP`) | event_participation | Resources exist; DR Management dashboard event scheduling (FlexPlus) named. | EVT-01 (implied, low) |

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Service point rows | Accounts added first | std_csvformat, "You must add an account before you can add a service point."; stated; high |
| Device rows | Service points added first | std_csvformat, "Likewise, you must add a service point before you can add devices."; stated; high |
| REST API upload | Flex webservices user role | _index, "The user accessing the API must have the Flex webservices user role"; stated; high |
| Any upload | File within 10 MB | _index, "Make sure you have checked that no upload file exceeds the 10 MB maximum size."; stated; medium (format conformance is not quoted) |
| Contract commitments | Commitment-Based Shed option | contrcommit_csv, "The contract commitments upload takes effect only if the resource capacity option is set to Commitment-Based Shed."; stated; high |

## Flow

```mermaid
flowchart TD
  F[Prepare file: version header, delimiter, UTF-8, 10 MB] --> T[Choose record type codes]
  T --> A[A: accounts] --> SP[S: service points] --> D[D / D_2: devices]
  T -.any time.-> C[C: contacts]
  D --> CT[CT: subscriptions - order not stated]
  CT -.implied.-> CC[CT_CC: commitments]
  F --> UI[FlexPlus UI: Reports > CSV]
  F --> API[REST API customer_data]
  UI --> R[Upload acknowledged + result email]
  API --> R2[Result: not documented]
  R --> E[Error table]
```

## Classic exclusions

The classic upload (Resources > Manage > Import from CSV; roles Flex Administrator or Participant and Device Manager) is documented in [_index](../../../documentation/src/xmlsrc/uploading/_index.dita) and extracted as `upload-csv-classic-ui` with `variants.ui = classic`. It is excluded from this journey and listed in the catalog under Classic UI Exclusions.

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| csv-upload-flexplus-ui | FlexPlus users upload CSV files at Reports > CSV by drag and drop or the arrow button. | "Drag and drop the CSV file that you want to upload onto the page."; uploading/_index.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| csv-upload-rest-api | A legacy REST endpoint uploads CSV files. | `https://<Flex_UI_FQDN>/api/v1/customer_data/accounts/csv`; uploading/_index.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | Not checked against flex_apis.yaml. |
| REQUIRES csv-upload-rest-api -> csv-webservices-role | The API needs the Flex webservices user role. | "must have the Flex webservices user role"; uploading/_index.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES csv-upload-service-points -> csv-upload-accounts | Add accounts before service points. | "You must add an account before you can add a service point."; uploading/std_csvformat.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES csv-upload-devices -> csv-upload-service-points | Add service points before devices. | "Likewise, you must add a service point before you can add devices."; uploading/std_csvformat.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES csv-upload-contract-commitments -> csv-commitment-based-shed-option | Commitments take effect only with Commitment-Based Shed. | "takes effect only if the resource capacity option is set to Commitment-Based Shed."; uploading/contrcommit_csv.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES csv-upload-contract-commitments -> S-04 | A subscription is assumed to exist first. | "Must be later than or the same as the program subscription date."; uploading/contrcommit_csv.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | Topic does not state the order. |
| REQUIRES csv-upload-contract-contacts -> csv-upload-contacts | Contract contacts need an existing contact. | "must match an existing email address at either the parent account or the subscribed account level"; uploading/contrcont_csv.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | Contact need not come from CSV. |
| csv-upload-flexplus-ui VERIFIED_BY check-csv-upload-acknowledged | The page acknowledges completion, success or not. | "Flex acknowledges the completed upload on the page, whether the upload was successful or not."; uploading/_index.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | Not tagged by UI variant. |
| RELATED_TO csv-upload-event-participants -> EVT-01 | EP rows relate to FlexPlus event scheduling on the DR Management dashboard. | "event scheduling workflow on the DR Management dashboard in the FlexPlus UI."; uploading/event_participation.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | |
| RELATED_TO S-08 -> S-01 / SET-02 / S-04 | CSV upload parallels the UI/API setup journeys. | quotes as in graph.json; uploading/std_csvformat.dita, devices_csv.dita, ressub_csv.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | |

The remaining nodes (record-type tasks, `csv-prepare-standard-file`, `csv-choose-record-type`, `csv-download-sample`, `csv-resolve-upload-errors`) and their `PART_OF` edges are in [graph.json](../graph.json) with evidence; `PART_OF` here is this catalog's grouping (basis implied, medium).

## Post-stage-8 step 1 (2026-12-04): legacy customer_data REST page (REST path only; steps above unchanged)

Source: [customer_data.md](../../../documentation/src/docs/apis/customer_data.md); node `api-customer-data-accounts-csv` (evidence added); tasks in the extraction: register accounts, register devices, update assets, all `POST https://<fqdn>/api/v1/customer_data/accounts/csv`.

- **Record types documented:** only `A` (accounts) and `D` (devices). The intro says the API adds, deletes or updates accounts, service points and devices, but no service point record type or column table is documented; contacts, subscriptions and the other types in the table above are not documented on this page.
- **One path for both:** devices are sent to the `.../accounts/csv` path; the `type` column is the only indicator given.
- **Status codes:** HTTP success and failure codes are not documented (only JSON bodies: `job_id`/`status` on success; `status`/`message` on failure). Whether `job_id` can be used to check progress is not documented. The failure text mentions an "error" key that the example does not show.
- **Differences vs the DITA topic ([_index.dita](../../../documentation/src/xmlsrc/uploading/_index.dita)):** the DITA curl example adds `--form username=aggregator-user`; this page's accounts sample uses only `-F 'file=@<path/to/file>'`, names the parameter `file` (accounts) and `@file` (devices), and shows `[username:password]` in the devices sample. The Markdown page says to begin the file with `version:v3,,,` for accounts, but its device sample omits that line (required for device files: not documented), adding to the version-header variants above. The device table lists `nic_mac_address` while an unlabelled sample uses `serial_id` (same pattern as the Enphase question under SET-02). Not resolved.
- Legacy status: DITA marks the API as legacy, "use not recommended"; the page points to the v3 accounts, service points and devices APIs as alternatives. Those legacy APIs are separate graph nodes (`api-legacy-v3-accounts`, `api-legacy-v3-service-points`, `api-legacy-v3-devices`) and are not linked as replacements. See SME-110.

## Conflicts and open questions

Conflicts are kept, not resolved; full list in [gaps.md](../gaps.md) (stage 7a rows).

- Version header variants; required or not.
- Record-type code collisions and unlisted codes (`E`, `RT`, `CT_2`).
- `event_participation`: `EP` in text and example, `E` in the table.
- Who may upload: any role vs administrator roles.
- Open: Is the account-service point-device order complete for subscriptions, commitments, contract contacts, events? Which record types does the FlexPlus Upload CSV page accept? Is the REST API upload still supported next to the `/api/configuration/v1` APIs? What is the result channel for an API upload?
