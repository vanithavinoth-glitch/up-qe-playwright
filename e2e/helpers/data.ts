import { expect, type Locator, type Page } from '@playwright/test';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { expectAnyVisible, openNav, openRoute, qaName, visibleText } from './flexplus';

/**
 * Test-data helpers. Tests must create the records they need (named QA_AUTO_<timestamp>_<label>)
 * instead of relying on pre-set QA_* environment variables or on another test having run first.
 * Every created record is logged to .qa-memory/working/qa-auto-records.json for later cleanup.
 * Cleanup must only ever touch records listed there.
 */
const RECORDS = '.qa-memory/working/qa-auto-records.json';

/** An entity created by the current run; specs keep their own in-memory list for cleanup. */
export interface CreatedEntity {
  kind: string;
  identifier: string;
}

function escapeRegExp(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

export function recordCreated(kind: string, identifier: string): void {
  mkdirSync('.qa-memory/working', { recursive: true });
  const list: unknown[] = existsSync(RECORDS) ? JSON.parse(readFileSync(RECORDS, 'utf8')) : [];
  list.push({ kind, identifier, created_at: new Date().toISOString() });
  writeFileSync(RECORDS, JSON.stringify(list, null, 2));
}

export function dialog(page: Page): Locator {
  return page.locator('[role=dialog]').filter({ visible: true }).first();
}

/** Open the Add Program dialog. Waits for the page to settle first: opening it too early shows a transient error panel. */
export async function openAddProgram(page: Page): Promise<Locator> {
  await openRoute(page, '/pages/programs', 'Add program');
  await page.waitForLoadState('networkidle');
  await page.getByRole('button', { name: /Add program/i }).click();
  const dlg = dialog(page);
  await expect(dlg.getByRole('button', { name: 'Submit' })).toBeVisible({ timeout: 20_000 });
  return dlg;
}

export interface ProgramInput {
  identifier: string;
  type?: string; // exact option text from the Program type menu
}

/** Fill the Add Program form (does not submit). */
export async function fillProgram(page: Page, dlg: Locator, input: ProgramInput): Promise<void> {
  await dlg.getByRole('textbox', { name: /Identifier/ }).fill(input.identifier);
  await dlg.getByRole('textbox', { name: 'Name' }).fill(input.identifier);
  await dlg.getByRole('button', { name: '(Select a program type)' }).click();
  await page.getByText(input.type ?? 'DR - Time of Use', { exact: true }).filter({ visible: true }).first().click();
  await dlg.getByRole('textbox', { name: 'Description' }).fill('QA_AUTO synthetic description');
  await dlg.getByRole('textbox', { name: 'Program overview' }).fill('QA_AUTO synthetic overview');
}

/**
 * Set a program's eligible account types: Program Details > Subscription Rules > Edit > Select Types > Update.
 * A new program has none designated and rejects every typed account with HTTP 422 on subscribe.
 * Controls recorded from the live edit mode (menu items Residential / Commercial / Industrial).
 */
export async function setProgramEligibleAccountTypes(page: Page, programId: string, types: string[]): Promise<void> {
  await openRoute(page, `/pages/programs/program_details/${programId}`);
  await page.waitForLoadState('networkidle');
  await visibleText(page, 'Subscription Rules').click();
  await page.waitForLoadState('networkidle');
  await page.getByRole('button', { name: /Edit/ }).first().click();
  await page.getByRole('button', { name: 'Select Types' }).click();
  for (const type of types) {
    await page.getByRole('menuitem', { name: type, exact: true }).click(); // the checkbox input is custom-styled; click the item
  }
  await page.getByText('Subscription rules', { exact: true }).first().click(); // close the menu
  await page.getByRole('button', { name: 'Update', exact: true }).click();
  const row = page.getByRole('row', { name: /Eligible account types/ });
  for (const type of types) await expect(row).toContainText(type, { timeout: 20_000 });
}

/**
 * Create a QA_AUTO program through the UI and return its identifier.
 * `type` is the exact Program type menu option (e.g. 'DR - Behavioral Demand Response');
 * defaults to 'DR - Time of Use' (see fillProgram).
 */
export async function createProgram(page: Page, label = 'Program', type?: string): Promise<string> {
  const identifier = qaName(label);
  const dlg = await openAddProgram(page);
  await fillProgram(page, dlg, { identifier, type });
  await dlg.getByRole('button', { name: 'Submit' }).click();
  await expect(page.getByText('Operation successful')).toBeVisible({ timeout: 20_000 });
  recordCreated('program', identifier);
  await page.getByRole('button', { name: 'OK' }).click();
  return identifier;
}

/**
 * Plus-addressed test-mailbox address for `tag` (e.g. mailboxPlusAddress('tc03a1')).
 * Reads the QE mailbox from the GMAIL_ID env var by NAME only; never log or print the value.
 */
export function mailboxPlusAddress(tag: string): string {
  const mailbox = process.env.GMAIL_ID;
  if (!mailbox) throw new Error('GMAIL_ID must be set in .env (QE test mailbox; the value is never logged).');
  const at = mailbox.indexOf('@');
  if (at < 1) throw new Error('GMAIL_ID must be a full email address (value not logged).');
  return `${mailbox.slice(0, at)}+${tag}${mailbox.slice(at)}`;
}

export interface AccountInput {
  identifier: string;
  firstName: string;
  lastName: string;
  email: string;
  phone?: string;
  accountType?: string; // menu option text; defaults to 'Residential' (the program must allow it: setProgramEligibleAccountTypes)
}

/**
 * Create an account with its contact via Resources > Accounts > Add account.
 * Adapted from the proven archive run RUN-20261130-124700 (tc-03-data-setup.spec.ts).
 */
export async function createAccountWithContact(page: Page, input: AccountInput): Promise<void> {
  await openRoute(page, '/pages/resources/accounts', 'Add account');
  await page.waitForLoadState('networkidle');
  const search = page.getByRole('textbox', { name: 'Account ID' });
  await search.fill(input.identifier);
  await page.keyboard.press('Enter');
  const accountRow = page.getByRole('button').filter({ hasText: input.identifier });
  await page.getByRole('button', { name: /Add account/i }).click();
  const form = dialog(page);
  await expect(form.getByRole('button', { name: 'Submit' })).toBeVisible({ timeout: 20_000 });
  await form.getByRole('textbox', { name: 'Identifier' }).fill(input.identifier);
  await form.getByRole('textbox', { name: 'Account Name' }).fill(input.identifier);
  const accountType = form.getByRole('row').filter({ hasText: 'Account Type' }).getByRole('button');
  if (await accountType.isVisible()) {
    await accountType.click();
    await page.getByText(input.accountType ?? 'Residential', { exact: true }).filter({ visible: true }).last().click();
  }
  await form.getByRole('textbox', { name: 'First name' }).fill(input.firstName);
  await form.getByRole('textbox', { name: 'Last name' }).fill(input.lastName);
  await form.getByRole('textbox', { name: 'Email' }).fill(input.email);
  if (input.phone) await form.getByRole('textbox', { name: 'Phone' }).fill(input.phone);
  await form.getByRole('button', { name: 'Submit' }).click();
  await expect(page.getByText('Operation successful')).toBeVisible({ timeout: 30_000 });
  recordCreated('account', input.identifier);
  await page.getByRole('button', { name: 'OK' }).click();
  // The post-create refresh clears the search box; search again before verifying the new account.
  await search.fill(input.identifier);
  await page.keyboard.press('Enter');
  await expect(search).toHaveValue(input.identifier);
  await expect(accountRow).toBeVisible({ timeout: 20_000 });
}

/** Create a service point linked to an account via Resources > Service points > Add service point. */
export async function createServicePoint(page: Page, input: { identifier: string; accountId: string }): Promise<void> {
  await openRoute(page, '/pages/resources/service_points');
  await page.waitForLoadState('networkidle');
  const search = page.getByRole('textbox', { name: /Service Point ID/i });
  if (await search.isVisible()) {
    await search.fill(input.identifier);
    await page.keyboard.press('Enter');
  }
  await page.getByRole('button', { name: /Add service point/i }).click();
  const form = dialog(page);
  await expect(form.getByRole('button', { name: 'Submit' })).toBeVisible({ timeout: 20_000 });
  await form.getByRole('textbox', { name: 'Identifier' }).fill(input.identifier);
  await form.getByRole('textbox', { name: 'Account ID' }).fill(input.accountId);
  await form.getByRole('button', { name: 'Submit' }).click();
  await expect(page.getByText('Operation successful')).toBeVisible({ timeout: 30_000 });
  recordCreated('service_point', input.identifier);
  await page.getByRole('button', { name: 'OK' }).click();
  // The post-create refresh clears the search box; search for the new service point before asserting.
  await page.waitForLoadState('networkidle');
  await expect(search).toBeVisible({ timeout: 20_000 });
  await search.fill(input.identifier);
  await page.keyboard.press('Enter');
  await expect(page.getByText('Showing 1 of 1 service points', { exact: true })).toBeVisible({ timeout: 20_000 });
  const result = page.getByRole('button').filter({ hasText: input.identifier.slice(0, 22) });
  await expect(result).toHaveCount(1);
  await expect(result).toContainText(input.accountId.slice(0, 20));
}

export interface DeviceInput {
  identifier: string;
  servicePointId: string;
  macAddress: string;
  deviceModel?: string; // menu option text; defaults to 'Smart Meter'
}

/**
 * Create a device (default model: Smart Meter) via Resources > Devices > Add device.
 * The qe-test SPA intermittently redirects to the VPP dashboard mid-dialog (background refresh),
 * which closes the Add device form. The flow is therefore idempotent and retried as a whole:
 * each attempt re-navigates, checks whether the device already exists, and only then re-opens the
 * dialog. Assertions on the final created state are never skipped.
 */
export async function createSmartMeterDevice(page: Page, input: DeviceInput): Promise<void> {
  const modelText = input.deviceModel ?? 'Smart Meter';
  const search = page.getByRole('textbox', { name: /Device ID/i });
  const deviceResult = page.getByRole('button').filter({ hasText: input.identifier.slice(0, 22) });

  const attemptCreate = async (): Promise<void> => {
    await openRoute(page, '/pages/resources/devices');
    await page.waitForLoadState('networkidle');
    await search.fill(input.identifier);
    await page.keyboard.press('Enter');
    // Idempotency guard: a prior attempt may have submitted successfully before the redirect.
    const alreadyCreated = await page
      .getByText('Showing 1 of 1 devices', { exact: true })
      .waitFor({ state: 'visible', timeout: 5_000 })
      .then(() => true)
      .catch(() => false);
    if (alreadyCreated) return;

    await page.getByRole('button', { name: /Add device/i }).click();
    const form = dialog(page);
    await expect(form.getByRole('button', { name: 'Submit' })).toBeVisible({ timeout: 20_000 });
    await form.getByRole('textbox', { name: 'Identifier' }).fill(input.identifier);
    await form.getByRole('textbox', { name: 'Service Point ID' }).fill(input.servicePointId);
    const model = form.getByRole('row').filter({ hasText: 'Device Model ID' }).getByRole('button');
    await model.click();
    const exactOption = page.getByText(modelText, { exact: true }).filter({ visible: true });
    try {
      await exactOption.last().click({ timeout: 15_000 });
    } catch {
      // Menu may have lost the first click; reopen once before giving the attempt up.
      await model.click();
      await exactOption.last().click({ timeout: 10_000 });
    }
    await form.getByRole('textbox', { name: 'Mac Address' }).fill(input.macAddress);
    await form.getByRole('button', { name: 'Submit' }).click();
    await expect(
      page.getByText('Operation successful').or(page.getByText('Add resource failed')),
    ).toBeVisible({ timeout: 30_000 });
    if (await page.getByText('Add resource failed').isVisible()) {
      const errorText = await dialog(page).innerText();
      throw new Error(`Device creation rejected by the UI: ${errorText}`);
    }
    await page.getByRole('button', { name: 'OK' }).click();
    // The post-create refresh clears the search box; search for the new device before asserting.
    await search.fill(input.identifier);
    await page.keyboard.press('Enter');
  };

  let lastError: unknown;
  for (let attempt = 0; attempt < 3; attempt++) {
    try {
      await attemptCreate();
      lastError = undefined;
      break;
    } catch (error) {
      lastError = error;
      if (error instanceof Error && error.message.includes('Device creation rejected')) throw error;
    }
  }
  if (lastError) throw lastError;

  recordCreated('device', input.identifier);
  await expect(search).toHaveValue(input.identifier);
  await expect(page.getByText('Showing 1 of 1 devices', { exact: true })).toBeVisible({ timeout: 20_000 });
  await expect(deviceResult).toHaveCount(1);
}

/**
 * Subscribe accounts to a program at Primary level via Programs > Subscriptions.
 * Assumes a fresh program (account counter starts at 0). The program chooser is opened through the
 * #program-selection-modal control (the archive clicked the currently-selected program text, which
 * was tenant-specific; the modal control is the parameter-free equivalent, asserted afterwards).
 */
export async function subscribePrimaryAccounts(page: Page, programId: string, accountIds: string[]): Promise<void> {
  await openRoute(page, '/pages/sched/vpp', 'Market VPP Products');
  await openNav(page);
  await page.getByRole('link', { name: 'Programs', exact: true }).click();
  await expect(page.getByRole('link', { name: 'Subscriptions', exact: true })).toBeVisible();
  await page.getByRole('link', { name: 'Subscriptions', exact: true }).click();
  await expect(page.getByText('Program Subscriptions', { exact: true })).toBeVisible();

  await page.locator('#program-selection-modal').click();
  const chooser = page.getByRole('dialog');
  await expect(chooser.getByRole('textbox', { name: 'Program name' })).toBeVisible();
  await chooser.getByRole('textbox', { name: 'Program name' }).fill(programId);
  await page.keyboard.press('Enter');
  await expect(chooser.getByRole('button', { name: programId, exact: true })).toBeVisible({ timeout: 20_000 });
  await chooser.getByRole('button', { name: programId, exact: true }).click();
  await chooser.getByRole('button', { name: 'Select', exact: true }).click();
  if (await chooser.isVisible()) await chooser.getByRole('button', { name: 'Cancel', exact: true }).click();
  await expect(page.locator('#program-selection-modal')).toHaveText(programId);

  await page.getByText('Primary', { exact: true }).filter({ visible: true }).click();
  const header = page.getByRole('columnheader').filter({ hasText: 'Accounts' });
  const accountCount = header.locator('span.font-weight-normal');
  for (const [index, accountId] of accountIds.entries()) {
    // The subscriptions API intermittently returns 422 when the freshly created account/program has
    // not finished syncing in the backend; retry the dialog flow a few times before failing.
    let lastReason = '';
    let subscribed = false;
    for (let attempt = 0; attempt < 4 && !subscribed; attempt++) {
      await header.locator('i.fa-plus-circle').click();
      const accountChooser = page.getByRole('dialog');
      await expect(accountChooser.getByRole('textbox', { name: 'Account ID' })).toBeVisible();
      await accountChooser.getByRole('textbox', { name: 'Account ID' }).fill(accountId);
      await page.keyboard.press('Enter');
      const accountOption = accountChooser.getByRole('button').filter({ hasText: accountId });
      await expect(accountOption).toBeVisible({ timeout: 20_000 });
      await accountOption.click();
      const responsePromise = page.waitForResponse((r) => r.url().includes('/api/droms/entity_create/subscriptions'));
      await accountChooser.getByRole('button', { name: 'Subscribe', exact: true }).click();
      const response = await responsePromise;
      if (response.ok()) {
        // The success dialog stays open and blocks the next account's controls until OK is clicked.
        await expect(page.getByText('Operation successful')).toBeVisible({ timeout: 20_000 });
        await page.getByRole('button', { name: 'OK', exact: true }).click();
        await expect(page.getByText('Operation successful')).toBeHidden({ timeout: 10_000 });
        subscribed = true;
        break;
      }
      lastReason = `HTTP ${response.status()}: ${(await response.text().catch(() => '')).slice(0, 500)}`;
      const cancel = accountChooser.getByRole('button', { name: 'Cancel', exact: true });
      if (await accountChooser.isVisible()) await cancel.click().catch(() => undefined);
      if (/already|exists|duplicate/i.test(lastReason)) {
        subscribed = true; // a prior attempt actually landed
        break;
      }
      // Give the backend time to settle before retrying; the count stays unchanged on failure.
      await expect(accountCount).toHaveText(`(${index})`, { timeout: 15_000 });
    }
    if (!subscribed) {
      throw new Error(`Subscription for ${accountId} failed after retries. Last response ${lastReason}`);
    }
    await expect(accountCount).toHaveText(`(${index + 1})`, { timeout: 20_000 });
    recordCreated('subscription', `${programId}:${accountId}`);
  }
}

/**
 * Open Program Details > Constraints and return the 'Minimum/Maximum notification window' row
 * texts (both asserted visible). Path per archive preflight.json: Constraints tab > Event section.
 */
export async function readProgramEventConstraints(page: Page, programId: string): Promise<{ minimum: string; maximum: string }> {
  await openRoute(page, `/pages/programs/program_details/${programId}`);
  await page.waitForLoadState('networkidle');
  await visibleText(page, 'Constraints').click();
  const read = async (label: string): Promise<string> => {
    const row = page.getByRole('row').filter({ hasText: label }).first();
    if (await row.isVisible().catch(() => false)) return (await row.innerText()).replace(/\s+/g, ' ').trim();
    const cell = visibleText(page, label);
    await expect(cell, `Constraints > Event must show "${label}"`).toBeVisible();
    return (await cell.locator('..').innerText()).replace(/\s+/g, ' ').trim();
  };
  return {
    minimum: await read('Minimum notification window'),
    maximum: await read('Maximum notification window'),
  };
}

/** Advance the schedule-event wizard one step (named Next/Continue button, else the forward-arrow icon button). */
async function wizardForward(page: Page): Promise<void> {
  const named = page.getByRole('button', { name: /^(Next|Continue|Forward)$/i }).filter({ visible: true }).first();
  if (await named.isVisible().catch(() => false)) {
    await named.click();
    return;
  }
  await page
    .locator('button:has(i[class*="arrow-right"]), button:has(i[class*="angle-right"]), button:has(i[class*="chevron-right"])')
    .filter({ visible: true })
    .first()
    .click();
}

/** Answer the 'Create Draft Event?' prompt with Yes if it appears ('No' closes the whole wizard — observed). */
async function acceptDraftPromptIfShown(page: Page): Promise<void> {
  const prompt = page.getByText('Create Draft Event?');
  const shown = await prompt.waitFor({ state: 'visible', timeout: 10_000 }).then(() => true, () => false);
  if (shown) await page.getByRole('button', { name: 'Yes', exact: true }).click();
}

export interface ScheduledEventInfo {
  notificationRowText: string;
}

/**
 * Schedule a Standard event for `programId` through DR Management > Programs > Schedule event >
 * Continue without template, keeping the wizard-prefilled start (~20 min ahead — observed in
 * preflight.json; satisfies the >15-minute notification lead) and enabling the 'Notification' row
 * (Default template) on the Notifications step. Stops on the Summary step (call publishEvent next).
 */
export async function scheduleEventWithNotification(page: Page, programId: string): Promise<ScheduledEventInfo> {
  await openRoute(page, '/pages/drdispatch-v2/dr');
  await page.waitForLoadState('networkidle');
  await visibleText(page, 'Programs').click();

  const filter = page.getByRole('textbox', { name: /Program/i }).or(page.getByPlaceholder(/Program/i)).first();
  if (await filter.isVisible().catch(() => false)) {
    await filter.fill(programId);
    await page.keyboard.press('Enter');
  }
  const programRow = page.getByRole('row', { name: new RegExp(escapeRegExp(programId)) }).first();
  await expect(programRow).toBeVisible({ timeout: 20_000 });
  await programRow.getByRole('button').first().click(); // row radio (preflight selector)
  await page.getByRole('button', { name: 'Schedule event' }).click();
  await page.getByRole('button', { name: 'Continue without template' }).click();

  // Event Type: 'Standard' preselected.
  await expect(visibleText(page, 'Event Type')).toBeVisible({ timeout: 20_000 });
  await expect(visibleText(page, 'Standard')).toBeVisible();
  await wizardForward(page);

  // Event Time: keep the prefilled start (~20 min ahead) and default 1 h duration.
  await expect(visibleText(page, 'Event start')).toBeVisible({ timeout: 20_000 });
  await wizardForward(page);
  await acceptDraftPromptIfShown(page); // leaving Event Time creates the draft

  // Resources: dispatch type PROGRAM (Entire Program scope).
  await expect(visibleText(page, 'PROGRAM')).toBeVisible({ timeout: 20_000 });
  await wizardForward(page);

  // Control Strategy: BDR smart meters — no device models (documented expectation).
  await expectAnyVisible(
    page.getByText('No device models found'),
    page.getByText(/Enabled device models\s*:?\s*None/i),
  );
  await wizardForward(page);

  // Notifications: enable the first 'Notification' row (Default template); time must schedule (not '-').
  const notificationRow = page
    .getByRole('row')
    .filter({ has: page.getByText('Notification', { exact: true }) })
    .first();
  await expect(notificationRow).toBeVisible({ timeout: 20_000 });
  await notificationRow.getByRole('checkbox').or(notificationRow.getByRole('switch')).first().click();
  await expect(notificationRow).toContainText(/(AM|PM)/); // scheduled datetime, not '-'
  const notificationRowText = (await notificationRow.innerText()).replace(/\s+/g, ' ').trim();
  await wizardForward(page);

  // Summary: shows the program; Publish is available.
  await expect(visibleText(page, programId)).toBeVisible({ timeout: 20_000 });
  return { notificationRowText };
}

/** Publish the event from the wizard Summary step (confirms if a Yes/Confirm prompt appears). */
export async function publishEvent(page: Page): Promise<void> {
  const publish = page.getByRole('button', { name: /^Publish/i }).first();
  await expect(publish).toBeVisible({ timeout: 20_000 });
  await publish.click();
  const confirm = page.getByRole('button', { name: /^(Yes|Confirm)$/ }).filter({ visible: true }).first();
  const shown = await confirm.waitFor({ state: 'visible', timeout: 5_000 }).then(() => true, () => false);
  if (shown) await confirm.click();
  await expect(publish).toBeHidden({ timeout: 60_000 });
}

/**
 * Add a program to the current page's 'Select programs' view filter (DR Management > Events and
 * Reports > Events keep their own 10-program filters — fresh QA_AUTO programs are not in them;
 * observed in RUN-20261130-124700). Read-only view preference; no record is touched.
 */
export async function addProgramToViewFilter(page: Page, programId: string): Promise<void> {
  await page.getByText(/select(ed)? programs/i).filter({ visible: true }).first().click();
  const chooser = dialog(page);
  const search = chooser.getByRole('textbox').first();
  await expect(search).toBeVisible({ timeout: 20_000 });
  await search.fill(programId);
  await page.keyboard.press('Enter');
  const option = chooser
    .getByText(programId, { exact: true })
    .or(chooser.getByRole('checkbox', { name: programId }))
    .filter({ visible: true })
    .first();
  await option.click();
  await chooser.getByRole('button', { name: /^(Apply|Select|Set|Done|OK)$/i }).first().click();
  await expect(chooser).toBeHidden();
}

/** Open DR Management > Events and return the (visible) event row for `programId`, fixing the view filter if needed. */
export async function openDrEventsRow(page: Page, programId: string): Promise<Locator> {
  await openRoute(page, '/pages/drdispatch-v2/dr');
  await page.waitForLoadState('networkidle');
  await visibleText(page, 'Events').click();
  const row = page.getByRole('row', { name: new RegExp(escapeRegExp(programId)) }).first();
  if (!(await row.isVisible().catch(() => false))) {
    await addProgramToViewFilter(page, programId);
  }
  await expect(row).toBeVisible({ timeout: 20_000 });
  return row;
}

/** Open the N-icon Event Notification Report for an event row (icon has no accessible name — CSS class per preflight). */
export async function openEventNotificationReport(page: Page, eventRow: Locator): Promise<Locator> {
  await eventRow.locator('i.fa-circle-n').click();
  await expect(page.getByText(/Event Notification Report/)).toBeVisible({ timeout: 20_000 });
  return dialog(page);
}

/** Locate the event row on Reports > Events and open its row Actions menu (second-click quirk handled). */
async function openReportsEventActions(page: Page, eventId: string, programId: string): Promise<void> {
  await openRoute(page, '/pages/reports/events');
  await page.waitForLoadState('networkidle');
  await page.getByPlaceholder('Event ID').fill(eventId);
  await page.keyboard.press('Enter');
  const row = page.getByRole('row', { name: new RegExp(escapeRegExp(eventId)) }).first();
  if (!(await row.isVisible().catch(() => false))) {
    await addProgramToViewFilter(page, programId); // this page keeps its own program filter (observed)
  }
  await expect(row).toBeVisible({ timeout: 30_000 });
  const actions = row.getByRole('button').last();
  await actions.click();
  const anyItem = page.getByRole('menuitem', { name: /Download CSV|Feedback/ }).first();
  if (!(await anyItem.isVisible().catch(() => false))) await actions.click(); // documented second click
  await expect(anyItem).toBeVisible({ timeout: 10_000 });
}

/** Open the 'Download event reports' dialog for the event (Reports > Events > Actions > Download CSV). */
export async function openEventReportsDownloadDialog(page: Page, eventId: string, programId: string): Promise<Locator> {
  await openReportsEventActions(page, eventId, programId);
  await page.getByRole('menuitem', { name: 'Download CSV' }).click();
  await expect(page.getByText('Download event reports')).toBeVisible({ timeout: 20_000 });
  return dialog(page);
}

/** Open the 'Event dispatch feedback' dialog for the event (Reports > Events > Actions > Feedback). */
export async function openDispatchFeedback(page: Page, eventId: string, programId: string): Promise<Locator> {
  await openReportsEventActions(page, eventId, programId);
  await page.getByRole('menuitem', { name: 'Feedback' }).click();
  await expect(page.getByText('Event dispatch feedback')).toBeVisible({ timeout: 20_000 });
  return dialog(page);
}

/** Throw if any entity in `entities` appears in an archived run's created_entities.json (forbidden list). */
export function assertNotArchived(entities: CreatedEntity[], manifestPath: string): void {
  if (!existsSync(manifestPath)) return;
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8')) as { entities?: Array<{ identifier?: string }> };
  const archived = new Set((manifest.entities ?? []).map((e) => e.identifier));
  for (const entity of entities) {
    if (archived.has(entity.identifier)) {
      throw new Error(`FORBIDDEN: "${entity.identifier}" belongs to an archived run and must not be touched.`);
    }
  }
}

export interface CleanupOutcome extends CreatedEntity {
  outcome: string;
}

/**
 * Best-effort cleanup of entities created by the current run ONLY (callers pass their in-memory
 * list and must call assertNotArchived first). The QA tenant exposes no Delete action for some
 * entity types (archived cleanup.json: program deletion FAILED, "no visible Delete action");
 * such entities are reported as SKIPPED, never force-deleted via guessed controls.
 */
export async function cleanupCreatedEntities(page: Page, entities: CreatedEntity[]): Promise<CleanupOutcome[]> {
  const routes: Record<string, { route: string; searchName: string | RegExp }> = {
    account: { route: '/pages/resources/accounts', searchName: 'Account ID' },
    service_point: { route: '/pages/resources/service_points', searchName: /Service Point ID/i },
    device: { route: '/pages/resources/devices', searchName: /Device ID/i },
  };
  const outcomes: CleanupOutcome[] = [];
  for (const entity of entities) {
    try {
      const target = routes[entity.kind];
      if (!target) {
        outcomes.push({ ...entity, outcome: 'SKIPPED: no delete UI documented for this entity type (see archived cleanup.json)' });
        continue;
      }
      await openRoute(page, target.route);
      await page.waitForLoadState('networkidle');
      await page.getByRole('textbox', { name: target.searchName }).fill(entity.identifier);
      await page.keyboard.press('Enter');
      const row = page.getByRole('button').filter({ hasText: entity.identifier.slice(0, 22) }).first();
      // The search renders results asynchronously: wait before concluding the entity is gone.
      const found = await row.waitFor({ state: 'visible', timeout: 15_000 }).then(() => true, () => false);
      if (!found) {
        outcomes.push({ ...entity, outcome: 'NOT_FOUND' });
        continue;
      }
      await row.click();
      const del = page
        .getByRole('button', { name: /^Delete/i })
        .or(page.getByRole('menuitem', { name: /^Delete/i }))
        .filter({ visible: true })
        .first();
      if (!(await del.isVisible().catch(() => false))) {
        outcomes.push({ ...entity, outcome: 'SKIPPED_NO_DELETE_ACTION' });
        continue;
      }
      await del.click();
      const confirm = page.getByRole('button', { name: /^(Yes|Confirm|Delete|OK)$/ }).filter({ visible: true }).first();
      if (await confirm.isVisible().catch(() => false)) await confirm.click();
      outcomes.push({ ...entity, outcome: 'DELETE_ATTEMPTED' });
    } catch (error) {
      outcomes.push({ ...entity, outcome: `ERROR: ${(error as Error).message.split('\n')[0]}` });
    }
  }
  return outcomes;
}
