# ADM-03: Set preferred event-notification languages

**Status:** proposed. **Variant:** FlexPlus UI; language choices must already be configured for the tenant. Notification-template use is downstream of this setting and may be relevant to EVT-01 or EVT-04.

**Stage 3 note (2026-12-01).** [flexplusadmin/_index.dita](../../../documentation/src/xmlsrc/flexuiadmin/flexplusadmin/_index.dita) names "notification language preferences" as a FlexPlus administration task under Settings (profile name, top right); step 2 now starts there (edge `set-notification-language` REQUIRES `open-flexplus-settings`, stated/medium). Roles that may set it are not documented. **Not the same setting:** the Profile Locale page ([profile.dita](../../../documentation/src/xmlsrc/flexuiadmin/profile.dita), UI unknown) says locale sets the default language for Flex sessions. Open: whether locale, preferred time zone ([user_tz.dita](../../../documentation/src/xmlsrc/flexuiadmin/user/user_tz.dita)) and notification language interact is not documented.

## Ordered steps

1. Confirm the desired languages are preconfigured for the tenant.
2. Set preferred event-notification languages in the FlexPlus admin UI.
3. Use the configured language choices when preparing event notification templates, if that workflow is in scope.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Set preferences | Available non-English languages preconfigured for tenant. | [lang_pref.dita](../../../documentation/src/xmlsrc/flexuiadmin/flexplusadmin/lang_pref.dita), “The list of available non-English languages is pre-configured in your Flex tenant.”; stated; medium |
| Use in messages | Notification template workflow exists. | [event_snippets.dita](../../../documentation/src/xmlsrc/_dita_resources/event_snippets.dita); implied; medium |

**API operation:** None documented in the reviewed sources.

**Outcome check:** The available-language setting is described, but no explicit saved-state or delivered-message language assertion is established; flag as undocumented.

## Flow

```mermaid
flowchart TD
  T[Tenant languages preconfigured] --> P[Set preferred languages]
  P --> M[Use language in notification template]
  M -. saved preference/delivery assertion undocumented .-> C[Check]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| set-notification-language | FlexPlus UI sets preferred event notification languages. | Event notification language topic; lang_pref.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES tenant languages | Language options are configured for the tenant. | “available languages are preconfigured for the tenant”; lang_pref.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |
| check-language | Saved preference/delivery outcome is not fully specified. | lang_pref.dita and event_snippets.dita | implied | low | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- Who configures tenant languages, and which languages are available in this tenant?
- Is preference set per user, program, notification type, or tenant?
- How can a reviewer verify the selected language on a delivered notification?
