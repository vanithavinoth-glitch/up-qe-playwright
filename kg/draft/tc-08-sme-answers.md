# TC-08: SME answers (dispatch type and event scope)

**Status:** SME responses recorded as received. Not yet applied to a TC-08 plan, because no TC-08 file exists in `kg/draft/` yet. These answers are SME statements, not verified in the application or the docs.

**Check IDs:** C1 and B1 below are TC-08's own check IDs. They are not the same as C1 and B1 in `tc-01-automation-plan.md`.

## Answers

| # | Question | SME answer | Effect on the test |
|---|---|---|---|
| 1 | Is the scope rule "immutable once Published" or "immutable once the Draft is created"? Current behavior: scope is editable on a saved Draft, not on a Published event. | **Immutable once Published.** In Draft the user can change the dispatch type. | The current behavior (editable in Draft, locked when Published) matches the expected rule. C1 should assert: change dispatch type on a Draft succeeds; change after Publish is not possible. |
| 2 | Is a Published event's scope fixed in the data, or only hidden in the UI? Can it change through an API, cancel-and-recreate, or a template? | **Fixed across all channels.** The user cannot change the dispatch type once the event is published. | Immutability can be claimed for the UI and API. The SME did not address cancel-and-recreate or templates explicitly. Recorded as UI/API evidence from the SME, not independently verified. |
| 3 | What is the program-level `target_dispatch`? Is it the "Dispatch type" in Program Details > Constraints > General? Valid values for a DLC program? | **Not a valid constraint for FlexPlus.** SME asks whether it is visible in the UI and wants a screenshot. SME's view: it should be **Granularity**, which is used for events scheduled through the legacy UI. | Do not use `target_dispatch` as a FlexPlus program constraint. Open: send the SME a screenshot of where the field appears, if it does. Treat it as likely Classic/legacy, which is out of scope. |
| 4 | How do we prove the event ignores the program-level value (B1)? | Possibly **Kunal** can answer. SME says there should be an **API that pulls the program configuration**. | B1 may reduce to a check that the field is absent or irrelevant in FlexPlus. If the program-config API exists, use it as the evidence. Otherwise record B1 as manual evidence. Open: confirm the endpoint with Kunal. |
| 5 | Does a GROUP event target all group members, or only members subscribed to the program? | **Only members of the group that are subscribed to the program.** | Expected targeted count for a group event = group members with an active subscription to the program, not total members. Matches the existing assumption in `tc-01-sme-questions.md` question 8. |
| 6 | Does the targeted count change if membership changes after Draft or Publish? | SME: **"I did not get this part."** No answer. | Open. Needs rewording (see below). Until answered, do not assert on count after a membership change. |
| 7 | When is "# Targeted resources" calculated, at Publish or at dispatch time? Can we assert the count right after Publish? | **Asynchronous.** It should be very quick, but wait. SME suggests **a couple of minutes**. | After Publish, poll for the count. Use a timeout of about 2 minutes, not an immediate assertion. Treat the SME's figure as a guideline and record the actual time observed. |

## Open items

1. **Question 6 needs rewording.** Suggested text: "A group has 2 subscribed members when the event is saved as Draft. Before Publish, we add a third subscribed member to the group. After Publish, is # Targeted resources 2 or 3? If we add a member after Publish, does the count change?"
2. **Screenshot for question 3.** Provide a screenshot of the program Constraints > General panel to the SME, or confirm that no such field exists in FlexPlus.
3. **Program-configuration API.** Ask Kunal for the endpoint that returns program configuration, to support B1.
4. **Cancel-and-recreate and templates.** Not covered by the SME's answer to question 2. Ask only if the test needs it.
5. **Timing.** "A couple of minutes" is the SME's estimate. Confirm in the first run and record the observed delay.

## Links

- Related journey: [EVT-01](journeys/evt-01-standard-dr.md) (dispatch types PROGRAM, RESOURCE, GROUP).
- Related gap: "Subscription requirements by dispatch target" in [gaps.md](gaps.md). Answer 5 supports the GROUP case only. It does not settle PROGRAM or RESOURCE.
