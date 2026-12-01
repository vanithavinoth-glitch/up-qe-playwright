# Entity memory: Schedule Standard Event wizard controls (observed 2026-12-01, see lessons.md L1-L7)

Verified by live probes on qe-test (program time zone Pacific, label PST in the corner).
- **Wizard steps:** Event Type, Event Time, Resources, Control Strategy, Notifications, Summary. Next is `data-testid="next-button"` (arrow icon, no text).
- **Event Time step:** table Event start / Event end / Duration (default 1 h). Start and end each have a date link and a time text. The end does not follow the start.
- **Date:** `app-date-picker .link` (nth(0) start, nth(1) end) opens a `bs-datepicker-container` calendar with month/year buttons and "‹" / "›" arrows; day cells are `td[role=gridcell] span`, other-month days have class `is-other-month`.
- **Time:** `app-time-picker .time-text` opens a `.timePickerPopover` with textboxes "hours" and "minutes" and an AM/PM button that toggles. Close it by clicking the dialog title "Schedule Standard Event".
- **Leaving Event Time** shows "Create Draft Event?" (Yes creates the draft and runs server validation, e.g. the 15-minute gap and same-day rules; the event gets an id). "No" closes the whole wizard.
- **Validation errors:** modal "Error - Event Time" with "Validation failed: ..." and OK/Back, or a red banner on the step; Next is then disabled.
- **Events list (DR Management > Events):** columns Event ID, Program, Created date, Event day, Time window, Status, Event type, Targeted resources, View reports, Action. Status Idle -> Pending -> Active -> Completed. The N icon (`i.fa-circle-n`) is in the row only near the notification time.
- **View filters:** "N selected programs" link (program chooser dialog) and a day range text (`.dayRange`) opening "Select range" (One Month / This Week / Last 3 Days / Today / Next 3 Days / Custom) with a "Set range" button.
