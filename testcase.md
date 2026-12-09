
# TC-17: Lifecycle notification trigger mapping

**Status:** Draft for SME review; not approved or executed.
**Priority:** P1. **Area:** Notifications & Opt-out. **Program:** DLC.
**Scheduling:** Wizard and Template. **Requested interfaces:** FlexPlus and DROMS (Classic).
**Device:** Any eligible test device; no real connector dispatch. **Audience:** All eligible event participants.

## 1. Objective and acceptance rule

Verify that each qualifying lifecycle occurrence produces its corresponding notification only when that notification was enabled in the published event's scheduling configuration. Enabling one notification must not enable another.

For an eligible recipient and a qualifying occurrence:

`expected notification = corresponding scheduling flag is enabled`

This rule assumes valid recipients, channel configuration, templates, and lifecycle preconditions. A failed delivery is not evidence that a notification was never produced. A disabled flag must suppress creation, not merely result in a failed delivery.

Test hypothesis: the published event preserves independent notification settings and the notification producer checks the matching setting for each occurrence. The cheapest discriminating check is to schedule an all-disabled event and a one-enabled event, exercise the same qualifying occurrence, and compare their event-correlated notification records.

## 2. Important source limitations

1. **Notification versus start is unresolved.** FlexPlus lists Event Notification but no separate Event Started toggle. The template reference calls `event_started` the primary pre-event notification. Classic scheduling also describes a notification at actual event start. Do not assume that `notification` and `start` are independent flags or that `event_started` proves an ACTIVE transition notification. Obtain the deployed UI/payload/reason mapping first.
2. **Reschedule has a precondition.** The template reference describes Event Rescheduled after the initial event-related notification has been sent. Core reschedule tests must establish that condition; all-disabled or reschedule-only events may not qualify.
3. **Cancel is not delete.** Lifecycle documentation distinguishes CANCELED after PENDING/ACTIVE from DELETED before any participant notifications or device signals. A delete-only path does not prove the cancellation mapping.
4. **Defaults differ.** FlexPlus documents all notifications disabled by default. Classic describes default sends for cancellation, rescheduling, and start. Set every flag explicitly rather than relying on common defaults.
5. **Timing is involved.** The mapping rule is not tied to a particular time of day, but notification, reminder, start, and end execution are time-driven. Deterministic execution requires an approved controllable clock/production-handler test hook, or bounded real-time scheduling.
6. The existing graph is proposed, not approved. These are targeted source findings, not a claim that the documentation or product behavior is complete. Classic is included here because TC-17 explicitly requests DROMS; this does not add a Classic variant to the journey catalog.

## 3. Mapping contract to confirm before implementation

The keys below are logical test labels, not documented API field names. Template type identifiers are documented, but their exact representation in the deployed report/message stream must be confirmed.

| Logical key | Qualifying occurrence | FlexPlus scheduling label | Documented template type | Expected when enabled / disabled |
|---|---|---|---|---|
| N | Published event reaches its configured initial notification time | Event Notification | `event_started` describes the primary pre-event message | Matching initial message / no initial message |
| R | Published event reaches its configured reminder time | Event Reminder | `event_reminder` | Matching reminder / no reminder |
| S | Event actually enters ACTIVE at its scheduled start | No independent toggle listed | `event_started` is ambiguous for this occurrence | BLOCKED until separate-start or alias behavior is confirmed |
| E | Event completes normally at its scheduled end | Event Ended | `event_ended` | Matching ended message / no ended message |
| C | Accepted cancellation of a qualifying PENDING/ACTIVE event | More Notifications > Event Canceled | `event_canceled` | Matching canceled message / no canceled message |
| Q | Accepted reschedule after initial notification was sent | More Notifications > Event Rescheduled | `event_rescheduled` | Matching rescheduled message / no rescheduled message |

If S is an alias for N, retain an actual-start observation to catch unintended duplicate messages, but do not fabricate a sixth independent switch. If S is independent, add its verified UI control, payload field, template type, and report reason to the adapter and execute S-ON/S-OFF below. In either case, record the SME-approved expected behavior.

## 4. Preconditions and fixture data

| Fixture | Required setup and evidence |
|---|---|
| Tenant/operator | Non-production tenant; permissions to schedule, edit/reschedule, cancel, and inspect reports; record UI/build and tenant time zone |
| DLC program | Enabled program; allowed event window/duration; rescheduling and cancellation supported |
| Resources | At least one eligible targeted device through valid account/service point/program subscriptions; no conflicting overlapping event |
| Contacts | Two independent eligible participant contacts on separate test accounts/resources; valid test inboxes, active required notification preferences, no opt-out or suppression |
| Channel | Email for the base matrix; repeat channel-specific mapping for SMS/voice where supported and observable; disable other channels in the base fixture |
| Messaging templates | One valid template per applicable reason; distinct subject/body marker such as `TC17_<run>_<reason>`; correct template type and enabled channel |
| Event templates | Separate FlexPlus and Classic templates; explicitly configured notification flags; do not reuse templates across interfaces |
| No connector dispatch | Provision eligible devices against an approved isolated connector stub/sandbox or supported dispatch suppression fixture; record zero real OEM calls |
| Observability | Event state/configuration readback plus notification-production records/outbox or equivalent approved audit, and test inbox capture; CSV/report as secondary evidence |
| Timing controls | Approved clock advancement that runs production lifecycle/notification handlers, or short valid real-time windows with bounded polling |

Scheduling with no devices is not a valid way to avoid dispatch: the docs state scheduling fails when no eligible devices are targeted. Do not replace the producer with a mock that emits the expected message; stub only external transport/connector boundaries. If dispatch suppression changes lifecycle behavior, use the connector stub instead.

Record these inputs per run:

```text
run_id, ui_variant, build, schedule_mode, tenant_timezone
program_id, event_id, template_id (when applicable)
target_resource_ids, eligible_recipient_ids, channel
scheduling_flags, selected_message_template_ids
notification_time, reminder_time, start_time, end_time
action_id_or_audit_reference, notification_job_reference
report_visibility_timeout, delivery_timeout, retry_horizon
```

Choose distinct times in the order `publish < notification < reminder < start < end`, with enough margin for the deployed scheduler and program constraints. These are test-fixture choices, not asserted product restrictions. For disabled notifications, keep an equivalent logical due-time checkpoint even if the UI hides the corresponding time field.

## 5. Scheduling procedures

### FlexPlus: Wizard

1. Open Dashboard > DR Management > Programs; select the DLC program and Schedule Event.
2. Select Continue without template > Standard; set valid future start/end times.
3. Continue and accept Create draft event? > Yes.
4. Select the isolated eligible resources and a valid DLC control strategy.
5. On Notifications, explicitly set every relevant toggle, including More Notifications. Disable unrelated opt-out/resource-change notifications.
6. Set enabled notification/reminder times and select the reason-specific message templates. Preview/record each selection.
7. Review Summary and Publish. Capture the event ID and persisted event configuration before any lifecycle occurrence.

### FlexPlus: Template

1. Create or select a FlexPlus-native template with the required flag vector, valid resources, control strategy, and reason-specific messaging templates.
2. Inspect Template Details to verify settings. Schedule from that template and adjust supported times as needed.
3. Review and publish; verify the resulting event's persisted flags, not just template settings. Do not assume all flags can be overridden during template scheduling.

### DROMS (Classic): separate adapter

1. Open Programs > selected program > Events > Schedule Event.
2. Select a Classic-native template, or Create New Event for the no-template path.
3. Set valid event times/resources/strategy. In Notifications, explicitly configure or suppress each applicable notification and select matching templates.
4. Complete the scheduling confirmation/dispatch workflow in the isolated fixture. Capture the event ID and persisted settings.
5. Resolve the initial-notification/start control mapping on this build before claiming parity with FlexPlus. Do not copy FlexPlus selectors or defaults.

## 6. Required data-driven cases

Execute each supported case for both scheduling modes and both requested interfaces. Use a fresh event for each row and lifecycle branch. `1` = enabled at scheduling; `0` = disabled. S remains conditional until the mapping contract is confirmed.

| Case | N | R | S | E | C | Q | Action/checkpoint | Required result |
|---|---|---|---|---|---|---|---|---|
| TC17-BASE | 0 | 0 | 0 | 0 | 0 | 0 | Initial due time, reminder checkpoint, actual start, normal end | No applicable notification; lifecycle handlers still execute |
| TC17-N-ON | 1 | 0 | 0 | 0 | 0 | 0 | Initial notification due, then reminder/start/end | Initial notification only; actual-start behavior per approved N/S contract |
| TC17-N-OFF | 0 | 1 | 0 | 1 | 0 | 0 | Initial checkpoint, reminder, normal end | No initial message; reminder and ended messages provide positive controls; reminder-without-N needs eligibility confirmation |
| TC17-R-ON | 1 | 1 | 0 | 0 | 0 | 0 | Initial notification, then reminder | One initial occurrence and one reminder occurrence; no end/cancel/reschedule message |
| TC17-R-OFF | 1 | 0 | 0 | 1 | 0 | 0 | Initial notification, reminder checkpoint, normal end | Initial and ended messages; no reminder |
| TC17-S-ON | 1 | 0 | 1 | 0 | 0 | 0 | Initial notification, then ACTIVE | Separate start message only if independent S is supported; otherwise mark not applicable with approved alias evidence |
| TC17-S-OFF | 1 | 0 | 0 | 1 | 0 | 0 | Initial notification, ACTIVE, normal end | No separate actual-start message if independent S exists; initial and end still work |
| TC17-E-ON | 1 | 0 | 0 | 1 | 0 | 0 | Normal completion | Ended message; not canceled or manually created post-event message |
| TC17-E-OFF | 1 | 1 | 0 | 0 | 0 | 0 | Normal completion | No ended message; initial/reminder positive controls |
| TC17-C-ON | 1 | 0 | 0 | 1 | 1 | 0 | Initial notification sent, then cancel in qualifying PENDING | Canceled message; no normal-ended message from the cancel action |
| TC17-C-OFF | 1 | 0 | 0 | 1 | 0 | 0 | Same qualifying cancellation | No canceled message despite E enabled; verify cancellation succeeded |
| TC17-Q-ON | 1 | 0 | 0 | 0 | 0 | 1 | Initial notification sent, then reschedule while eligible | Rescheduled message for the accepted change |
| TC17-Q-OFF | 1 | 1 | 0 | 1 | 0 | 0 | Same qualifying reschedule | No rescheduled message; other enabled reasons must not substitute |
| TC17-ALL-COMPLETE | 1 | 1 | 1 | 1 | 1 | 1 | Initial, reminder, actual start, normal completion | Applicable N/R/S/E messages; no C/Q without their action |
| TC17-ALL-CANCEL | 1 | 1 | 1 | 1 | 1 | 1 | Initial, reminder, actual start, cancel ACTIVE before end | Applicable prior messages plus C; no Q without reschedule; post-cancel suppression per section 7 |
| TC17-ALL-RESCHEDULE | 1 | 1 | 1 | 1 | 1 | 1 | Initial, accepted reschedule, revised reminder/start/end | Q plus applicable scheduled messages; no C; revised due jobs follow the approved reschedule contract |

For the all-enabled rows, enable all independently supported switches; never create a fictitious S field. Six logical reasons are tracked, but the actual number of independent switches is unresolved.

Additional required discrimination:

- Run C-ON and C-OFF in both PENDING and ACTIVE. Establish PENDING through the deployed state machine, not by assigning a state field.
- Run Q-ON and Q-OFF by changing the start time while eligible; change one accepted time field once. FlexPlus edits can take effect immediately before OK, so establish the observation baseline before touching any field and capture all accepted updates.
- For each independently supported reason, include a one-hot positive case with only that switch enabled where lifecycle eligibility permits. For C/Q, retain N as a documented prerequisite where needed; flag strict one-hot eligibility as unresolved rather than treating deletion/non-qualifying edits as successful negatives.
- Include the requested N/R/S/C subset, with E/Q disabled, on separate completion, cancellation, and reschedule branches. Expect only applicable enabled messages; S follows the approved mapping.

## 7. Lifecycle action steps and checkpoints

| Action | Steps | State/action evidence | Notification checks |
|---|---|---|---|
| Initial notification | Advance/run or await the initial notification due handler | Due job executed against the published event/config version | N according to flag; no premature R/E/C/Q; S per approved contract |
| Reminder | Advance/run or await reminder due handler | Due job executed; event not canceled/deleted | R according to flag; not another initial message |
| Start | Advance/run or await scheduled start | Event becomes ACTIVE through normal handlers | Independent S according to verified flag, or approved N alias/no-repeat behavior |
| End | Let an uncanceled event reach scheduled end | Event completes normally | E according to flag; distinguish `event_ended` from `event_post_notification` |
| Cancel | After initial notification, use deployed cancel action in PENDING/ACTIVE and confirm once | Accepted cancellation and CANCELED, not DELETED | C according to flag; no E merely because cancel terminates the event |
| Reschedule | After initial notification, FlexPlus Events > Action > Edit; change eligible start time once; review Notifications/Summary. Classic uses its verified event edit action | Accepted change; new times persisted; event still eligible | Q according to flag; templates/flags remain as scheduled |

Cancel action selectors/API and notification job-control hooks are not established by the examined sources. Implement them only from deployed UI/network/audit evidence; do not invent endpoints.

After cancel, advance through the original remaining due times and confirm no new reminder/start/normal-end messages for the canceled event, subject to an SME-approved late/in-flight message policy. Messages produced before cancellation are not post-cancel failures merely because transport delivers them later.

After reschedule, confirm the new timing configuration and inspect jobs at old and revised checkpoints. Whether initial notifications replay, which times move automatically, and how in-flight jobs are handled require an approved contract. Do not silently assume resend or no-resend.

Never try to complete and cancel the same event as one linear journey. Completion, cancellation, and rescheduling are separate branches with separate event IDs.

## 8. Assertions and asynchronous observation

For every row:

1. Assert scheduling succeeded, eligible targets exist, and persisted flags/templates match the intended vector before actions occur.
2. Snapshot notification records before the action or due job; collect only new records correlated to this event, recipient, channel, reason, and occurrence/audit reference.
3. Prove the qualifying occurrence actually happened through lifecycle/job/audit evidence. No notification without a qualifying occurrence is not a passing disabled-trigger test.
4. For an enabled reason, assert a matching notification was produced and reached the approved test transport/inbox within the configured limits. Confirm the marker/template and event identity; validate revised times for reschedule content where the template includes them.
5. For a disabled reason, assert zero matching produced records and zero matching captured deliveries after the handler has completed and the agreed processing/retry/visibility horizon has elapsed.
6. Assert no unexpected reason was produced by that occurrence. Other previously produced or independently due messages are not unexpected; isolate action windows or correlate records to jobs.
7. Refresh the event notification report and retain CSV evidence. FlexPlus supports the N report icon in DR Management > Events, and Reports > Events > Actions > Download CSV > Notifications.
8. Check both eligible recipients, not just the first inbox. Count logical notifications using the approved deduplication policy; transport retries and report rows per resource must not be counted as separate logical notifications by assumption.
9. Assert zero calls to real device/OEM connector endpoints throughout the run. Stub call counts may be nonzero if the production lifecycle requires connector interaction.

The documented report contains Resource Identifier, Event Identifier, Notification Method, Notification Reason, Status, Last Update, and Time Zone. Exact reason values, status meanings, report latency, and whether unsent/suppressed records appear are not documented here. Build a validated report normalizer; do not hardcode invented status enums.

An inbox-only zero assertion cannot prove no notification was produced. A report-only zero assertion is also insufficient unless completeness and visibility guarantees are confirmed. When producer evidence or bounded negative-observation guarantees are unavailable, report the disabled case as BLOCKED/INCONCLUSIVE, not PASS.

Exactly one logical notification per recipient/channel/occurrence is the proposed test oracle, pending confirmation of deduplication and resource/contact fan-out rules. Duplicate delivery checks require that approved contract; the trigger-gating verdict must still verify the correct reason and enabled setting.

## 9. Automation structure (framework-neutral)

```text
for each verified UI adapter and scheduling mode:
    for each applicable matrix case and required branch/state:
        provision isolated eligible fixture and unique message markers
        schedule through UI using explicit notification settings
        verify published configuration and save event_id
        for each checkpoint in that case's lifecycle plan:
            capture producer/report/transport baseline
            exercise production action or due handler
            confirm qualifying occurrence and its audit/job reference
            observe asynchronously within approved completion/visibility bounds
            assert matching enabled reasons and absence of disabled reasons
            retain state, configuration, message, and report evidence
        verify no real connector dispatch
        clean up without polluting the case's assertion window
```

Prefer condition-based polling over fixed sleeps. Do not use an undocumented notification-create API to satisfy the positive assertion; the event lifecycle must produce the message. API readback or fixture setup can complement UI scheduling once verified, but the documented event-create API fields alone do not establish the full trigger-toggle contract.

## 10. Pass/fail, evidence, and cleanup

**PASS:** All applicable supported matrix rows pass in both interfaces and both modes; enabled/disabled production is proven; all eligible recipients are checked; no real connector dispatch occurs. Resolved aliases are documented and covered without claiming independent switch coverage.

**FAIL:** Wrong flags persist; a qualifying enabled reason is missing with a healthy fixture; a disabled reason is produced; another reason is substituted; or real connector dispatch occurs.

**BLOCKED/INCONCLUSIVE:** Start mapping unresolved, qualifying lifecycle state cannot be reached, fixture/transport unhealthy, report/producer evidence insufficient, or timing/negative-observation bounds unavailable. Do not report full TC-17 coverage while required rows remain blocked.

Attach per case: run/build/UI/mode, event/program/resource/recipient IDs, scheduling summary/config snapshot, flag vector, accepted action and job references/times, before/after event state, producer records, raw CSV, inbox messages, connector audit, and assertion output. Redact participant details in shared artifacts.

After observation completes, cancel/delete remaining future test events using supported actions, remove run-specific templates/fixtures if permitted, and clear test captures. Tag cleanup actions separately so their notifications do not contaminate results.

## 11. SME decisions needed to finish the automation contract

1. Are initial notification and actual start distinct triggers in each deployed interface? What are the UI controls, persisted fields, template types, and emitted reason values?
2. Can reminder run when initial notification is disabled? Which state can such an event reach before actual start?
3. Does cancellation of an unnotified event delete it without a cancel message even when C is enabled? What establishes a qualifying cancellation with dispatch suppressed?
4. Is Q gated on a prior initial notification? Are pre-notification edits intentionally silent even with Q enabled?
5. What happens to old/new notification/reminder jobs and initial-notification replay after rescheduling?
6. Which producer/audit/report interfaces prove creation and suppression? What are report/delivery bounds, retry horizons, deduplication rules, and fan-out counts?
7. What supported mechanism drives time-based production handlers without real OEM dispatch? Is a supported clock/hook available, or should the suite use real-time windows?
8. Which channels are in scope for "All"? Confirm SMS/voice eligibility and evidence separately from the email base matrix.

## 12. Evidence sources

- [FlexPlus scheduling and default toggles](../../documentation/src/xmlsrc/events/standard_events/schedule_fp.dita#L150)
- [FlexPlus template configuration](../../documentation/src/xmlsrc/events/standard_events/flexplus_evnt_tmplts.dita#L100)
- [Messaging reason types, start ambiguity, and reschedule precondition](../../documentation/src/xmlsrc/events/event_config/_index.dita#L105)
- [Lifecycle stages: ACTIVE, CANCELED, DELETED](../../documentation/src/xmlsrc/_dita_resources/event_snippets.dita#L6)
- [Event edit restrictions and immediately applied changes](../../documentation/src/xmlsrc/events/standard_events/events_inv.dita#L93)
- [Notification report fields and CSV access](../../documentation/src/xmlsrc/measure_analyze/event_reports/event_notification.dita#L16)
- [Classic scheduling defaults and notification controls](../../documentation/src/xmlsrc/prog/droms/events/schedule.dita#L130)
- [Classic no-template notification controls](../../documentation/src/xmlsrc/prog/droms/events/schedule.dita#L284)
- [Template incompatibility across interfaces](../../documentation/src/xmlsrc/events/portfolio.dita#L38)
- [Contact notification preferences](../../documentation/src/xmlsrc/accounts/manage_contact.dita#L58)