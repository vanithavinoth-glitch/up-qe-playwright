# Classic gaps: section 6 (CL-EVT-04, CL-EVT-05)

All items are open questions or recorded conflicts; none is resolved.

| ID | Severity | Question / conflict | Evidence |
|---|---|---|---|
| CLQ-601 | Medium | What is the FlexPlus counterpart of the classic Messaging tab? The suggested EVT-04 is the portfolio journey and has no messaging content. | EVT-04 page header (FlexPlus journey page, not an extraction): «Schedule a portfolio of events» |
| CLQ-602 | Medium | On template creation, the source lists two Save actions (after choosing the reason type, and at the end). Does the first Save create the template? | messaging_tab extraction steps: «Select a reason type and Save» ... «Save» |
| CLQ-603 | Medium | Which reason types exist, which templates are defaults, and where is a template chosen during event scheduling or ad hoc notification? | «It's recommended that you don't delete any default templates.» |
| CLQ-604 | Low | Which role or permission is needed to open and change the Messaging tab? Not documented. | Extraction lists no preconditions for create |
| CLQ-605 | Medium | Can a template that a scheduled event or notification uses be edited or deleted? Only the "last template of the reason type" block is stated. | «Flex prevents you from deleting a template if no other templates of the same reason type exist» |
| CLQ-606 | High | What is the final dispatch or submit action? Steps end at Event Reason and no button is named. | Extraction open question; «You can click Reset at any point in this process until you dispatch the event» |
| CLQ-607 | Medium | Conflict: shortdesc names one program type; Storage Control is also described for two VPP storage programs; one VPP program does not show the field. Which programs are supported? | «the VPP - Direct Marketing - Renewables program doesn't present this field» |
| CLQ-608 | Low | Conflict: the Notifications step says four configurable notifications; step 5 names two (notification and reminder). | Extraction open question on the Notifications step |
| CLQ-609 | Low | Conflict: two default statements for the Power field (total calculated power; power in the event template). Which applies? | Extraction open question on the Power bullet |
| CLQ-610 | High | Classic events and market products: the source says not to use the classic UI for market product operations. What happens to events scheduled here when market products are in use? | «Don't use the classic Flex UI for any market product operations, such as updating or deleting events that depend on market products.» |
| CLQ-611 | Medium | Which FlexPlus journey is the counterpart of CL-EVT-05? Not compared in this pass. | Not documented |
| CLQ-612 | Low | The source reuses one id on several list items (flex-event-2a), so step identity is ambiguous. Does the step order still hold? | Extraction open question on duplicate ids |
| CLQ-613 | Medium | Is CL-EVT-05 a variant of CL-EVT-01 (storage programs) or a separate procedure? CL-EVT-01 was not read in this pass. | Not documented |
| CLQ-614 | Medium | What are the steps to reschedule a classic event? Only a constraint on Storage Control mode changes is given. | «You cannot change a preconfigured target power setting to the Fully charge or Fully discharge mode while rescheduling an event.» |
