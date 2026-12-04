# CL-EVT-04: Create, edit or delete a messaging template on the Messaging tab in the classic UI

| Field | Value |
|---|---|
| ID | CL-EVT-04 |
| Status | proposed |
| FlexPlus counterpart | None found. The suggested neighbour [EVT-04](../../journeys/evt-04-event-portfolio.md) is "Schedule a portfolio of events"; it has no messaging-template content and is not equivalent. Counterpart: not documented (CLQ-601). |
| Variant | Classic Flex UI (UI only; no API named in the source) |
| Confidence | Medium. Three procedures with short step lists; only some steps carry a verbatim quote in the extraction (the rest are extraction paraphrases and are marked) |

## Purpose

The Messaging tab holds the messaging templates (email, SMS, voice) that classic Flex uses for event notifications. The source documents three procedures: create, edit and delete a template. Source: [messaging_tab](../../../extracted/src/xmlsrc/events/event_config/messaging_tab.dita.json). Templates are used by event scheduling ([CL-EVT-01](cl-evt-01-create-schedule-event.md)) and by ad hoc notifications ([CL-EVT-02](cl-evt-02-ad-hoc-event.md)); CL-EVT-02 says edited ad hoc templates appear under the Messaging tab. The exact point in scheduling where a template is chosen is not documented in this source.

## Preconditions

- Create: none stated (the extraction lists none). Role or permission needed to open the Messaging tab: not documented.
- Edit: the template exists (implied, medium). Quote: «Click the reason type next to the template.» — messaging_tab.
- Delete: another template of the same reason type exists (stated, high). Quote: «Flex prevents you from deleting a template if no other templates of the same reason type exist» — messaging_tab.
- Template fields (messaging-template entity): Reason type (required: yes), Template name (not required), Email subject/body, SMS content, Voice script, Notification clips (all not required).

## Ordered steps — create (UI path: Messaging > Templates > Add Template)

| # | Step | Source and quote |
|---|---|---|
| 1 | Click Add Template | Extraction step list; no verbatim quote available |
| 2 | Select a reason type and Save | Extraction step list; no verbatim quote available |
| 3 | Edit the email, SMS and voice sections | Extraction step list; no verbatim quote available |
| 4 | Save | «Click Save.» |

The source lists two Save actions (steps 2 and 4). Whether the first Save already creates the template and the second saves the edits: not documented.

## Ordered steps — edit (UI path: Messaging > Templates > Reason Type > Edit Messaging Template)

| # | Step | Source and quote |
|---|---|---|
| 1 | Open the template by clicking its reason type | «Click the reason type next to the template.» |
| 2 | Modify the template name or the message content and settings | Extraction step list; no verbatim quote available |
| 3 | Save | «After making all the modifications, click Save.» |

## Ordered steps — delete (UI path: Messaging > Templates > Delete)

| # | Step | Source and quote |
|---|---|---|
| 1 | Click Delete beside the template | «click Delete next to the template, and then click OK.» |
| 2 | Confirm with OK | same quote |

## Outcomes and checks

- Create: the template is saved and available for its reason type. Quote: «Click Save.» (the outcome wording is the extraction's summary).
- Edit: the edited template is saved. Quote: «After making all the modifications, click Save.»
- Delete: the template is removed only if deletion is permitted (see constraints).
- How a user confirms a template is used by a later event or notification: not documented.

## Constraints

- Reason type is fixed after creation. Quote: «You cannot change the reason type.» — messaging_tab.
- Templates are listed alphabetically by reason type and cannot be sorted. This is an extraction summary; a verbatim quote is not available in the extraction.
- SMS and voice content are used only when the matching notification options are enabled (extraction summary; no quote). Which options and where they are enabled: not documented.
- Deletion is blocked when no other template of that reason type exists. Quote: «Flex prevents you from deleting a template if no other templates of the same reason type exist».
- Deleting default templates is discouraged. Quote: «It's recommended that you don't delete any default templates.»
- Available notification clips depend on method and event type; Resources Table clips are available for email but not SMS. Quote: «The clips drop-down list changes depending on your chosen notification method and the event type»

## API / CSV parallels

None named.

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic | FlexPlus |
|---|---|---|
| Messaging templates | Managed on the Messaging tab (create, edit, delete) | No matching procedure found in the FlexPlus journey pages; not documented |
| Reason types and clips | Reason type fixed at creation; clips vary by method and event type | Not documented |

## Conflicts

None stated in the source. The suggested FlexPlus counterpart EVT-04 does not match this topic (CLQ-601).

## Open questions

CLQ-601 to CLQ-605 in [gaps-section-6.md](../gaps-section-6.md): FlexPlus counterpart; meaning of the two Save actions on create; list of reason types and which are defaults; permissions for the Messaging tab; whether a template in use by a scheduled event can be deleted or edited.
