# S-03: Create a program

**Status:** proposed. **Variants:** FlexPlus UI and REST API. Program type is a configuration branch; the examples in the catalog are not an exhaustive supported-type list.

## Stage 1 context (2026-11-27) — evidence added, steps unchanged

- [avail_prog.dita](../../../documentation/src/xmlsrc/prog/avail_prog.dita) ([extracted](../../extracted/src/xmlsrc/prog/avail_prog.dita.json)) documents 12 program types (BDR, Critical Peak Pricing, Direct Load Control, Coincident Peak, Peak Day Rebate, Peak Day Rebate & BDR, Time of Use, Time of Use & Peak Day Rebate, Gas Demand Response, Aggregate Bidding Capacity, Direct Marketing - Renewables, Aggregate Flexible Capacity). **Caution:** the topic describes the names "as they appear in the Flex UI" without distinguishing FlexPlus from classic; its extraction is tagged `ui = unknown`. Do not treat this list as FlexPlus-specific. A thirteenth type ("VPP - Aggregate Committed Capacity - Energy Storage") is commented out in the DITA source, so the list's currency is also uncertain.
- [prog/_index.dita](../../../documentation/src/xmlsrc/prog/_index.dita) ([extracted](../../extracted/src/xmlsrc/prog/_index.dita.json)) states that both the FlexPlus UI and the classic Flex UI can create programs, but "You can assign market products to a program only by using the FlexPlus UI." Market-product assignment is therefore a FlexPlus-only aspect of program setup; no step is added because no FlexPlus procedure for it is in the reviewed sources.
- Neither topic adds or changes a step, prerequisite, or API operation for S-03; the ordered steps and review table below are unchanged.

## Ordered steps

1. Choose one path: create a program in FlexPlus (`Programs > List > Add Program`) or call `POST /api/configuration/v1/programs`.
2. For the UI path, enter Identifier, Name, and Program Type, then submit. Choose a type based on the intended workflow; available options and consequences depend on configuration.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Create program | No documented prerequisite in the cited creation procedure. | [create_prog_fp.dita](../../../documentation/src/xmlsrc/prog/flexplus/create_prog_fp.dita), required fields include Identifier, Name, Program Type; stated; high |
| API alternative | API request schema is only partially examined here. | [flex_apis.yaml](../../../documentation/src/api-ref/specification/flex_apis.yaml), `POST /api/configuration/v1/programs`; route documented; exact journey preconditions not established |

**API operation:** `POST /api/configuration/v1/programs`.

**Other program API operations (stage 5 redo, mapped by resource name, medium):** `PATCH /api/configuration/v1/programs/{program_uid}/enable`, `PATCH .../{program_uid}/disable`, `PATCH /api/configuration/v1/programs/{program_id}`, `POST /api/configuration/v1/programs/search`. Documented conflicts (see gaps.md): enable and disable are PATCH in the request line but their examples show GET, and the path parameter is `{program_uid}` on some pages and `{program_id}` on others. No UI step is tied to these operations; no step or prerequisite change.

**Outcome check:** The API documents a successful response. The cited UI creation topic provides the form submission procedure but no distinct post-create assertion; flag UI verification as undocumented.

## Flow

```mermaid
flowchart TD
  A[Choose program type] --> B[Create in FlexPlus UI]
  A --> C[Create through REST API]
  B --> D[Program available for downstream setup]
  C --> D
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| create-program-ui | UI creation requires Identifier, Name, and Program Type. | “Program Type selector, choose a program type.”; create_prog_fp.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| create-program-api | Program creation route is documented. | “Create a new program”; flex_apis.yaml | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| USES_API create-program-api -> api-programs-create | API path maps to the programs create operation. | `POST /api/configuration/v1/programs`; flex_apis.yaml | stated | high | [ ] approve [ ] reject [ ] needs-info | |

## Post-stage-8 step 1 (2026-12-04): legacy v3 programs API (pointer; steps unchanged)

[programs-v3.md](../../../documentation/src/docs/apis/programs-v3.md) documents `POST /api/v3/programs` (required: `id`, `type`, `name`, `program_type`; success 201) plus view, search and per-program accounts/service points/devices. Node `api-legacy-v3-programs` (RELATED_TO S-03, implied, low). It is kept separate from `POST /api/configuration/v1/programs`, which also has `time_zone` and marks Accept/Content-Type required; the relationship and sunset status of v3 are not documented. See [gaps.md](../gaps.md) (legacy v3 row).

## Open questions

- Does the 12-type list in `avail_prog.dita` apply to the FlexPlus UI's Program Type selector as-is (the topic says "in the Flex UI" generically; `ui = unknown`)? Is the list current, given one type is commented out in the source?
- How are market products assigned to a program in the FlexPlus UI (stated as FlexPlus-only, but no procedure was found in the reviewed sources)?
- Which program types are enabled in this tenant, and what are the required type-specific settings?
- Is a newly created program enabled by default, or must it be explicitly enabled?
- What role is required, and how should UI creation be verified?
