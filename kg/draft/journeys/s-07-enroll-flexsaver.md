# S-07: Enroll a customer in FlexSaver

**Status:** proposed. **Added in stage 4 (2026-12-02)** as the next free S- number; no ID was renumbered. **Variant:** FlexPlus customer portal and FlexSaver app. Device enrollment uses embedded or link-out vendor workflows.

## Needs SME attention

1. The FlexSaver workflow documentation (workflow.dita) is comprehensive but does not cover all implementation prerequisites. The 11 implementation tasks from requirements.dita (FlexConnect OIDC/SAML, FlexSaver Lite, UDP-assisted account verification) represent multiple paths. Which is the minimum viable path for a "basic" FlexSaver deployment?
2. Device enrollment branching: FlexSaver supports 15+ device models with embedded workflows and 8 with link-out (external vendor portal). Should S-07 include all variants as branches, or should detailed device-model paths be deferred to S-07-variant pages (one per model family)?
3. BDR program enrollment step: Enroll BDR Program task has 0 documented steps. What is the specific UI workflow?
4. Device Purchase path: The Marketplace purchase workflow automatically enrolls the device. Does this bypass the standard Enroll Device step, or does it feed into it?

## Ordered steps

1. **Sign Up for FlexSaver** (customer actor; FlexSaver app or customer portal)
   - Launch FlexSaver app URL (from customer portal, mobile app, or standalone)
   - Fill out sign-up form: zip code, first/last name, phone, email, password
   - Receive security verification code at email
   - Enter verification code on sign-up page
   - **Outcome:** Account, service point, and contact created in Flex

2. **Link Utility Account** (customer; FlexSaver app)
   - Log in with email/password from sign-up
   - Upon first log-on, review and approve utility account linking form
   - Authorize data sharing with FlexSaver
   - **Outcome:** Utility account linked to Flex with customer data transferred (account hierarchy: account > service points > meters)

3. **Enroll Device** (customer; FlexSaver app)
   - Log in to FlexSaver
   - Click Enroll link on home page
   - Review device vendor options (embedded or link-out workflows)
   - Follow vendor-specific enrollment for each supported device model
   - **Outcome:** Device enrolled and available for program participation

4. **Enroll BDR Program** (customer; FlexSaver app)
   - Log in to FlexSaver
   - Locate BDR program enrollment option
   - Review program terms and incentive details
   - Accept enrollment
   - **Outcome:** Customer enrolled in BDR program

5. **Optional: Purchase Device** (customer; FlexSaver Marketplace)
   - Log in to FlexSaver
   - Click Buy Devices link
   - Select device from marketplace
   - Complete purchase
   - **Outcome:** Device purchased and automatically enrolled in Flex

6. **Optional: View Wallet** (customer; FlexSaver app)
   - Log in to FlexSaver
   - Click My FlexSaver > My Wallet
   - View incentive balances, credits, and transaction history
   - Redeem credits
   - **Outcome:** Incentive visibility and spending authority

## Stage 7c update (2026-12-03): `help-flex-saver/_index.dita`

Source: [help-flex-saver/_index.dita](../../../documentation/src/xmlsrc/help-flex-saver/_index.dita) (customer help; UI variant `unknown`, it names neither FlexPlus nor classic UI). Extraction: `kg/extracted/src/xmlsrc/help-flex-saver/_index.dita.json` (4 tasks: view My FlexSaver page, enroll a device, buy devices, refer a friend). It documents the customer side only; no step order or API is given. **No step above was changed.** What it adds or does not add:

| Item | What the topic says | Effect on S-07 | Basis / confidence |
|---|---|---|---|
| Enroll Device: prerequisite | "Most workflows require you to sign in to the device vendor's platform with valid login credentials." (Enroll) | Adds a vendor-credentials prerequisite to step 3 | stated; medium |
| Enroll Device: which tiles appear | "you may see options to onboard thermostats, EVs, or EV chargers" (Enroll); options depend on how the utility designed the DR program | Supported devices are **categories only**; models and vendors are not documented here. It neither confirms nor contradicts the model counts above (those come from `fsdevices.dita`, not re-read this stage) | stated; medium |
| Enroll Device: utility approval | "If an enrolled device isn't approved by your utility, the device is automatically removed and you're sent an email notification." (My FlexSaver > Enrolled Devices) | New constraint on step 3; how and when the utility approves is not documented | stated; medium |
| Enroll Device: outcome | The only documented result is the Enrolled Devices inventory: "see the inventory of devices that you have already enrolled" | Supports the step 3 outcome, but only as the purpose of that section | stated; low |
| Purchase Device (step 5) | Buy Devices opens the FlexSaver Marketplace; the section "may not appear in some environments" | Step 5 becomes environment-dependent. The topic does **not** say a purchased device is enrolled automatically, so the "automatically enrolled" claim and SME question 4 gain no support here; not a conflict, not resolved | stated; medium |
| Sign Up, Link Utility Account, Enroll BDR Program (steps 1, 2, 4) | Not documented in this topic | No new evidence; SME question 3 (BDR steps) still open | not documented |
| View Wallet (step 6) | My Wallet lists incentive types (sign-up incentive, referral bonus, event/monthly/period participation bonus) and "Not all incentives apply to all utilities." | Adds the list of incentive types and the utility-dependence; no redeem procedure is documented here | stated; medium |
| My FlexSaver page, Refer a Friend | Separate customer pages (earnings, savings, referral link) | Not added as steps: no order relative to enrollment is documented | not documented |

Conflicts: none new. Diagram (`s-07`) not regenerated (`mmdc` not installed): Pending.

## Post-stage-8 step 3 (2026-12-04): Engagement and Enrollment release notes (pointer; steps unchanged)

The Engagement area's [release_notes.md](../../../documentation/src/ce-docs/release_notes.md) (October 2026) lists two FlexSaver changes: "The landing page now offers a simpler enrollment journey." and "The My Wallet section on the My Dashboard page now has a simpler design" (the Earnings and Savings sections were removed and messages consolidated). Both link to `flexsaver/overview.dita`. No steps are given, so no step above changed. The notes do not say whether the changes apply to FlexPlus (UI variant unknown), and the Marketplace page in the same area never names FlexSaver or Flex enrollment. Node `eng-release-flexsaver-enrollment` (RELATED_TO S-07, implied, low). The rest of the Engagement material (customer portal widgets, BCS, HER, Marketplace, Engagement APIs) has no Flex link and is not used by any journey.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Entire journey | Setup Flex Platform | "Flex must be set up for the specific tenant"; requirements.dita preconditions; stated; high |
| Entire journey | Device vendor support in Flex | "Device vendor models must be supported by Flex"; fsdevices.dita (embedded/link-out device lists); stated; high |
| Sign Up / Link Account | FlexConnect SSO or FlexSaver Lite identity | "Implement FlexConnect (IdP-based SSO)" or "Implement FlexSaver Lite"; requirements.dita tasks 3-9; implied; medium |
| Account verification | UDP-assisted or external data-driven scheme | "Uplight Data Platform must be available" or external verification fallback; requirements.dita preconditions; stated; medium |

**API operations:** None documented for the customer-facing FlexSaver journey. Device enrollment may use `POST /api/configuration/v1/devices` per SET-02; program enrollment may use subscriptions API, but FlexSaver-specific paths are not documented.

**Outcome check:** Each step documents a specific result. BDR program enrollment step outcome is implied from the name; no procedure is detailed.

## Flow

```mermaid
flowchart TD
  A[Flex Platform configured] --> B[Device vendors registered]
  B --> C[FlexConnect or FlexSaver Lite ready]
  C --> D[Account verification scheme in place]
  D --> E[Sign Up for FlexSaver]
  E --> F[Link Utility Account]
  F --> G[Choose enrollment path]
  G -->|Standard device enrollment| H[Enroll Device]
  G -->|Purchase device| I[Purchase Device]
  I --> H
  H --> J[Enroll BDR Program]
  H --> K[Optional: View Wallet/Incentives]
  J --> L[Customer enrollment complete]
  K --> L
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| flexsaver-sign-up | Customer signs up for FlexSaver with account creation. | "Receive security verification code at email address. Enter verification code on sign-up page. Successfully signed up."; workflow.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | 11 ordered steps documented |
| flexsaver-link-account | Customer links utility account to Flex via FlexSaver. | "Upon first log-on, FlexSaver presents link utility account button"; workflow.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Outcome: account hierarchy transferred |
| flexsaver-enroll-device | Customer enrolls device via FlexSaver embedded or link-out workflow. | "Review enrollment workflow page showing device vendor options"; workflow.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Supports 15+ embedded (Amazon, Aquanta, Rheem, Trane, etc.) + 8 link-out models (Ecobee, Google Nest, etc.) |
| flexsaver-enroll-bdr | Customer enrolls in BDR program. | "Enroll BDR Program" task; workflow.dita | stated | low | [ ] approve [ ] reject [ ] needs-info | 0 ordered steps documented |
| flexsaver-device-purchase | Optional: Customer purchases device from marketplace with auto-enrollment. | "Device purchased and automatically enrolled without customer action"; workflow.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | Workflow does not clarify relationship to standard Enroll Device step |
| REQUIRES flex-platform-setup | Flex must be pre-configured. | "Flex must be set up for the specific tenant"; requirements.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Implementation prerequisite (utility/provider actor) |
| REQUIRES device-vendor-support | Device vendors must be registered in Flex. | "Device vendor models must be supported by Flex"; fsdevices.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Embedded and link-out lists documented |
| REQUIRES flexconnect-or-flexsaver-lite | FlexConnect or FlexSaver Lite identity system required. | "Implement FlexConnect (IdP-based SSO)" (5 tasks documented: FlexConnect, FlexConnect OIDC, FlexConnect SAML, FlexSaver Lite, FlexSaver Lite SSO); requirements.dita tasks 3-9 | implied | medium | [ ] approve [ ] reject [ ] needs-info | Minimum viable path not specified |
| REQUIRES account-verification-scheme | Account verification method (UDP-assisted or external data-driven) required. | "Uplight Data Platform must be available and Flex environment must be associated with UDP" or "External Data-driven Scheme" fallback; requirements.dita preconditions | stated | medium | [ ] approve [ ] reject [ ] needs-info | UDP scheme enables `party_id` parameter; external scheme may cause enrollment delays |

## Open questions

- What is the minimum viable FlexSaver implementation path (FlexConnect OIDC, SAML, or FlexSaver Lite)?
- How are device enrollments branched? Should each vendor family get a detailed S-07-variant page?
- Enroll BDR Program step: What are the UI steps, and is a specific subscription prerequisite needed?
- Device Purchase flow: Does marketplace purchase feed into or bypass the standard Enroll Device step?
- Which roles and tenant flags are required to access FlexSaver, and how is it enabled in a Flex environment?
- How long does external data-driven account verification typically take, and does it block enrollment completion?
