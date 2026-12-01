// spec: kg/draft/tc-03-automation-plan.md (TC-03, BDR event dispatch; assertions A1/A2/B1/C1/D1)
// UI facts: .qa-pipeline/archive/tc-03-RUN-20261130-124700/ (observation.json, event.json, preflight.json)
// TestRail: C9082250 (approved-testrail-cases.json, temp_id TC03-001).
// One workflow in 3 stages, runnable separately so a failure never forces a full rebuild:
//   1) @fixture    TC03_KEEP=1 npx playwright test --project=flexplus e2e/flexplus/bdr-event-dispatch.spec.ts --grep @fixture
//   2)  @event     TC03_REUSE=1 npx playwright test ... --grep @event        (about 25 min; cleans up at the end)
//   3) @post-event TC03_REUSE=1 TC03_KEEP=1 npx playwright test ... --grep @post-event   (waits for event completion, about 80 min after publish)
// TC03_KEEP=1 skips cleanup; TC03_REUSE=1 loads the fixture saved by stage 1 (.qa-memory/working/tc03-fixture.json).
// Run stage 3 without TC03_KEEP on the final run so cleanup happens. Never run all stages in one go while debugging.

import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { test, expect } from '../helpers/fixtures';
import { expectAnyVisible, expectTextsVisible, openRoute, visibleText } from '../helpers/flexplus';
import {
  addProgramToViewFilter,
  assertNotArchived,
  cleanupCreatedEntities,
  createAccountWithContact,
  createProgram,
  createServicePoint,
  createSmartMeterDevice,
  mailboxPlusAddress,
  openDispatchFeedback,
  openDrEventsRow,
  openEventReportsDownloadDialog,
  publishEvent,
  readProgramEventConstraints,
  scheduleEventWithNotification,
  setProgramEligibleAccountTypes,
  subscribePrimaryAccounts,
  widenEventsDateRange,
  type CreatedEntity,
} from '../helpers/data';

/** Archived-run manifest: every id/name in it is forbidden to this run's cleanup (hard guard). */
const ARCHIVE_MANIFEST = '.qa-pipeline/archive/tc-03-RUN-20261130-124700/created_entities.json';

const FIXTURE_FILE = '.qa-memory/working/tc03-fixture.json';
const reuse = process.env.TC03_REUSE === '1' && existsSync(FIXTURE_FILE);
const saved = reuse
  ? (JSON.parse(readFileSync(FIXTURE_FILE, 'utf8')) as { ts: number; programId: string; created: CreatedEntity[]; eventId?: string })
  : null;
const ts = saved?.ts ?? Date.now();
const name = (label: string) => `QA_AUTO_${ts}_TC03_${label}`;
const mailTag = (suffix: string) => `tc03${ts}${suffix}`; // safe to log; never log the mailbox value

// 3 enrolled participants + 1 outside decoy (X_OUT, never subscribed — B1).
const enrolled = [
  { id: name('ACC1'), lastName: 'A1', tag: mailTag('a1'), phone: '202-555-0101' },
  { id: name('ACC2'), lastName: 'A2', tag: mailTag('a2'), phone: '202-555-0102' },
  { id: name('ACC3'), lastName: 'A3', tag: mailTag('a3'), phone: '202-555-0103' },
];
const outside = { id: name('X_OUT'), lastName: 'XOUT', tag: mailTag('xout'), phone: '202-555-0104' };
const allAccounts = [...enrolled, outside];

// Shared serial-chain state (workers: 1; later tests are skipped if an earlier one fails).
let programId = saved?.programId ?? '';
let eventId = saved?.eventId ?? '';
let notificationRowText = '';
const created: CreatedEntity[] = saved?.created ?? [];
const track = (kind: string, identifier: string): void => {
  created.push({ kind, identifier });
};

test.describe.serial('TC-03 BDR event dispatch', () => {
  test('C9082250 - TC-03 fixture: BDR program, accounts, service points, smart meters, primary subscriptions @fixture', async ({ page }) => {
    test.setTimeout(1_500_000); // about 20 UI creations plus program rules on a slow QA tenant (observed: ~15 min before subscriptions finished)

    programId = await createProgram(page, 'TC03_BDR', 'DR - Behavioral Demand Response');
    track('program', programId);
    await setProgramEligibleAccountTypes(page, programId, ['Residential']); // a new program designates none and rejects typed accounts (HTTP 422)

    for (const account of allAccounts) {
      await createAccountWithContact(page, {
        identifier: account.id,
        firstName: 'QA AutoContact',
        lastName: account.lastName,
        email: mailboxPlusAddress(account.tag), // plus-address of GMAIL_ID (value never logged)
        phone: account.phone,
      });
      track('account', account.id);
    }

    for (const [index, account] of allAccounts.entries()) {
      const servicePointId = name(`SP${index === 3 ? 'X' : index + 1}`);
      await createServicePoint(page, { identifier: servicePointId, accountId: account.id });
      track('service_point', servicePointId);

      const deviceId = name(`SM${index === 3 ? 'X' : index + 1}`);
      await createSmartMeterDevice(page, {
        identifier: deviceId,
        servicePointId,
        macAddress: `02-00-00-00-01-${String(index + 11).padStart(2, '0')}`,
      });
      track('device', deviceId);
    }

    await subscribePrimaryAccounts(page, programId, enrolled.map((a) => a.id));
    for (const account of enrolled) track('subscription', `${programId}:${account.id}`);
    // outside.id is intentionally NOT subscribed (B1 decoy).
    // Persist the fixture so later stages can reuse it instead of rebuilding it (ids only, no credentials or addresses).
    mkdirSync('.qa-memory/working', { recursive: true });
    writeFileSync(FIXTURE_FILE, JSON.stringify({ ts, programId, created }, null, 2));
  });

  test('C9082250 - TC-03 preflight: program Constraints > Event shows the notification windows @event', async ({ page }, testInfo) => {
    test.setTimeout(120_000);
    const windows = await readProgramEventConstraints(page, programId);
    await expectTextsVisible(page, ['Minimum notification window', 'Maximum notification window']);
    testInfo.annotations.push(
      { type: 'minimum-notification-window', description: `${windows.minimum} (expected '0 sec' per archived preflight)` },
      { type: 'maximum-notification-window', description: `${windows.maximum} (expected '24 h' per archived preflight)` },
    );
  });

  test('C9082250 - TC-03 BDR event dispatch: enrolled accounts notified (A1/A2), outside account absent (B1), no control signal (C1) @event', async ({ page }, testInfo) => {
    // Generous timeout sized to the ~20-min notification lead; set on THIS test only.
    test.setTimeout(45 * 60_000);

    // Schedule via the wizard, notification enabled, prefilled ~20-min start (lead > 15 min), then publish.
    const scheduled = await scheduleEventWithNotification(page, programId);
    notificationRowText = scheduled.notificationRowText;
    testInfo.annotations.push({
      type: 'notification-schedule',
      description: `Wizard Notifications row (lead > 15 min via the prefilled ~20-min start): ${notificationRowText}`,
    });
    await publishEvent(page);

    // The event ID comes from the wizard header (shown once the draft exists); the Events row is then found by that ID.
    eventId = scheduled.eventId;
    const publishedRow = await openDrEventsRow(page, programId, eventId);
    const rowText = (await publishedRow.innerText()).replace(/\s+/g, ' ').trim();
    expect(rowText, `Events row must show the event ID: "${rowText}"`).toContain(eventId);
    track('event', eventId);
    // Persist the event ID so a separate @post-event process (run later, ~80 min after publish) can find it.
    writeFileSync(FIXTURE_FILE, JSON.stringify({ ts, programId, created, eventId }, null, 2));

    // A2 (report content): the event row carries the program name and the event time window.
    await expect(publishedRow).toContainText(programId);
    await expect(publishedRow).toContainText(/\d{1,2}:\d{2} (AM|PM)/);

    testInfo.annotations.push({
      type: 'mailbox-evidence',
      description:
        'Manual-evidence mailbox: GMAIL_ID (env var referenced by name only; value never logged). ' +
        'Inbox arrival for the 3 plus-addressed contacts (A1/A2) and the X_OUT quiet period (B1) are ' +
        'verified manually in that mailbox; Gmail is not automated.',
    });

    // A1 + B1 (delivery): the N-icon Event Notification Report is NOT a reliable place to prove delivery on this
    // tenant (UI limitation confirmed by the test owner), so this stage does not monitor it. It waits until the
    // notification has TRIGGERED, i.e. the event row leaves 'Idle' (Pending/Active/Completed) at its start time;
    // the event result is checked in the @post-event stage. Inbox arrival for the 3 plus-addressed contacts and
    // silence for X_OUT is manual evidence in the test mailbox (see annotation above).
    await expect(async () => {
      const eventsRow = await openDrEventsRow(page, programId, eventId);
      await expect(eventsRow).toContainText(/Pending|Active|Completed|Complete/i, { timeout: 10_000 });
      const status = (await eventsRow.innerText()).replace(/\s+/g, ' ').trim();
      testInfo.annotations.push({ type: 'notification-triggered', description: `event row after trigger: ${status}` });
    }).toPass({ timeout: 35 * 60_000, intervals: [60_000] });

    // A2 (template content) + C1: open the event detail from the Events row.
    const detailRow = await openDrEventsRow(page, programId, eventId); // renavigates; closes the report dialog
    await detailRow.getByText(eventId, { exact: true }).first().click();
    await expect(visibleText(page, programId)).toBeVisible({ timeout: 20_000 });
    await visibleText(page, 'Notifications').click();
    await expect(page.getByText(/Notification\s*\(/).filter({ visible: true }).first()).toBeVisible();
    await expect(page.getByText(/\d{1,2}:\d{2}\s*(AM|PM)/).filter({ visible: true }).first()).toBeVisible();

    // C1: Control strategy shows the documented no-control state for BDR smart meters.
    await visibleText(page, 'Control strategy').click();
    await expectAnyVisible(
      page.getByText(/Enabled device models\s*:?\s*None/i),
      page.getByText('No device models found'),
    );
    testInfo.annotations.push({
      type: 'C1',
      description:
        'documented-not-verified: event detail > Control strategy shows "Enabled device models: None" ' +
        '(per archived observation.json); no per-device view proves the absence of a control signal.',
    });
  });

  test('C9082250 - TC-03 post-event: no dispatch feedback (D1) and notifications CSV offered @post-event', async ({ page }, testInfo) => {
    // Reports > Events lists the event only after completion (~80 min after publish — observed),
    // so this test polls until the event row appears there.
    test.setTimeout(115 * 60_000);

    await openRoute(page, '/pages/reports/events');
    await page.waitForLoadState('networkidle');
    await page.getByPlaceholder('Event ID').fill(eventId);
    await page.keyboard.press('Enter');
    const eventRow = page.getByRole('row', { name: new RegExp(eventId) }).first();
    // One-time view-filter fix (toggling it repeatedly inside the poll could remove the program again).
    if (!(await eventRow.isVisible().catch(() => false))) {
      await addProgramToViewFilter(page, programId);
      // One-time date-range fix: the saved view can pin a stale range (e.g. 'Aug 1 - Nov 30 2026')
      // that excludes an event completing today; the widened range persists across the poll's renavigations.
      await widenEventsDateRange(page);
    }
    await expect(async () => {
      await openRoute(page, '/pages/reports/events');
      await page.waitForLoadState('networkidle');
      await page.getByPlaceholder('Event ID').fill(eventId);
      await page.keyboard.press('Enter');
      await expect(eventRow).toBeVisible({ timeout: 15_000 });
    }).toPass({ timeout: 105 * 60_000, intervals: [60_000, 120_000] });

    // D1: no dispatch feedback is produced for a BDR (smart-meter) event.
    const feedback = await openDispatchFeedback(page, eventId, programId);
    await expect(feedback.getByText('No dispatch feedback found')).toBeVisible({ timeout: 20_000 });
    testInfo.annotations.push({
      type: 'D1',
      description: 'Verified post-completion: "Event dispatch feedback" dialog shows "No dispatch feedback found".',
    });

    // CSV soft check: the Notifications row offers a Download; the row count is an ANNOTATION only
    // (the archived run produced a header-only CSV despite 3 delivered mails — known product gap).
    const downloads = await openEventReportsDownloadDialog(page, eventId, programId);
    const downloadLink = downloads.getByRole('row', { name: 'Notifications' }).getByText('Download');
    await expect(downloadLink).toBeVisible({ timeout: 20_000 });
    try {
      const downloadPromise = page.waitForEvent('download', { timeout: 120_000 });
      await downloadLink.click();
      const download = await downloadPromise;
      const csvPath = testInfo.outputPath(`notifications-${eventId}.csv`);
      await download.saveAs(csvPath);
      const lines = readFileSync(csvPath, 'utf8').split(/\r?\n/).filter((line) => line.trim().length > 0);
      testInfo.annotations.push({
        type: 'csv-row-count',
        description: `Notifications CSV data rows: ${Math.max(lines.length - 1, 0)} (informational only; never a hard assertion)`,
      });
    } catch (error) {
      testInfo.annotations.push({
        type: 'csv-row-count',
        description: `Notifications CSV not obtained: ${(error as Error).message.split('\n')[0]} (informational only)`,
      });
    }
  });

  test.afterAll(async ({ authContext }) => {
    if (!created.length) return;
    if (process.env.TC03_KEEP === '1') {
      console.log(`TC-03 cleanup skipped (TC03_KEEP=1); ${created.length} entities kept for the next stage.`);
      return;
    }
    // Hard guard: refuse to delete anything whose id/name appears in the archived run's manifest.
    assertNotArchived(created, ARCHIVE_MANIFEST);
    const manifest = (existsSync(ARCHIVE_MANIFEST) ? JSON.parse(readFileSync(ARCHIVE_MANIFEST, 'utf8')) : {}) as {
      entities?: Array<{ identifier?: string; name?: string }>;
    };
    const forbidden = new Set(
      (manifest.entities ?? []).flatMap((entity) => [entity.identifier, entity.name]).filter(Boolean),
    );
    for (const entity of created) {
      if (forbidden.has(entity.identifier)) {
        throw new Error(`FORBIDDEN: "${entity.identifier}" matches an archived-run id/name; cleanup aborted.`);
      }
    }
    const page = await authContext.newPage();
    try {
      const outcomes = await cleanupCreatedEntities(page, created);
      console.log(
        `TC-03 cleanup (${outcomes.length} tracked entities): ` +
          JSON.stringify(outcomes.map(({ kind, identifier, outcome }) => ({ kind, identifier, outcome }))),
      );
    } finally {
      await page.close();
    }
  });
});
