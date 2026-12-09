import { expect, type Locator, type Page } from '@playwright/test';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { expectAnyVisible, openNav, openRoute, qaName, visibleText } from './flexplus';
import { addProgramToViewFilter, findEventRow, readWizardEventId, revealRow } from './events-view';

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

/** Set an account's Zip: Account Details > Edit > Zip > Submit. Verified by the new value showing on the Overview. */
export async function setAccountZip(page: Page, accountId: string, zip: string): Promise<void> {
  await openRoute(page, `/pages/resources/account_details/${accountId}`);
  await page.getByRole('button', { name: /Edit/ }).first().click();
  const form = dialog(page);
  await expect(form.getByRole('button', { name: 'Submit' })).toBeVisible({ timeout: 20_000 });
  await form.getByRole('row').filter({ hasText: /^\s*Zip\b/ }).getByRole('textbox').fill(zip); // the input has no name attribute in the DOM
  await form.getByRole('button', { name: 'Submit' }).click();
  const ok = page.getByRole('button', { name: 'OK' });
  await expectAnyVisible(ok, visibleText(page, zip));
  if (await ok.isVisible()) await ok.click();
  await expect(visibleText(page, zip)).toBeVisible({ timeout: 20_000 });
}

/**
 * Create a group whose members are the accounts with a given Zip: Resources > Groups > Add group > Account > Zip > value.
 * The group is defined by attribute values (no member list), so use a Zip that only the fixture accounts have; the
 * dialog's Count must equal `expectedCount` before Submit (a tenant-wide value would silently target real accounts).
 */
export async function createGroupByAccountZip(page: Page, groupName: string, zip: string, expectedCount: number): Promise<void> {
  await openRoute(page, '/pages/resources/groups', 'Add group');
  await page.getByRole('button', { name: /Add group/i }).click();
  const dlg = dialog(page);
  await expect(dlg.locator('input#group_name')).toBeVisible({ timeout: 20_000 });
  await dlg.locator('input#group_name').fill(groupName);
  await dlg.getByText('Zip', { exact: true }).first().click(); // the first Zip is under Account
  await dlg.getByTestId('search-input-box--').fill(zip);
  await page.keyboard.press('Enter');
  await dlg.getByText(zip, { exact: true }).first().click();
  // The footer shows "Count:" with a refresh icon; clicking it calculates "Accounts: n  Service points: n  Devices: n".
  const footer = dlg.getByText(/Count:/).first().locator('xpath=..');
  await footer.scrollIntoViewIfNeeded();
  await footer.locator('button, i, a, [role=button]').first().click();
  await expect
    .poll(async () => (await dlg.getByText(/Accounts:/).first().locator('xpath=..').innerText()).replace(/\s+/g, ' '), { timeout: 30_000, message: 'group member preview' })
    .toMatch(new RegExp(`Accounts:\\s*${expectedCount}(?!\\d)`));
  await dlg.getByRole('button', { name: 'Submit' }).click();
  const ok = page.getByRole('button', { name: 'OK' });
  await expectAnyVisible(ok, page.getByText(groupName).filter({ visible: true }));
  if (await ok.isVisible()) await ok.click();
  recordCreated('group', groupName);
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

/** Throw immediately if the wizard shows a validation error (see wizardForward). */
async function assertNoWizardValidationError(page: Page): Promise<void> {
  // Fail fast on a wizard validation error (modal 'Error - ...' or inline red banner) instead of retrying a disabled
  // Next for the whole test timeout. Observed: 'Validation failed: Events cannot span a day' (modal) and
  // 'Validation failed: Must have minimum interval of 15 minutes between events in the program' (banner).
  const validation = page.getByText(/Validation failed/i).filter({ visible: true }).first();
  if (await validation.isVisible().catch(() => false)) {
    const detail = (await validation.innerText().catch(() => '')).replace(/\s+/g, ' ').trim();
    throw new Error(`Schedule-event wizard is blocked: ${detail || 'see screenshot'}`);
  }
}

/** Advance the schedule-event wizard one step (named Next/Continue button, else the forward-arrow icon button). */
async function wizardForward(page: Page): Promise<void> {
  await assertNoWizardValidationError(page);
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

/**
 * Event Time step: set the event start `leadMinutes` ahead (default 20, rounded up to 5 min) in the PROGRAM time
 * zone, one hour long, all on ONE calendar day. Do not rely on the wizard prefill: it varies (observed ~20 min to
 * ~2.7 h ahead) and can cross midnight, which the app rejects ('Validation failed: Events cannot span a day').
 * Controls (observed 2026-12-01): start/end date are `app-date-picker .link` (calendar popup, month arrows); time is
 * `app-time-picker .time-text` (popover with 'hours'/'minutes' textboxes and an AM/PM button). The end does NOT
 * follow the start, so start date, start time, end date and end time are all set. If start + 1 h would cross
 * midnight the end is set to 11:59 PM; if the start itself would pass midnight, throw (rerun after midnight).
 * `latestStartMinutes` (minute of the day, program time) is an optional earlier limit than midnight for the start.
 * The program's own constraints allow it: minimum notification window 0 sec, minimum event gap 15 min.
 */
export async function setEventTimeSoon(
  page: Page,
  leadMinutes = 20,
  latestStartMinutes = 23 * 60 + 55,
): Promise<{ start: string; end: string }> {
  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const header = await page.getByText(/\(GMT([+-]\d{2}):(\d{2})\)/).first().innerText();
  const m = header.match(/GMT([+-])(\d{2}):(\d{2})/)!;
  const offsetMin = (m[1] === '-' ? -1 : 1) * (Number(m[2]) * 60 + Number(m[3]));
  const nowLocal = new Date(Date.now() + offsetMin * 60_000); // read with getUTC*: wall clock in the program time zone
  const nowMinutes = nowLocal.getUTCHours() * 60 + nowLocal.getUTCMinutes();
  const startMinutes = Math.ceil((nowMinutes + leadMinutes) / 5) * 5;
  if (startMinutes > latestStartMinutes) {
    const limit = latestStartMinutes >= 23 * 60 + 55 ? 'midnight' : `${String(Math.floor(latestStartMinutes / 60)).padStart(2, '0')}:00`;
    throw new Error(`Event start (now + ${leadMinutes} min) would pass ${limit} program time; rerun after midnight program time.`);
  }
  const endMinutes = Math.min(startMinutes + 60, 23 * 60 + 59);
  const year = nowLocal.getUTCFullYear();
  const month = nowLocal.getUTCMonth();
  const day = nowLocal.getUTCDate();

  const setDate = async (index: number): Promise<void> => {
    await page.locator('app-date-picker .link').nth(index).click();
    const calendar = page.locator('bs-datepicker-container').first();
    await expect(calendar).toBeVisible({ timeout: 10_000 });
    const monthButton = calendar.getByRole('button').nth(1);
    const yearButton = calendar.getByRole('button').nth(2);
    for (let i = 0; i < 24; i++) {
      const shownMonthText = (await monthButton.innerText()).trim();
      const shownMonth = MONTHS.findIndex((n) => n === shownMonthText);
      const shownYear = Number((await yearButton.innerText()).trim());
      const delta = (year - shownYear) * 12 + (month - shownMonth);
      if (delta === 0) break;
      await calendar.getByRole('button', { name: delta < 0 ? '\u2039' : '\u203A' }).click();
    }
    await calendar.locator('td[role="gridcell"] span:not(.is-other-month)').getByText(String(day), { exact: true }).first().click();
    await expect(calendar).toBeHidden({ timeout: 10_000 });
  };
  const setTime = async (index: number, minutesOfDay: number): Promise<void> => {
    const h24 = Math.floor(minutesOfDay / 60);
    const wantPm = h24 >= 12;
    await page.locator('app-time-picker .time-text').nth(index).click();
    const popover = page.locator('.timePickerPopover').first();
    await expect(popover).toBeVisible({ timeout: 10_000 });
    await popover.getByRole('textbox', { name: 'hours' }).fill(String(h24 % 12 || 12));
    await popover.getByRole('textbox', { name: 'minutes' }).fill(String(minutesOfDay % 60).padStart(2, '0'));
    const meridian = popover.getByRole('button', { name: /^(AM|PM)$/ });
    if (/PM/.test(await meridian.innerText()) !== wantPm) await meridian.click();
    await page.getByText('Schedule Standard Event').click(); // close the popover
    await expect(popover).toBeHidden({ timeout: 10_000 });
  };

  const cells = page.getByRole('row').filter({ hasText: /@.*(AM|PM).*@.*(AM|PM)/ }).first().getByRole('cell');
  await setDate(0);
  await setTime(0, startMinutes);
  await setDate(1);
  await setTime(1, endMinutes);
  const start = (await cells.nth(0).innerText()).replace(/\s+/g, ' ').trim();
  const end = (await cells.nth(1).innerText()).replace(/\s+/g, ' ').trim();
  const dayOf = (t: string) => t.split('@')[0].trim();
  expect(dayOf(start), `start and end must be on one day: ${start} -> ${end}`).toBe(dayOf(end));
  return { start, end };
}

/** Answer the 'Create Draft Event?' prompt with Yes if it appears ('No' closes the whole wizard — observed). */
async function acceptDraftPromptIfShown(page: Page): Promise<void> {
  const prompt = page.getByText('Create Draft Event?');
  const shown = await prompt.waitFor({ state: 'visible', timeout: 10_000 }).then(() => true, () => false);
  if (shown) {
    await page.getByRole('button', { name: 'Yes', exact: true }).click();
    // Creating the draft is where the server validates the times (span-a-day, 15-min gap between events in the program).
    await page.waitForTimeout(3_000);
    await assertNoWizardValidationError(page);
  }
}

export interface ScheduledEventInfo {
  notificationRowText: string;
  /** Event id shown in the wizard header once the draft exists. */
  eventId: string;
}

export type DispatchTarget = 'PROGRAM' | 'RESOURCE' | 'GROUP';

export interface ScheduleOptions {
  /** Resources-step Dispatch type. Omitted: the wizard default (PROGRAM) is kept untouched. */
  dispatchTarget?: DispatchTarget;
  /** Needed for GROUP: the existing group's name (selected through the tenant-wide group search). */
  groupName?: string;
  /** Needed for RESOURCE: the account id to select in the Accounts list. */
  accountId?: string;
  /** Event start = now + leadMinutes (program time zone). Omitted: 20. */
  leadMinutes?: number;
  /** Refuse a start after this minute of the program-time day (for example 17 * 60). Omitted: midnight. */
  latestStartMinutes?: number;
  /** Enable the 'Notification' row on the Notifications step. Default true (existing behaviour). */
  notification?: boolean;
  /** 'bdr-none' (default, existing behaviour) asserts the BDR 'no device models' text; 'default' only moves on. */
  controlStrategy?: 'bdr-none' | 'default';
  /** 'summary' (default) runs the whole wizard; 'resources' returns once the Draft exists and the Resources step is shown. */
  stopAt?: 'summary' | 'resources';
}

/** Wait for the 'Validating Event' spinner (shown while the wizard validates a saved Draft) to clear. */
async function waitForEventValidation(page: Page): Promise<void> {
  const spinner = page.getByText('Validating Event').filter({ visible: true }).first();
  await spinner.waitFor({ state: 'hidden', timeout: 60_000 });
}

/**
 * Resources step: pick the Dispatch type from `button.dropdown-toggle` (options PROGRAM, RESOURCE, GROUP) and, for
 * GROUP / RESOURCE, select the target. Works on a fresh draft and on a saved Draft (probe-tc08 evidence).
 * GROUP: search box `search-input-box--group-name`, tick the row; it moves under 'Targeted Groups'.
 * RESOURCE: tick the account row in the Accounts list.
 */
async function selectDispatchTarget(
  page: Page,
  target: DispatchTarget,
  opts: { groupName?: string; accountId?: string } = {},
): Promise<void> {
  const dlg = dialog(page);
  await waitForEventValidation(page);
  const toggle = dlg.locator('button.dropdown-toggle').first();
  await expect(toggle).toBeVisible({ timeout: 20_000 });
  if (!(await toggle.innerText()).includes(target)) {
    await toggle.click();
    await page.locator('.dropdown-menu').filter({ visible: true }).getByText(target, { exact: true }).click();
    await waitForEventValidation(page);
  }
  await expect(toggle).toContainText(target);

  if (target === 'GROUP') {
    if (!opts.groupName) throw new Error('GROUP needs opts.groupName');
    const search = dlg.getByTestId('search-input-box--group-name');
    await search.fill(opts.groupName);
    await search.press('Enter');
    const row = dlg.getByRole('row').filter({ hasText: opts.groupName }).first();
    await expect(row, `group "${opts.groupName}" must be in the Groups list`).toBeVisible({ timeout: 30_000 });
    await row.locator('td').first().click();
    await expect(dlg.getByText(/Targeted Groups/)).toBeVisible({ timeout: 20_000 });
  } else if (target === 'RESOURCE') {
    if (!opts.accountId) throw new Error('RESOURCE needs opts.accountId');
    const row = dlg.locator('table.event-resource-list-table tbody tr').filter({ hasText: opts.accountId }).first();
    await expect(row, `account "${opts.accountId}" must be in the Accounts list`).toBeVisible({ timeout: 30_000 });
    const tick = row.locator('td').first().locator('i').first();
    const before = (await tick.getAttribute('class')) ?? '';
    await row.locator('td').first().click();
    await expect(tick, 'the account row checkbox must change state after the click').not.toHaveAttribute('class', before);
  }
}

/**
 * Schedule a Standard event for `programId` through DR Management > Programs > Schedule event >
 * Continue without template, keeping the wizard-prefilled start (~20 min ahead — observed in
 * preflight.json; satisfies the >15-minute notification lead) and enabling the 'Notification' row
 * (Default template) on the Notifications step. Stops on the Summary step (call publishEvent next).
 * `opts` (all optional; omitted = the behaviour above): dispatch target, explicit lead, start limit, notification
 * on/off, control-strategy check, early stop on the Resources step (see ScheduleOptions).
 */
export async function scheduleEventWithNotification(
  page: Page,
  programId: string,
  opts: ScheduleOptions = {},
): Promise<ScheduledEventInfo> {
  await openRoute(page, '/pages/drdispatch-v2/dr');
  await page.waitForLoadState('networkidle');
  await visibleText(page, 'Programs').click();

  const filter = page.getByRole('textbox', { name: /Program/i }).or(page.getByPlaceholder(/Program/i)).first();
  if (await filter.isVisible().catch(() => false)) {
    await filter.fill(programId);
    await page.keyboard.press('Enter');
  }
  const programRow = page.getByRole('row', { name: new RegExp(escapeRegExp(programId)) }).first();
  await revealRow(page, programRow, programId); // Programs tab keeps the same saved 'N selected programs' view (observed)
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
  await setEventTimeSoon(page, opts.leadMinutes, opts.latestStartMinutes);
  await wizardForward(page);
  await acceptDraftPromptIfShown(page); // leaving Event Time creates the draft
  const eventId = await readWizardEventId(page);

  // Resources: dispatch type PROGRAM (Entire Program scope) unless a target is requested.
  await expect(visibleText(page, 'PROGRAM')).toBeVisible({ timeout: 20_000 });
  if (opts.stopAt === 'resources') return { notificationRowText: '', eventId };
  if (opts.dispatchTarget && opts.dispatchTarget !== 'PROGRAM') {
    await selectDispatchTarget(page, opts.dispatchTarget, opts);
  }
  await wizardForward(page);

  // Control Strategy: BDR smart meters — no device models (documented expectation).
  if ((opts.controlStrategy ?? 'bdr-none') === 'bdr-none') {
    await expectAnyVisible(
      page.getByText('No device models found'),
      page.getByText(/Enabled device models\s*:?\s*None/i),
    );
  }
  await wizardForward(page);

  // Notifications: enable the first 'Notification' row (Default template); time must schedule (not '-').
  let notificationRowText = '';
  if (opts.notification !== false) {
    const notificationRow = page
      .getByRole('row')
      .filter({ has: page.getByText('Notification', { exact: true }) })
      .first();
    await expect(notificationRow).toBeVisible({ timeout: 20_000 });
    await notificationRow.getByRole('checkbox').or(notificationRow.getByRole('switch')).first().click();
    await expect(notificationRow).toContainText(/(AM|PM)/); // scheduled datetime, not '-'
    notificationRowText = (await notificationRow.innerText()).replace(/\s+/g, ' ').trim();
  }
  await wizardForward(page);

  // Summary: shows the program; Publish is available.
  await expect(visibleText(page, programId)).toBeVisible({ timeout: 20_000 });
  return { notificationRowText, eventId };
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

export { addProgramToViewFilter, widenEventsDateRange, findEventRow, openDrEventsRow, readWizardEventId } from './events-view';
export { readEventDetail, readEventTableCount, waitForEventDetail, closeEventDetail, type EventDetail } from './events-view';

/**
 * C1 on a saved Draft: the wizard is on the Resources step (`scheduleEventWithNotification` with `stopAt: 'resources'`).
 * Change the Dispatch type (and pick the group / account when needed), continue (Next saves the Draft), go back to the
 * Resources step and return the Dispatch type shown there. Throws on a wizard validation error.
 * A Draft row does not open the event detail dialog (probe-tc08), so the saved scope is confirmed in the wizard.
 */
export async function changeDraftDispatchType(
  page: Page,
  target: DispatchTarget,
  opts: { groupName?: string; accountId?: string } = {},
): Promise<string> {
  await selectDispatchTarget(page, target, opts);
  await wizardForward(page);
  await waitForEventValidation(page);
  await assertNoWizardValidationError(page);
  const dlg = dialog(page);
  await expect(dlg.locator('li.current')).not.toContainText('Resources', { timeout: 20_000 });
  await dlg.locator('button.event-arrow-button').click();
  await expect(dlg.locator('li.current')).toContainText('Resources', { timeout: 20_000 });
  await waitForEventValidation(page);
  const toggle = dlg.locator('button.dropdown-toggle').first();
  await expect(toggle).toContainText(target, { timeout: 20_000 });
  return (await toggle.innerText()).trim();
}

/** Open the N-icon Event Notification Report for an event row (icon has no accessible name — CSS class per preflight). */
export async function openEventNotificationReport(page: Page, eventRow: Locator): Promise<Locator> {
  // The N icon appears only once the event is near its notification time (Idle events have none): fail fast per poll.
  await eventRow.locator('i.fa-circle-n').click({ timeout: 15_000 });
  // Match the dialog TITLE only: the N icon's hover tooltip also says 'Event Notification Report' (strict-mode clash, observed 2026-12-01).
  await expect(page.locator('.modal-title').filter({ hasText: /Event Notification Report/ }).first()).toBeVisible({ timeout: 20_000 });
  return dialog(page);
}

/** Locate the event row on Reports > Events and open its row Actions menu (second-click quirk handled). */
async function openReportsEventActions(page: Page, eventId: string, programId: string): Promise<void> {
  const row = await findEventRow(page, { where: 'reports', programId, eventId }); // saved view handled inside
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
