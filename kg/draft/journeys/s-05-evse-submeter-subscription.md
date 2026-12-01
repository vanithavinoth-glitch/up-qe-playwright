# S-05: Subscribe an EVSE and its auto-created submeter to a program (M&V architecture)

**Status:** proposed (new shared sub-journey, stage 2d, 2026-12-01). **Variant:** device-level subscription for EVSE models that auto-create a `<ID>_SubMeter`; documented for **JET Charge** and **Wallbox V1G**. The subscription mechanism (FlexPlus UI path or API call) is **not documented** in the source topics — only the high-level sequence is. Follows [SET-02](set-02-onboard-device.md) (device onboarded) and [S-03](s-03-create-program.md) (program exists); feeds [MM-02](mm-02-baseline-mnv.md) (M&V reports).

**Why a shared sub-journey and not a SET-02 footnote.** The sequence is documented in two linked topics for JET Charge ([esse.dita](../../../documentation/src/xmlsrc/devices/jetcharge/esse.dita) and the smart-meter section of [onboarding.dita](../../../documentation/src/xmlsrc/devices/jetcharge/onboarding.dita)) and repeated verbatim for Wallbox ([onboarding.dita](../../../documentation/src/xmlsrc/devices/wallbox/onboarding.dita), smart-meter section), with program-architecture context in [wallbox/_index.dita](../../../documentation/src/xmlsrc/devices/wallbox/_index.dita). It spans subscription (S-04 territory) and M&V (MM-02), is shared across at least two vendors, and each step cites a file — meeting the two-linked-topics evidence bar. It is **not** a journey of its own: no end-to-end path is documented, and no UI/API procedure for the subscription step exists in these topics.

## Needs SME attention

- **Primary-subscription conflict (recorded, not resolved):** [jetcharge/esse.dita](../../../documentation/src/xmlsrc/devices/jetcharge/esse.dita) says after step 3 "the submeter device gets subscribed to DR program directly with primary subscription" (EVSE secondary), while [jetcharge/onboarding.dita](../../../documentation/src/xmlsrc/devices/jetcharge/onboarding.dita) step 1 subscribes the JET Charge device "directly with primary subscription" and [wallbox/_index.dita](../../../documentation/src/xmlsrc/devices/wallbox/_index.dita) requires "a Wallbox charger be subscribed to a Flex program directly, with a primary subscription" (secondary "may cause inaccurate M&V reports"). Which device holds the primary subscription in the final state is contradictory across sources.
- The subscription mechanism (UI navigation or API operation) is not documented; "Navigate to the automatically created submeter" is the only navigational hint.

## Ordered steps

1. Onboard the EVSE device (SET-02; JET Charge or Wallbox V1G variant) and ensure a DR program exists (S-03). JET Charge/Wallbox: DR - Direct Load Control programs are "best suited"; the program must support device-level subscription (Wallbox).
2. Subscribe the EVSE device to the existing DR program directly with primary subscription.
3. Wait "a few minutes" (duration not documented) until Flex automatically creates the logical smart meter `<ID>_SubMeter` as parent device on the same service point. Don't create it manually; deleting it impacts M&V reports.
4. Subscribe the parent `<ID>_SubMeter` device to the same program.
5. Skip steps 2–4 entirely when the program is subscribed at account and service point level.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Subscribe EVSE | Device already added in Flex. | [wallbox/onboarding.dita](../../../documentation/src/xmlsrc/devices/wallbox/onboarding.dita): "After you add a new Wallbox charger to Flex, follow these steps"; stated; high |
| Subscribe EVSE | DR program exists. | [jetcharge/onboarding.dita](../../../documentation/src/xmlsrc/devices/jetcharge/onboarding.dita): "subscribe to an existing DR program directly with primary subscription"; implied; medium |
| Subscribe submeter | Auto-created `<ID>_SubMeter` exists (wait for Flex to create it). | [jetcharge/esse.dita](../../../documentation/src/xmlsrc/devices/jetcharge/esse.dita): "Navigate to the automatically created submeter named <JETChargeID>_SubMeter"; stated; high |
| Whole sub-journey | Only needed for device-level subscription. | [jetcharge/onboarding.dita](../../../documentation/src/xmlsrc/devices/jetcharge/onboarding.dita): "Skip these steps if the program is subscribed at account and service point level."; stated; high |

**API operation:** none documented for these subscription steps.

**Outcome check:** The `<ID>_SubMeter` appears automatically ("Flex automatically creates a logical smart meter device", jetcharge/onboarding.dita), and after an event "Flex can generate an M&V report after an event occurs with the JET Charge device." ([esse.dita](../../../documentation/src/xmlsrc/devices/jetcharge/esse.dita)). Caveat (both vendors): energy data is "sometimes inadequate or inaccurate" — don't use the resulting M&V reports "for any critical purposes such as financial settlement".

## Flow

```mermaid
flowchart TD
  O[SET-02: EVSE device onboarded - JET Charge or Wallbox V1G] --> SUB[Subscribe EVSE device to DR program - device-level primary]
  P[S-03: DR program exists] --> SUB
  SUB --> W[Flex auto-creates ID_SubMeter - wait a few minutes]
  W --> SM[Subscribe ID_SubMeter to the same program]
  SM --> MV[MM-02: M&V report after an event]
  SKIP[Program subscribed at account and service point level] -. skip steps 2-4 .-> SUB
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| subscribe-evse-device-primary | The EVSE device subscribes to an existing DR program directly with primary subscription. | "subscribe to an existing DR program directly with primary subscription"; jetcharge/onboarding.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Same wording in wallbox/onboarding.dita. |
| CREATES submeter-device | Flex auto-creates `<ID>_SubMeter` a few minutes after the subscription; never create or delete it manually. | "Don't create a smart meter device yourself manually. Wait for Flex to create this device automatically."; jetcharge/onboarding.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Wait duration not documented. |
| subscribe-submeter-to-program | The auto-created submeter is subscribed to the same program. | "Configure the parent smart meter device to subscribe to the same program"; wallbox/onboarding.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| CONFLICT primary-subscription-holder | Sources disagree on which device ends with the primary subscription. | "the submeter device gets subscribed to DR program directly with primary subscription"; jetcharge/esse.dita vs "be subscribed to a Flex program directly, with a primary subscription"; wallbox/_index.dita | stated (both) | low | [ ] approve [ ] reject [ ] needs-info | Recorded, not resolved. |
| CONSTRAINT skip-at-account-level | The sub-journey applies only to device-level subscription. | "Skip these steps if the program is subscribed at account and service point level."; jetcharge/onboarding.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Same note in wallbox/onboarding.dita. |
| REUSES S-05 -> MM-02 | The architecture exists "to accommodate M&V requirements" and enables M&V reports. | "Flex can generate an M&V report after an event occurs with the JET Charge device."; jetcharge/esse.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | M&V reports flagged as unsuitable for financial settlement. |
| CONSTRAINT mnv-not-for-settlement | EVSE-derived M&V reports must not be used for critical purposes such as financial settlement. | "don't use these reports for any critical purposes such as financial settlement"; wallbox/onboarding.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Same note for JET Charge. |

## Open questions

- Which device holds the primary subscription in the final state — the EVSE or the submeter? (Conflict above.)
- How is the subscription performed — which FlexPlus UI screens or API operations? Not documented in any of the four source topics.
- How long is "a few minutes" before the submeter appears, and what should be done if it doesn't?
- Does this architecture apply to other EVSE vendors (NewMotion has no submeter section; FranklinWH auto-creates `<device_id>_smartmeter`/`_solar_pv` on subscription but no submeter-subscription step is documented)?
- The FlexSaver portal can collect JET Charge enrollment details and FlexSaver is Wallbox's recommended enrollment method — does FlexSaver automate any of these subscription steps?
