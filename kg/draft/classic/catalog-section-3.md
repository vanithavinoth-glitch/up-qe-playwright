# Classic catalog, section 3 (event scheduling and ad hoc notification)

| ID | Title | FlexPlus counterpart | Confidence | Sources |
|---|---|---|---|---|
| [CL-EVT-01](journeys/cl-evt-01-create-schedule-event.md) | Schedule an event (with or without a template) and view the Events tab in the classic UI | [EVT-01](../journeys/evt-01-standard-dr.md) | Medium (step lists are summaries; field-level screens not in the extractions) | `kg/extracted/src/xmlsrc/prog/droms/events/events_droms.dita.json`; `kg/extracted/src/xmlsrc/prog/droms/events/schedule.dita.json` |
| [CL-EVT-02](journeys/cl-evt-02-ad-hoc-event.md) | Schedule, reschedule or delete an ad hoc notification for an event | None found (nearest EVT-05, not equivalent) | High for create steps; Low for reschedule/delete | `kg/extracted/src/xmlsrc/prog/droms/events/adhoc.dita.json` |

## Not made into journeys

- An "ad hoc event" (an event created outside the normal schedule): the source documents only an ad hoc notification (CLQ-307).
- `prog/droms/events/_index`: an index topic with no tasks.
