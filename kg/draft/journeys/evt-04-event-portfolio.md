# EVT-04: Schedule a portfolio of events

**Status:** proposed. **Variant:** FlexPlus UI; standard events only; up to 20 events, each from a unique program and using a FlexPlus-created event template. Reuses S-03 and S-04 where the configured target requires them.

## Ordered steps

1. Select up to 20 unique programs and assign a FlexPlus-created event template to each.
2. Configure allowed event times, validate, and resolve validation errors.
3. Publish the events and click Done. Portfolio members appear together with identical highlighting in Events.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Select programs | Programs exist and are enabled; no more than one event per program. | [portfolio.dita](../../../documentation/src/xmlsrc/events/portfolio.dita), “You can bundle up to 20 events, each from a unique program, in a portfolio.”; stated; high |
| Template-based portfolio | Each selected program has a FlexPlus-created template. | portfolio.dita, “create event templates in the FlexPlus UI for each program”; stated; high |
| Targeting | Program resources/subscriptions as required by the chosen dispatch configuration. | schedule_fp.dita target instructions; implied; medium, conditional |

**API operation:** None documented for portfolio creation.

**Outcome check:** The source says successful publication creates the events and portfolio members appear with identical highlighting. Per-event failure detail and delayed visibility are not fully established.

## Flow

```mermaid
flowchart TD
  P[S-03: up to 20 unique programs/events] --> T[Assign FlexPlus template per program]
  S[S-04: subscriptions where target requires] --> T
  T --> C[Configure and validate]
  C --> U[Publish events and click Done]
  U --> V[Portfolio members highlighted together in Events]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| schedule-event-portfolio | Schedule up to 20 standard events, each from a unique program. | “You can bundle up to 20 events, each from a unique program”; portfolio.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES program/template | Each selected program needs a FlexPlus-created template. | “create event templates in the FlexPlus UI for each program”; portfolio.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| check-portfolio-created | Successful publication is visible by identical portfolio highlighting in Events. | “Members of a portfolio appear with the identical highlight.”; portfolio.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- What stage should each published event reach, and how are partial validation/publish failures reported?
- What happens when one program/template is invalid or a resource is ineligible?
- Is the 20-program limit per operation, per user, or another scope?
