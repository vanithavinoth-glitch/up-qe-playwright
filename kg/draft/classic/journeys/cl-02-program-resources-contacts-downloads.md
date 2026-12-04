# CL-02: Manage program resources, contacts and data downloads in the classic UI

| Field | Value |
|---|---|
| ID | CL-02 |
| Status | proposed |
| FlexPlus counterpart | none |
| Variant | Classic Flex UI; CSV downloads |
| Confidence | Medium (3 topics; no ordering stated between sub-procedures) |

## Purpose

Work on a program's Resources subtab: view and filter participants, message them, manage program contacts, and download program data as CSV. Subscribing is in [CL-S-04](cl-s-04-subscribe-resources.md). Sources: [prog-res-mgmt](../../../extracted/src/xmlsrc/prog/droms/program_resources/prog-res-mgmt.dita.json), [contactinfo](../../../extracted/src/xmlsrc/prog/droms/program_resources/contactinfo.dita.json), [download_progdata](../../../extracted/src/xmlsrc/prog/droms/program_resources/download_progdata.dita.json), [_index](../../../extracted/src/xmlsrc/prog/droms/program_resources/_index.dita.json).

The sources do not give an order across A–D; they are independent procedures.

## Preconditions

Program exists (implied; each topic's first step names the program). Roles: not documented in any of the three topics.

## A. View and filter (prog-res-mgmt)
Programs tab > program > Resources tab; filter subscribed / eligible-but-not-subscribed. «The Subscription Rules Page on the Options tab governs the selections in the drop-down list.» Program-level tab lists only subscribed items; top-level Resources tab lists all.

## B. Message participants (prog-res-mgmt)
Resources tab > check participants > Message. Quote: «You cannot send targeted messages to unsubscribed participants». Quote: «Currently, Flex does not support full HTML formatting in the message body.» Save sends immediately or at the chosen date/time; the two paths are unclear in the source. The Messaging main tab is covered by K2.

## C. Program contacts (contactinfo)
| Task | UI path | Quote |
|---|---|---|
| Display | Programs > program gear icon > Resources subtab > location link > Contact Information tab | «Flex opens the list of contacts in the Contact Information tab.» |
| Remove | check contact > Delete | «but does not remove the contact from its database. This allows you to assign the contact to a different program.» |
| Set primary | check contact > Set as Primary | «Flex moves the yellow star from the former primary contact to the one you just selected.» |
| Add | Add New Contact > Add New Contact; required fields marked * | «Flex adds the contact both to the selected program and to its database.» |
Edit: the intro says contacts can be edited but no edit procedure is documented.

## D. Download program data as CSV (download_progdata)
Path: Programs tab > program gear icon > Resources > Resources subtab > Actions > download option. Files: customer enrollment, contract status, contact data, connectivity.
- «Flex restricts each file download to 5,000 records.»
- «Flex creates and stages the customer enrollment and contact CSV files once every day at 00:00 hour (UTC).»
- «The contract status CSV file is created every time you click the Download Contract Status CSV button.»
- «it only displays the status of devices connected via an OpenADR gateway.» (connectivity)
- Only the Contract Status label is documented exactly; other Actions labels: not documented.

## Outcomes and checks

Downloaded file: «The downloaded file has either a .csv extension or is compressed in a .zip file.» Only primary contacts are included in the enrollment file («Only primary contacts are included.»).

## API / CSV parallels

CSV downloads above. No API named. Upload counterpart: [CL-SET-02](cl-set-02-onboard-device.md) / uploading/_index.

## Classic vs FlexPlus differences

No FlexPlus counterpart topics were extracted for these procedures. Not documented.

## Open questions

CLQ-126 to CLQ-129. Includes: account vs program wording in contactinfo step 6; Delete vs Unsubscribe semantics; download filters.
