# Classic gaps: section 1 (setup, resources, admin, program options, M&V)

All rows proposed. Conflicts are recorded, never resolved. "Source" is a topic under `kg/extracted/src/xmlsrc/`.

| ID | Priority | Affected | Source topic | Gap, conflict or SME question |
|---|---|---|---|---|
| CLQ-101 | Medium | CL-S-01 | accounts/*_droms, service_points/*_droms | Which roles may create accounts, service points and groups? Not documented. |
| CLQ-102 | Medium | CL-S-01 | mgrres/grp_res/grp_classic | Classic group procedure vs FlexPlus group topics: differences were not extracted (FlexPlus group topics not re-read). Is the same group model used in both UIs? |
| CLQ-103 | Low | CL-S-01 | mgrres/del_res_droms | Can a resource be deleted from the account/service-point views, or only via Search? Source says only "Search for the resource again". |
| CLQ-104 | Low | CL-S-01 | mgrres/grp_res/grp_classic | Group Refresh shows a "started" message but no completion message. How does a user know it finished? |
| CLQ-105 | Medium | CL-S-03 | prog/droms/_index | The topic mentions a tools menu with Delete and a gear button; are they the same control? What does an "inactive" program mean? |
| CLQ-106 | Medium | CL-S-03 | prog/droms/new_prog | After cloning, which event templates should be reviewed and how? The topic says to review them but gives no steps. |
| CLQ-107 | High | CL-S-04, CL-01 | prog/droms/options/subs_rule | Subscription Rules controls appear only in a screenshot; how are the options set, enabled or disabled? |
| CLQ-108 | Medium | CL-S-04 | prog/droms/options/subs_rule | Account Type table: "Commercial" program row shows N for C&I while "Residential and C&I" shows Y. Intended? Not explained. |
| CLQ-109 | Medium | CL-S-04, CL-02 | prog/droms/program_resources/prog-res-mgmt | Does Delete (removes account from the program) differ from Unsubscribe? Wording is loose. |
| CLQ-110 | High | CL-S-04, CL-SET-02 | uploading/_index | Conflict: classic section names Flex Administrator or Participant and Device Manager roles for CSV upload; FlexPlus section (conref) says users with any role. Also the subscription CSV layout is not in classic topics. Which is correct? |
| CLQ-111 | Medium | CL-SET-02 | devices/*/onboarding | Only googlenest and virtual were read in detail; per-model steps for about 30 other classic onboarding topics were not compared. Confirm the common pattern holds. |
| CLQ-112 | Low | CL-SET-02 | devices/googlenest/onboarding | Conflict: UI sets device_protocol_id to `nest`; API table and example say `Nest`. |
| CLQ-113 | Low | CL-SET-02 | uploading/_index, devices/* | CSV path is worded `Resources > Manage > Import from CSV` in uploading and `Resources > Accounts > Manage > Import from CSV` in device topics. Same menu? |
| CLQ-114 | Low | CL-SET-02 | devices/franklinwh/onboarding | The classic task mentions an API path (`POST /api/v1/custome...`, truncated in the extract). Confirm the path and whether it applies in classic. |
| CLQ-115 | Medium | CL-ADM-01 | flexuiadmin/setting/custatt, flexuiadmin/user/user_permissions | Which roles may create/modify/delete custom attributes? Application Administrator and Participant and Device Manager are named; not resolved. |
| CLQ-116 | Low | CL-ADM-01 | flexuiadmin/setting/custatt | Edit says levels can be "reassigned"; Add says already selected levels cannot be deselected. Can Edit remove a level? |
| CLQ-117 | Medium | CL-ADM-01 | flexuiadmin/setting/custatt | How is an attribute value assigned to an individual resource? CSV column format and Save action not documented. FlexPlus edit/delete steps not documented in this topic. |
| CLQ-118 | High | CL-01 | prog/droms/options/_index, options_access | The Options pages have no stated order. Is there a required or recommended order for configuring them? |
| CLQ-119 | Medium | CL-01 | prog/droms/options/options_access | Does the green check mark save immediately? Roles allowed to edit options: not documented. |
| CLQ-120 | Low | CL-01 | prog/droms/options/gen_options | shortdesc mentions defaults for when events can be dispatched but no such field is listed. Allowed Status values and default for contact auto-assign not documented. |
| CLQ-121 | Low | CL-01 | prog/droms/options/opt | Optimizer run frequency: name, unit, range and steps not documented. |
| CLQ-122 | Low | CL-01 | prog/droms/options/settle_det | Page says Flex does not use settlement determinants; confirm intended use (custom scripts only?). |
| CLQ-123 | Low | CL-01 | prog/droms/options/holidays | Is Regenerate Holidays only usable on the last day of the year? Defaults for non-US countries not documented. |
| CLQ-124 | Medium | CL-01 | prog/droms/options/prog_constr | Section names: third section is headed like the second; which of 24 constraints belong to which section is only in images. Maximum Notification Window wording duplicates event-duration wording. |
| CLQ-125 | Medium | CL-01 | prog/droms/options/* | Menu paths for Settlement Determinants, Utility User Notification, Holidays, Constraints, Subscription Rules not stated. |
| CLQ-126 | Low | CL-02 | prog/droms/program_resources/contactinfo | Step 6 says Approve adds the contact "to the selected account" while the topic is about programs. Required fields (*) not listed; no edit procedure. |
| CLQ-127 | Low | CL-02 | prog/droms/program_resources/prog-res-mgmt | Message Save is described as sending immediately and at scheduled time; are these alternatives? (Messaging tab is covered by K2.) |
| CLQ-128 | Low | CL-02 | prog/droms/program_resources/download_progdata | Actions drop-down labels documented only for Download Contract Status CSV; enrollment, contact and connectivity labels not documented. |
| CLQ-129 | Low | CL-02 | prog/droms/program_resources/download_progdata | Roles, filters and customization extent for downloads not documented; connectivity note refers to a Device Poll Status column that is not in the table. |
| CLQ-130 | Medium | CL-03 | prog/droms/program_resources/contract_info | Conflict with FlexPlus contracts extract: commitment types (Load Shed, Firm Demand, Buy-through Days) vs (Load Shed, Firm Demand Commitment); labels "Committed Load Shed" vs "Commitment Load Shed". Which are correct? |
| CLQ-131 | High | CL-03 | prog/droms/program_resources/contract_info | Classic gates Contract Commitments on Resource Capacity Option = Commitment-Based Shed and baselines/constraints on Uplight Client Support; FlexPlus extract states other gates or none. Do the mechanisms match? |
| CLQ-132 | Medium | CL-03 | prog/droms/program_resources/contract_info | How to reach Commitments, Unavailable Periods and Contract Baseline pages from the contract page is not documented; first-visit page unknown. |
| CLQ-133 | Medium | CL-03 | prog/droms/program_resources/contract_info | Classic has assigned contacts, IVR and Contract Constraints; FlexPlus extract has neither. Is this a real product difference? |
| CLQ-134 | High | CL-04 | flexuiadmin/_index, user_permissions | Are "Flex administrator", "Application Administrator" and "system administrator" the same role? |
| CLQ-135 | Medium | CL-04 | flexuiadmin/user/create_users | SSO note says the "new Flex UI" does not support SSO; does that mean the FlexPlus UI? UI path for SSO setup not documented. |
| CLQ-136 | Low | CL-04 | flexuiadmin/user/create_users | create_users does not describe Save or all fields; user_permissions lists First name, Last name, Email, User name. Same screen? |
| CLQ-137 | Medium | CL-04 | flexuiadmin/user/user_permissions | Resource aggregator and M&V administrator roles are not in the RBAC permission list; where are they assigned? Does Allowed Programs apply to other roles? |
| CLQ-138 | Medium | CL-04 (ADM-03) | flexuiadmin/user/user_permissions | No classic or role source for ADM-03 (notification languages); which roles may set them? Not documented. |
| CLQ-139 | Medium | CL-MM-02 | prog/droms/options/analytics/baselines | Conflict with FlexPlus extract: classic path Program > Options > Analytics Options and Primary toggle + OK icon vs FlexPlus Program > Analytics Profiles > M&V and star icon. |
| CLQ-140 | Medium | CL-MM-02 | prog/droms/options/analytics/mnv_data | Classic M&V Schedule has no enable step; FlexPlus extract records an Enabled field. Differences not resolved. |
| CLQ-141 | Low | CL-MM-02 | prog/droms/options/analytics/baselines | Six default profiles but five methods listed (Custom unmapped); High 8 of 10 vs X Value default 10. |
| CLQ-142 | Low | CL-MM-02 | prog/droms/options/analytics/resource_capacity | Forecast recalculated every 15 minutes vs calculation takes up to five minutes; steerable-asset requirement for Measured Asset Availability not documented. |
| CLQ-143 | Low | CL-MM-02 | prog/droms/options/analytics/mnv_data | Look-back window wording: start is relative to run date, end to the lookback start; example "start 10; end 10" unclear. Roles allowed to view/select baselines (navigate) not documented. |
| CLQ-144 | Low | CL-MM-01 | monitor/monitoring_droms | Refresh interval and where to configure it not documented. |
| CLQ-145 | Medium | CL-MM-01 | monitor/monitoring_droms | Classic `Monitoring > Open menu icon > Dashboards` vs FlexPlus `Monitoring > Advanced Monitoring > Dashboards`: identical dashboards stated only in monitoring.dita ("same graphs and charts"). Also: should CL-MM-01 be a journey or a sub-journey (one procedural topic)? |

Total: 45 rows (CLQ-101 to CLQ-145): High 5, Medium 21, Low 19.
