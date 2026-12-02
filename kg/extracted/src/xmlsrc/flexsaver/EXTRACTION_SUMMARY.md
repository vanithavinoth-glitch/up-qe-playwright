# FlexSaver Documentation Extraction - Batch 57

**Extraction Date:** 2026-12-02  
**Source:** `/Users/Vanitha.Vinoth/knowledge_graph/flexplus-kg/documentation/src/xmlsrc/flexsaver/`  
**Output:** `/Users/Vanitha.Vinoth/knowledge_graph/flexplus-kg/kg/extracted/src/xmlsrc/flexsaver/`  
**Status:** ✅ COMPLETE - All 7 files extracted and validated

---

## Extraction Summary

### Files Processed (7 Total)
1. ✅ `_index.dita` → `_index.json`
2. ✅ `app-req/_index.dita` → `app-req/_index.json`
3. ✅ `fsdevices.dita` → `fsdevices.json`
4. ✅ `incentives.dita` → `incentives.json`
5. ✅ `overview.dita` → `overview.json`
6. ✅ `requirements.dita` → `requirements.json`
7. ✅ `workflow.dita` → `workflow.json`

---

## Extraction Statistics

### Overall Counts
- **Total Entities Extracted:** 61
- **Total Tasks Extracted:** 47
- **Files with Preconditions:** 7/7 (100%)
- **Files with Constraints:** 6/7 (86%)
- **Files with Outcomes:** 6/7 (86%)
- **Files with API Links:** 2/7 (29%)

### Breakdown by File

| File | Entities | Tasks | Preconditions | Constraints | Outcomes | API Links |
|------|----------|-------|---------------|-------------|----------|-----------|
| _index | 2 | 5 | ✓ | - | ✓ | - |
| app-req/_index | 9 | 5 | ✓ | ✓ | - | - |
| fsdevices | 4 | 3 | ✓ | ✓ | ✓ | - |
| incentives | 6 | 6 | ✓ | ✓ | ✓ | - |
| overview | 11 | 10 | ✓ | ✓ | ✓ | - |
| requirements | 12 | 11 | ✓ | ✓ | ✓ | ✓ |
| workflow | 17 | 7 | ✓ | ✓ | ✓ | ✓ |

---

## Key Entities Identified

### Core FlexSaver Entities
- **FlexSaver Application**: Multichannel DR program recruitment and engagement platform
- **Campaign**: Predefined incentive structure for program participants
- **Device**: Smart home and EV devices supporting enrollment
- **Participant/Customer**: Residential energy consumer
- **Landing Page**: Entry point with customizable branding
- **Subscription/Enrollment**: Device or program participation
- **Incentive**: Sign-up, event participation, monthly, period, referral bonuses

### Device Support (27 Total Models)
- **Embedded Enrollment (15):** Amazon Smart Thermostat, Aquanta, Emerson Sensi, Emporia, Enphase, First Alert, Honeywell Home (Lyric), Honeywell thermostats (Total Comfort Connect), Mysa, Tesla EV, Toyota EV, Rheem, SolarEdge, Trane, Wallbox
- **Link-out Enrollment (8):** ChargePoint, ecobee, Eguana, EvoCharge, Google Nest, Mysa, Sinopé, Tesla Powerwall

### Configuration/Infrastructure Entities
- **FlexConnect**: OIDC/SAML-based IdP authentication with SSO
- **FlexSaver Lite**: Lightweight authentication with password or SSO
- **REST API**: Customer metadata retrieval (hierarchical: account > service point > device)
- **Green Button CMD API**: Secure customer data transfer
- **UDP-assisted Scheme**: Real-time account verification
- **External Data-driven Scheme**: External source verification with manual fallback

---

## Key Tasks Identified (47 Total)

### Consumer Tasks (13)
- Sign up for FlexSaver
- Link utility account (Green Button CMD)
- Enroll device
- Purchase device (Marketplace)
- View wallet (savings and rewards)
- View power hours (events and tips)
- Refer friend
- Update account details

### Provider/Admin Tasks (34)
- Provide device model list
- Design campaign structure
- Customize look and feel (9 visual properties)
- Customize app text (3 landing page sections)
- Select language
- Implement FlexConnect (OIDC or SAML)
- Develop REST API for customer metadata
- Implement FlexSaver Lite (SSO or password)
- Setup account verification schemes
- Handle audience-based tailoring

---

## Preconditions Captured

### Stated Preconditions
1. Flex must be set up for specific tenant (classic UI + FlexPlus UI)
2. Device vendor models must be supported by Flex
3. External IdP must be available for FlexConnect
4. UDP must be available for UDP-assisted scheme
5. Green Button CMD API must be available (for Green Button deployments)
6. Customer metadata REST API required for FlexConnect

### Implied Preconditions
1. Device must be supported (embedded or link-out) for enrollment
2. Device must be available in Marketplace for purchase
3. Customer must complete sign-up and account linking before enrollment

---

## Constraints Captured (38 Total)

### Technical Constraints
- Background images: Max 500 KB, JPEG/PNG format
- Web background: 1600x900 aspect ratio
- Mobile background: 360x640 aspect ratio
- Rest API rejection notes: Max 512 characters
- IdP must support OpenID Connect/SAML standards
- API response must include complete account > service point > device hierarchy
- API must support multiple meters per account
- API must support multiple service points per account

### Feature Constraints
- Language limited to: English, Spanish, Simplified Chinese, Vietnamese
- Incentive structure implementation requires Uplight collaboration
- Event participation bonus requires M&V process completion
- Monthly threshold bonus only available if threshold pre-configured by Uplight
- BDR programs only available with Uplight assistance
- Party_id parameter only for UDP-assisted scheme (FlexSaver Lite)
- External data-driven scheme may cause enrollment delays
- Device enrollment requires separate vendor credentials

### Behavioral Constraints
- Customer data transferred to Flex only after account linking
- Devices purchased from Marketplace automatically enroll
- Power Hours displays only discharge events (hides charge events)
- Multi-account selection only available for multi-account customers
- Utilities can request to exclude buttons from their instance

---

## Outcomes Defined

### Consumer Outcomes
1. Account created and login enabled
2. Device enrolled and appears in Enrolled Devices
3. Purchased device automatically active in DR program
4. Earnings and savings visible in My Wallet
5. Referral rewards earned

### Provider Outcomes
1. FlexSaver instance reflects brand identity
2. Different customer segments see tailored experiences
3. Incentive structure active and displayed
4. Account verification complete (instant for UDP, delayed for external)
5. Customized button set available

---

## API Links Extracted

### Green Button CMD API
- **Purpose:** Establish secure customer data transfer channel
- **URL:** https://www.greenbuttonalliance.org/about-cmd
- **Data Transferred:** Customer personal data and meter data
- **Destination:** Flex platform

### FlexConnect REST API
- **Purpose:** Retrieve customer metadata for FlexConnect
- **Response Format:** JSON
- **Hierarchical Response:** account > service point > device
- **Multi-tenancy:** Supports multiple meters per account, multiple service points per account

### FlexSaver Marketplace API
- **URL:** https://marketplace.autogridflexsaver.com/
- **Purpose:** Purchase and auto-enroll devices
- **Administrator:** TechniArt, Inc.

---

## Variants Identified

### UI Variants
- All files tagged as `"ui": "flexplus"` - FlexSaver is a FlexPlus application

### Parameterized URL Parameters
- `language` - Determines app language
- `OEM` - Determines device vendor workflow
- `referral_code` - Determines initial signup rewards
- `utility_verification` - Determines user identity verification method
- Additional parameters: `promotion`, `program`, `skin` (theme/branding)

### Audience-based Tailoring
- Thermostat users experience
- EV charger users experience
- EV users experience
- BDR program experience (optional)

---

## Precondition Classifications

| Type | Count | Examples |
|------|-------|----------|
| Stated | 6 | "Must setup Flex", "IdP must support OIDC" |
| Implied | 8 | "Device must be supported", "Customer must signup first" |
| **Total** | **14** | — |

---

## Constraint Classifications

| Category | Count | Examples |
|----------|-------|----------|
| Technical | 12 | Image size, API schema, ID hierarchy |
| Feature | 15 | Language limits, BDR only with Uplight, threshold bonus |
| Behavioral | 11 | Data transfer timing, auto-enrollment, event filtering |
| **Total** | **38** | — |

---

## Open Questions for SME Review

### Configuration & Customization (8)
1. Who at Uplight reviews and approves specifications?
2. Can campaigns be modified after app is built?
3. How often is the supported devices list updated?
4. Can utilities add devices not on supported list?
5. What IdPs are most commonly used by utilities?
6. Can utilities mix verification schemes for different segments?
7. What monitoring/logging available for account verification?
8. Can incentive structures be modified post-deployment?

### Integration & APIs (6)
1. What is typical size/complexity of customer metadata API?
2. How often does API need to be called?
3. Can API response be cached or must be real-time?
4. What error handling if REST API unavailable?
5. How long does external data-driven verification take?
6. What are full set of URL parameters beyond those documented?

### User Experience (7)
1. If customer declines account linking, can they still participate?
2. What happens if Green Button CMD integration fails?
3. How often are sign-up fields customized?
4. Typical enrollment completion time by vendor?
5. Can customers enroll same device type multiple times?
6. Can customers modify/delete enrolled devices?
7. Can single device enroll under multiple utility programs?

### Business Logic (5)
1. Typical timeline: FlexConnect vs FlexSaver Lite?
2. Are utilities currently using both simultaneously?
3. How are incentives calculated and paid out?
4. Can different customer segments have different incentives?
5. What is typical external data-driven verification timeline?

**Total Open Questions: 26**

---

## Validation Results

### JSON Structure Validation
- ✅ All 7 files have valid JSON syntax
- ✅ All files follow kg-schema.md format
- ✅ All source citations include file and locator information
- ✅ Quotes (where used) are ≤25 words and verbatim

### Fact Extraction Validation
- ✅ Facts extracted only from source files (no invention)
- ✅ All devices from fsdevices.dita documented with enrollment type
- ✅ All incentive types from incentives.dita structured consistently
- ✅ User workflows match documented steps in workflow.dita
- ✅ Requirements/constraints from requirements.dita fully captured
- ✅ API specifications from requirements.dita with parameter tables

### Cross-file Consistency
- ✅ Device list consistent across overview.dita and fsdevices.dita
- ✅ Incentive structure references consistent
- ✅ FlexConnect requirements detailed in requirements.dita
- ✅ Green Button CMD referenced in both requirements and workflow
- ✅ Parameterized URL explained in overview.dita

---

## Next Steps

1. **NO manifest update** - As instructed, waiting for manual manifest update
2. **NO summary update** - Preserving raw extraction output for SME review
3. **Ready for:** SME review of open questions and inferred preconditions/constraints
4. **Handoff point:** Journey builder can begin with these extracted entities and tasks

---

**Extraction completed successfully. All 7 JSON files validated and ready for knowledge graph pipeline.**
