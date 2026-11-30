# S-02: Prepare Ecobee enrollment data

**Status:** proposed. **Variant:** EcobeePlus only; this is a prerequisite, not a general onboarding path.

## Ordered steps

1. Obtain the Ecobee enrollment records using the documented Client Success CSV or OEM Cockpit CSV export route.
2. Review the enrollment records before using them to add Ecobee devices. This page does not claim that either CSV route creates or enrolls a device.

## Prerequisites and evidence

| Step | Prerequisite | Evidence; basis; confidence |
|---|---|---|
| Obtain and review data | Customer is upgraded to Eco+ and enrolled in the provider BYOT program. | [prereq.dita](../../../documentation/src/xmlsrc/devices/ecobee/prereq.dita), “Enrolled in their service provider's Bring Your Own Thermostat (BYOT) program”; stated; high |
| Review export | Compare customer details with CIS and resolve missing or mismatched information. | prereq.dita, “Verify that the customer details match the records in your Customer Information System (CIS).”; stated; high |

**API operation:** None documented for producing or reviewing these enrollment files.

**Outcome check:** A reviewed enrollment file is the practical check. The source does not define a formal validation outcome or required CSV columns; flag this as undocumented.

## Flow

```mermaid
flowchart TD
  A[Confirm Eco+ and provider BYOT enrollment] --> B[Export enrollment CSV]
  B --> C[Review against CIS and resolve mismatches]
  C -. used later .-> D[SET-02 EcobeePlus onboarding]
```

## Review table

| ID | Claim in plain words | Evidence quote and file | Basis | Confidence | Decision | Comment |
|---|---|---|---|---|---|---|
| prepare-ecobee-data | Export and review Ecobee enrollment data before onboarding. | “Verify that the customer details match the records in your Customer Information System (CIS).”; prereq.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| REQUIRES prepare-ecobee-data -> ecobee-biyot-enrollment | Customer must be enrolled in provider BYOT. | “Enrolled in their service provider's Bring Your Own Thermostat (BYOT) program”; prereq.dita | stated | high | [ ] approve [ ] reject [ ] needs-info | |
| PART_OF prepare-ecobee-data -> S-02 | Data preparation is a discrete Ecobee prerequisite. | Same sources; prereq.dita, onboarding.dita | stated | medium | [ ] approve [ ] reject [ ] needs-info | |

## Open questions

- Which file format, columns, freshness rules, and validation rules are mandatory?
- Does an SME or tenant administrator need to provide the export or authorize access to OEM Cockpit?
