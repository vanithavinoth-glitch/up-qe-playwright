# CL-03: Contracts, commitments and unavailability in the classic UI

| Field | Value |
|---|---|
| ID | CL-03 |
| Status | proposed |
| FlexPlus counterpart | none as a journey page. Pair topic: `prog/flexplus/contracts` (extracted, not re-read; differences below come from the classic extraction's open questions) |
| Variant | Classic Flex UI |
| Confidence | Low-Medium (one large topic, [contract_info](../../../extracted/src/xmlsrc/prog/droms/program_resources/contract_info.dita.json), plus links to [subs_rule](../../../extracted/src/xmlsrc/prog/droms/options/subs_rule.dita.json), [baselines](../../../extracted/src/xmlsrc/prog/droms/options/analytics/baselines.dita.json) and [contactinfo](../../../extracted/src/xmlsrc/prog/droms/program_resources/contactinfo.dita.json)) |

## Purpose

View and maintain the contract that links a participant to a program: assigned contacts and IVR priority, contract constraints, commitments, unavailable periods and contract-level baseline.

## Preconditions

- Participant account on the program's Accounts subtab (or account with program subscriptions), see [CL-S-04](cl-s-04-subscribe-resources.md). Quote: «Navigate to the desired participant account»
- Contacts exist at account level: «You must add contacts at the account level before you can assign them to a contract.»
- Contract constraints feature: «To enable the contract constraints feature, contact Uplight Client Support.»
- Commitments page: only when program Resource Capacity Option = Commitment-Based Shed (below).
- Contract baseline: «Uplight Client Support team can enable the ability to apply a baseline at the contract level.»

## Steps (independent; the topic gives no overall order)

| Task | UI path | Source quote |
|---|---|---|
| Open contract info (from program) | Programs tab > program > Resources > Accounts > account > Contract Details > View | «Flex displays the last Contract Information page you accessed.» |
| Open contract info (from account) | Resources tab > account > Program Subscriptions > program > Contract Details > View | same |
| Assign contacts | Contract Overview > Assigned Contacts > Edit | «Any contact belonging to an account above this resource can be assigned to this contract.» |
| IVR priority | Contract Overview > Assigned Contacts > IVR Settings > Notify with Priority; drag; Save | «If you choose Notify All, Flex notifies all contacts.» |
| Contract constraints | Contract Constraints page > add / delete / Refresh | «You can't type a brand new constraint into the Constraint field.» |
| Enable commitments | Program > Options > Resource Capacity Option | «page doesn't appear if the resource capacity option is not set to» (full quote cut in the extract; see source) |
| Add commitment | Contract Commitments > Add New Contract Commitments | «Buy-through Days Commitment, for gas contracts only» |
| Unavailable periods | Contract > Unavailable Periods > Add New Period / delete | «Navigate to the contract that requires the new unavailability period.» |
| Contract baseline | Programs > program > Resources > account > View > Contract > Contract Baseline | «Program Managers who create more than one baseline for a given program can select the baseline to apply.» |

## Outcomes and checks

Constraint appears in list: «The constraint appears in the list of constraints.» Commitments page appears only when the option is set. Baseline: «The contract baseline is now ready to apply.»

## API / CSV parallels

None named in contract_info.

## Classic vs FlexPlus differences (recorded from the extraction's open questions; not resolved)

| Aspect | Classic | FlexPlus extract |
|---|---|---|
| Commitment types | Load Shed Commitment, Firm Demand, Buy-through Days (gas) | Load Shed Commitment and Firm Demand Commitment |
| Commitments gate | Resource Capacity Option = Commitment-Based Shed | No such gate stated |
| Baseline/constraint gate | Enabled by Uplight Client Support | Tenant configured to allow baseline overrides |
| Assigned contacts, IVR, Contract Constraints page | Present | Neither present in extract |
| Unavailable periods | Time format per Flex Administrator configuration | Preconfigured reason list, tenant time zone |
| Label | «Committed Load Shed» and «Commitment Load Shed»; type 'Firm Demand' | 'Firm Demand Commitment' |

## Open questions

CLQ-130 to CLQ-133 in [gaps-section-1.md](../gaps-section-1.md).
