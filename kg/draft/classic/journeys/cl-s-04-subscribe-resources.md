# CL-S-04: Subscribe resources to a program in the classic UI

| Field | Value |
|---|---|
| ID | CL-S-04 |
| Status | proposed |
| FlexPlus counterpart | [S-04](../../journeys/s-04-subscribe-resources.md) (read-only) |
| Variant | Classic Flex UI; bulk CSV path named |
| Confidence | Medium |

## Purpose

Enroll accounts, service points or devices in a program from the program's Resources tab, governed by the Subscription Rules page. Sources: [prog-res-mgmt](../../../extracted/src/xmlsrc/prog/droms/program_resources/prog-res-mgmt.dita.json), [subs_rule](../../../extracted/src/xmlsrc/prog/droms/options/subs_rule.dita.json), [create_accounts_droms](../../../extracted/src/xmlsrc/accounts/create_accounts_droms/_index.dita.json), [uploading/_index](../../../extracted/src/xmlsrc/uploading/_index.dita.json).

## Preconditions

- Program exists ([CL-S-03](cl-s-03-create-program.md)); resource exists ([CL-S-01](cl-s-01-resource-hierarchy.md)). Implied.
- The program accepts the resource level: «ensure the program is configured to accept subscriptions at an account level» ([create_accounts_droms](../../../extracted/src/xmlsrc/accounts/create_accounts_droms/_index.dita.json), stated, high).
- Eligibility: «To qualify for a program, a participant must meet the eligibility rules for both the account type(s) and the rate class(es) assigned to the program.» ([subs_rule](../../../extracted/src/xmlsrc/prog/droms/options/subs_rule.dita.json))
- Rate classes are created by a Flex Administrator on the Settings subtab (subs_rule precondition, medium). Rate class setup steps: not documented.

## Ordered steps

The sources state that the Subscription Rules page governs what the Resources tab offers; they do not number a full sequence. Order below follows that dependency only.

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Set which resource levels may enroll (service point-level / device-level subscriptions) | Programs > Options > Subscription Rules (path follows sibling convention; not stated) | subs_rule: «The selections you make on the Subscription Rules page affect the available selections in the Programs > Resources tab.» |
| 2 | Open the program's Resources tab; optionally filter eligible / subscribed | Programs tab > program > Resources tab | [prog-res-mgmt](../../../extracted/src/xmlsrc/prog/droms/program_resources/prog-res-mgmt.dita.json): «click the desired program to open the Resources tab» |
| 3 | Tick the resource(s), click Subscribe (or Unsubscribe) | Resources tab > Subscribed/Unsubscribed filter | same file: «Flex displays a success banner on the page.» |
| 3b | Account-level alternative, as worded in the accounts topic | Programs > Program > Resources > Accounts | create_accounts_droms: «select an account, and then click Subscribe» |
| 4 | Many resources: Flex-standard CSV upload | Resources > Manage > Import from CSV | prog-res-mgmt: «The Resource checkbox selects all the resources present on a page, not all resources present in a program.» (CSV is described as most efficient) |

## Outcomes and checks

- «The subscribed accounts disappear from the Unsubscribed list and appear in the Subscribed list.» (prog-res-mgmt)
- Child of a subscribed parent: «the child resource automatically has a secondary subscription» (subs_rule).
- Expiry: «Flex runs a job at midnight in each tenant's time zone to check for subscriptions that have expired.» (subs_rule)
- Unsubscribed participants cannot be messaged: «You cannot send targeted messages to unsubscribed participants».
- Delete (remove an account from the program): Resources tab > Subscribed filter > check account > Delete (prog-res-mgmt). How it differs from Unsubscribe: not documented.

## API / CSV parallels

- CSV: classic path `Resources > Manage > Import from CSV` ([uploading/_index](../../../extracted/src/xmlsrc/uploading/_index.dita.json)). The CSV subscription record layout (CT_2 columns) is **not** in the classic topics; the FlexPlus S-04 page documents it from other sources. No claim made here.
- API: none named in the classic topics.

## Classic vs FlexPlus differences (both kept)

| Aspect | Classic | FlexPlus (S-04 page) |
|---|---|---|
| Entry | Program's Resources tab; Subscribe button; filter lists | FlexPlus UI account-level primary subscription |
| Level control | Subscription Rules page restricts drop-down choices | Not described on S-04 page in these terms |
| CSV roles | uploading/_index: Flex Administrator or Participant and Device Manager roles | Same topic's FlexPlus section: users with any role (conref) — **conflict recorded** |
| Secondary subscription | Defined in subs_rule | Not compared |
| Contract acceptance | Contract Details View link on account (see [CL-03](cl-03-contracts-and-unavailability.md)) | S-04 page: how acceptance surfaces is an open question |

## Open questions

CLQ-107 to CLQ-110 in [gaps-section-1.md](../gaps-section-1.md). Includes: subs_rule gives no control-by-control steps ("the actual controls appear only in the screenshot"), Account Type matrix inconsistency (Commercial vs Residential and C&I), roles not documented.
