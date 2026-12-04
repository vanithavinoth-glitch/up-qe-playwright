# CL-04: Classic Flex Administrator page, users and roles

| Field | Value |
|---|---|
| ID | CL-04 |
| Status | proposed |
| FlexPlus counterpart | none (FlexPlus admin topics `flexplusadmin/*` not re-read; ADM-03 not covered by any classic topic) |
| Variant | Classic Flex UI (user creation); the restriction it sets takes effect in the FlexPlus UI |
| Confidence | Medium (4 linked topics) |

## Purpose

Reach the classic Flex Administrator page, create users with roles, optionally restrict them to programs, and note SSO limits. Sources: [flexuiadmin/_index](../../../extracted/src/xmlsrc/flexuiadmin/_index.dita.json), [access](../../../extracted/src/xmlsrc/flexuiadmin/access.dita.json), [create_users](../../../extracted/src/xmlsrc/flexuiadmin/user/create_users.dita.json), [user_permissions](../../../extracted/src/xmlsrc/flexuiadmin/user/user_permissions.dita.json), [navigate](../../../extracted/src/xmlsrc/navigate.dita.json), [mnv](../../../extracted/src/xmlsrc/measure_analyze/mnv-reports/mnv.dita.json).

## Preconditions

- Credentials: «provided by the Uplight Flex Customer Success» ([navigate](../../../extracted/src/xmlsrc/navigate.dita.json)); log-on URL/path: not documented.
- To create users: «Log on to the classic Flex UI as a system or application administrator.» ([user_permissions](../../../extracted/src/xmlsrc/flexuiadmin/user/user_permissions.dita.json))
- Email unique: «Flex requires that email addresses be unique within your system.» ([create_users](../../../extracted/src/xmlsrc/flexuiadmin/user/create_users.dita.json))

## Ordered steps

| # | Step | UI path | Source and quote |
|---|---|---|---|
| 1 | Log on; main tabs: Dashboard, Monitoring, Programs, Resources, Messaging, M&V, Analytics | — | navigate: «Flex's home page displays the following main tabs:» |
| 2 | Open the Flex Administrator page | Welcome <your name> (upper right) or Settings (bottom of any page); subtabs Profile, Settings, System info, Users | [access](../../../extracted/src/xmlsrc/flexuiadmin/access.dita.json): «Flex only allows access to functionality that the Flex user's role is authorized to work with.» |
| 3 | Users > Create New User; enter name, email, notification preferences; select role(s) | Users tab > Create New User | create_users: «You can assign more than one role to a Flex user, which gives them all permissions that come with each assigned role.» |
| 4 | RBAC variant: First name, Last name, Email, User name; Permissions (Program manager, Application administrator, Read only); Allowed Programs; Save | Welcome > Users > Create New User | user_permissions: «In the Allowed Programs pane, ensure that the relevant programs are selected for this user.» |
| 5 | User receives email; first log-on with auto-generated password, then chooses new one | log-on page | «Flex sends an automated email to the user with the Flex UI link, user name to log on, and the auto-generated password.» |
| 6 | (M&V) select the M&V Administrator permission to create an M&V user | Welcome > Users > Create New User | [mnv](../../../extracted/src/xmlsrc/measure_analyze/mnv-reports/mnv.dita.json): «The new user appears in the list of users.» |

Order between 3 and 4: they are two descriptions of the same screen; the Save button is not described in create_users (open question), but is in user_permissions.

## Outcomes and checks

- FlexPlus check of a restricted user: Dashboard > Flexibility page shows only selected programs: «you can see only the programs that you selected for the user in the procedure above.»
- Restriction applies only in FlexPlus: «The user can still access all the programs in the classic Flex UI.»
- Read-only: «The read-only user will not be able to schedule any events in the FlexPlus UI.»

## SSO

«To implement SSO in your Flex environment, contact Uplight Client Support.» Providers: OpenID Connect or SAML 2.0. «The new Flex UI, VPP Operation Portal, and the M&V portal don't support SSO.» Whether "new Flex UI" = FlexPlus UI: not stated. UI path: not documented.

## API / CSV parallels

None named.

## Classic vs FlexPlus differences (not resolved)

| Aspect | Classic | FlexPlus |
|---|---|---|
| Role names | 'Flex administrator' (_index), 'Application Administrator' and 'system or application administrator' (user_permissions) | Same role names; whether they are one role: not documented |
| Access | All roles see links; limited by role | «All users except those with the read only or resource aggregator roles have full access to all actions in the FlexPlus UI.» |
| Roles selectable in RBAC steps | Program manager, Application administrator, Read only | Resource aggregator and M&V administrator not selectable there; where assigned: not documented |
| Notification languages (ADM-03) | No classic topic read | — |

## Open questions

CLQ-134 to CLQ-138 in [gaps-section-1.md](../gaps-section-1.md).
