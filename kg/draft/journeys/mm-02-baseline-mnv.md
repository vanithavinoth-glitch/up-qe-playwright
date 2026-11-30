# MM-02: Configure baseline profiles and recurring M&V/data-availability calculations

**Status:** proposed. **Variant:** FlexPlus UI. This covers configuration only; it does not guarantee meter data or completed calculations. Reuses S-03; completed events and recurring verified meter data are inputs described by the sources.

**Stage 1 update (2026-11-27):** `baselines.dita` is now extracted ([baselines.dita.json](../../extracted/src/xmlsrc/prog/flexplus/analytics/baselines.dita.json)). Step 1 is no longer a single undifferentiated "configure baseline" action: the source documents a `baseline-profile` entity, six default profiles, and four profile-management tasks with stated preconditions and outcomes. Journey IDs and step order are unchanged.

## Needs SME attention

- `RELATED_TO configure-mnv-jobs -> configure-baseline` remains implied/low: the sources associate baseline profiles and recurring jobs but do not state a required ordering.
- The source carries three documented internal conflicts (see Conflicts below). They affect parameter defaults and DOA settings; do not promote parameter values until resolved.
- The contract-baseline feature flag and Weather-Based Regression activation are tenant-level enablements outside the documented UI procedures.

## Ordered steps

1. Select the program and configure its baseline profiles in `Program > Analytics Profiles > M&V`. Documented profile-management tasks:
   1. Review the six default baseline profiles Flex provides: High 8 of 10, Middle 8 of 10, Matching Day Pair, Preceding Base Point, Weather-Based Regression, and Custom.
   2. Create a new baseline profile (Add Profile; Profile Type `M&V Baseline`; choose an Analytics Methodology; name it; submit).
   3. Modify a default baseline profile (only a subset of parameters is editable on default profiles).
   4. Choose a different profile as primary (star icon in the Primary column); the primary profile is applied to all contracts by default.
   5. Toggle the status of a non-primary profile; future M&V baseline calculations exclude an inactive profile, while previously calculated baselines remain on the system and on M&V reports.
2. Configure recurring M&V and data-availability jobs, ensuring their schedules do not overlap as required by the topic.
3. Treat run completion and data readiness as separate checks; the source does not establish timing guarantees for job runs. Profile changes, by contrast, have documented effects (steps 1.4 and 1.5).

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Baseline profile tasks | Program exists and is opened in the FlexPlus UI. | [baselines.dita](../../../documentation/src/xmlsrc/prog/flexplus/analytics/baselines.dita), "Open the program in the FlexPlus UI."; implied; medium |
| Set primary / modify / toggle status | A baseline profile exists; Flex provides defaults. | [baselines.dita](../../../documentation/src/xmlsrc/prog/flexplus/analytics/baselines.dita), "Flex provides the following six default baseline profiles—each representing a baseline method:"; stated; high |
| Per-contract baseline profiles | Contract baseline functionality is enabled (feature flag). | [baselines.dita](../../../documentation/src/xmlsrc/prog/flexplus/analytics/baselines.dita), "If the contract baseline functionality is enabled, you can use different baseline calculation methods for different contracts"; stated; high |
| Weather-Based Regression profile | Additional configuration by Uplight Flex Client Success; "Weather-based Regression is not configurable on Flex pages." | [baselines.dita](../../../documentation/src/xmlsrc/prog/flexplus/analytics/baselines.dita), Weather-based regression; stated; high |
| Matching Day Pair profile | kWh data for at least 150 days prior to the forecast day; cannot handle negative sheds. | [baselines.dita](../../../documentation/src/xmlsrc/prog/flexplus/analytics/baselines.dita), "Flex must have access to kWh data for at least 150 days prior to the forecast day."; stated; high |
| Recurring jobs | Non-overlapping M&V/data-availability schedules; source inputs include completed events and recurring verified meter data. | [mnv_data.dita](../../../documentation/src/xmlsrc/prog/flexplus/analytics/mnv_data.dita); stated; medium |

**API operation:** None linked for these UI configuration procedures in the reviewed sources.

**Outcome checks:**
- Primary selection: "The primary baseline profile for a program is applied to all the contracts by default." — documented.
- Status toggle: "Flex will run all the future M&V baseline calculations for the program without the profile that has been set inactive."; previously calculated baselines remain and appear on M&V reports — documented.
- Recurring job runs: no reliable documented check or completion SLA per scheduled run — explicitly undocumented (unchanged).

## Flow

```mermaid
flowchart TD
  P[S-03: program configuration] --> B[Baseline profiles: 6 defaults provided]
  B --> B1[Create new profile]
  B --> B2[Modify default profile - subset of parameters]
  B --> B3[Set primary profile - applied to all contracts by default]
  B --> B4[Toggle status of non-primary profile]
  F[Contract baseline feature flag] -. enables per-contract profiles .-> B1
  W[Uplight Flex Client Success] -. activates Weather-Based Regression .-> B
  E[Completed events and meter data] --> J[Configure recurring calculations]
  B3 --> J
  B4 --> J
  J -. completion/data readiness undocumented .-> C[Check run results]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| baseline-profile | A baseline profile is an entity with documented fields (methodology, primary, status, X/Y values, granularity, DOA, etc.). | "Flex provides the following six default baseline profiles—each representing a baseline method:"; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Parameter defaults carry documented conflicts; see Conflicts. |
| configure-baseline | Baseline profiles are configured for program analytics. | Baselines topic; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Confidence raised from medium: source now extracted with full procedures. |
| create-baseline-profile | A new baseline profile can be created from Add Profile with a chosen methodology. | "You can set this baseline profile to primary or assign this profile to a contract"; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| modify-default-baseline-profile | Default profiles can be modified, but only a subset of parameters. | "For default profiles, you can modify only a subset of parameters."; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| set-primary-baseline-profile | Exactly one profile is primary; it applies to all contracts by default. | "The primary baseline profile for a program is applied to all the contracts by default."; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Step text says "start icon"; presumed star icon (typo). |
| change-baseline-profile-status | Only non-primary profiles can be toggled; inactive profiles are excluded from future calculations. | "You can, however, change the status of a non-primary profile by clicking the Status cell."; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| contract-baseline-enabled | Per-contract baseline methods require the contract baseline functionality (feature flag). | "If the contract baseline functionality is enabled, you can use different baseline calculation methods for different contracts"; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | Who enables it is undocumented. |
| CREATES create-baseline-profile -> baseline-profile | Creating a profile produces a baseline-profile. | Create a new baseline profile procedure; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES profile tasks -> program | Each profile task starts by opening the program. | "Open the program in the FlexPlus UI."; baselines.dita | implied | medium | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES set-primary/modify/status -> baseline-profile | These tasks operate on an existing (default or created) profile. | "Flex provides the following six default baseline profiles—each representing a baseline method:"; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| VERIFIED_BY set-primary-baseline-profile -> check-primary-baseline-applied | Primary selection has a documented effect on contracts. | "The primary baseline profile for a program is applied to all the contracts by default."; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| VERIFIED_BY change-baseline-profile-status -> check-baseline-status-effect | Status toggle has a documented effect on future calculations and reports. | "Flex will run all the future M&V baseline calculations for the program without the profile that has been set inactive."; baselines.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| configure-mnv-jobs | Configure recurring M&V/data-availability calculations. | M&V job and data-availability topic; mnv_data.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| RELATED_TO configure-mnv-jobs -> configure-baseline | Baseline and calculation configuration are related; prerequisite ordering is not established. | Baseline/analytics behavior depends on program configuration; baselines.dita, mnv_data.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | |
| check-mnv-runs | Calculation completion and data-readiness assertion is undocumented. | No completion outcome established by cited configuration topics | implied | low | [ ] approve [ ] reject [ ] needs-info | |

## Conflicts (recorded, not resolved)

1. **High 8 of 10 default X value.** The default profile is named "High 8 of 10", but the High X of Y parameter table lists default X Value = 10 (the Middle X of Y table lists 8). The effective default X for High 8 of 10 is unclear. ([baselines.dita](../../../documentation/src/xmlsrc/prog/flexplus/analytics/baselines.dita))
2. **DOA "Evening-of window length".** The parameter is described as "Size of the morning-of window, in minutes", conflicting with its name. Likely doc error; not resolved here.
3. **"start icon" vs star icon.** The set-primary step says "click the start icon in the cell under the Primary column"; presumably the star icon shown in the Primary column. Likely typo.
4. **Middle X of Y parameter table.** Lists "Treatment of negative shed" twice and both "Event hours" and "Use event hours for determination of X" with the same description; whether these are distinct parameters is unclear.

## Open questions

- What is the effective default X for the High 8 of 10 profile (name says 8, parameter table says 10)?
- Who enables the contract baseline feature flag, and at what scope (tenant, program)?
- How is Weather-Based Regression activated in practice, and what does Uplight Flex Client Success configure (models are tenant-level, retrained daily, default 30 days of data)?
- What is the Custom profile's intended workflow, given it "isn't mapped to any baseline method and relies on inputs provided manually in the M&V portal"?
- How are recurring schedules validated against overlap and meter-data availability?
- What signals identify successful, failed, or delayed runs, and what are the expected timing bounds?
