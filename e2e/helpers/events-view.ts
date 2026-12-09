import { expect, type Locator, type Page } from '@playwright/test';
import { openRoute, visibleText } from './flexplus';

/**
 * Events-view helper: find a specific event row on DR Management > Events or Reports > Events.
 *
 * Why this exists (lessons.md L3, L4, L14): both pages keep a SAVED VIEW (program filter + date range) that is applied
 * by a late page load and can reset a change made too early; a fresh QA_AUTO program is never in the saved filter.
 * Identify things by ID, never by position: programs by their QA_AUTO_ id, events by the event id that the wizard
 * shows in its header as soon as the draft exists (`readWizardEventId`). Do not parse the first token of a list row.
 */
function escapeRegExp(value: string): string {
  return value.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}
function dialog(page: Page): Locator {
  return page.locator('[role=dialog]').filter({ visible: true }).first();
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

/**
 * Widen the current Events view's date range to 'Next 3 Days' (today onward) so today's event is inside it. ('One Month' ends at today 00:00 and hides a late-today event: observed 2026-12-01.)
 * The Events tables are date-scoped and the saved view can keep a stale range from an earlier day
 * (RUN-20261201-082800: range pinned to Nov 30, 2026 showed 'No events found' for a Dec 1 event).
 * Controls per archived preflight (RUN-20261130-124700): the date text is a 'dayRange' span with no
 * accessible name (CSS class, same precedent as i.fa-circle-n); clicking it opens the 'Select range'
 * dialog (One Month / This Week / Last 3 Days / Today / Next 3 Days / Custom) with a 'Set range'
 * button. Read-only view preference; idempotent. No-op if the view exposes no date-range control
 * (the caller's row assertion still runs and fails loudly if the row is genuinely missing).
 */
export async function widenEventsDateRange(page: Page): Promise<void> {
  const dateText = page.locator('.dayRange').filter({ visible: true }).first();
  if (!(await dateText.isVisible().catch(() => false))) return;
  await dateText.click();
  const setRange = page.getByRole('button', { name: /^Set range$/i }).filter({ visible: true }).first();
  await expect(setRange).toBeVisible({ timeout: 20_000 });
  await page.getByText('Next 3 Days', { exact: true }).filter({ visible: true }).first().click();
  await setRange.click();
  await expect(setRange).toBeHidden({ timeout: 20_000 });
}

/**
 * Make `row` visible on an events table page (DR Management > Events, Reports > Events) whose saved view
 * (program filter + date range) may hide a fresh QA_AUTO program. The table loads after the saved view is applied
 * and a late load can RESET a filter change made too early (observed 2026-12-01 on both pages: header went back to
 * 'N selected programs' and the row vanished although the event exists). So: let the table settle, then add the
 * program, verify the selected-programs count really went up, widen the date range if still hidden, and retry.
 * Works for any saved-view table: DR Management > Programs / Events and Reports > Events.
 * Throws nothing itself: the caller's own `expect(row)` reports the final failure.
 */
export async function revealRow(page: Page, row: Locator, programId: string): Promise<void> {
  const header = page.getByText(/\d+ selected programs/).filter({ visible: true }).first();
  await expect(header).toBeVisible({ timeout: 30_000 });
  const selectedCount = async (): Promise<number> => Number((await header.innerText()).match(/(\d+) selected/)![1]);
  const isThere = async (timeout: number): Promise<boolean> => row.waitFor({ state: 'visible', timeout }).then(() => true, () => false);
  // Only VISIBLE rows count (other tabs keep hidden tables); a timeout here never fails the run.
  await expect(page.getByRole('row').filter({ visible: true }).nth(1).or(page.getByText(/No (events|programs)\b.*found/i).filter({ visible: true })).first())
    .toBeVisible({ timeout: 20_000 })
    .catch(() => undefined);
  await page.waitForTimeout(1_500);
  for (let attempt = 0; attempt < 3 && !(await isThere(5_000)); attempt++) {
    const before = await selectedCount();
    await addProgramToViewFilter(page, programId);
    await page.waitForTimeout(3_000);
    if ((await selectedCount()) <= before) continue; // the add was reset by a late load: try again
    if (!(await isThere(5_000))) {
      await widenEventsDateRange(page); // saved range may exclude today's event
      await page.waitForTimeout(3_000);
    }
  }
}

export type EventsPage = 'dr' | 'reports';

/**
 * Open an events page and return the visible row of ONE event, fixing the saved view as needed.
 *  - where 'dr': DR Management > Events (route /pages/drdispatch-v2/dr, Events tab). Row = event id when given, else the program id.
 *  - where 'reports': Reports > Events (route /pages/reports/events). Needs `eventId`; it is typed in the 'Event ID' search first.
 * Both pages: the program is added to the 'N selected programs' filter (count verified), the date range is widened to today onward
 * ('Next 3 Days'), and the lookup retries; see `revealEventRow`. Throws (via expect) if the row is genuinely not there.
 */
export async function findEventRow(
  page: Page,
  opts: { where: EventsPage; programId: string; eventId?: string },
): Promise<Locator> {
  const { where, programId, eventId } = opts;
  if (where === 'reports') {
    if (!eventId) throw new Error('findEventRow(reports) needs the eventId');
    await openRoute(page, '/pages/reports/events');
    await page.waitForLoadState('networkidle', { timeout: 60_000 }).catch(() => undefined);
    await page.getByPlaceholder('Event ID').fill(eventId);
    await page.keyboard.press('Enter');
  } else {
    await openRoute(page, '/pages/drdispatch-v2/dr');
    await page.waitForLoadState('networkidle', { timeout: 60_000 }).catch(() => undefined);
    await visibleText(page, 'Events').click();
  }
  const row = page.getByRole('row', { name: new RegExp(escapeRegExp(eventId ?? programId)) }).first();
  await revealRow(page, row, programId);
  await expect(row).toBeVisible({ timeout: 30_000 });
  return row;
}

/** DR Management > Events row for the program (or for `eventId` when given). Kept for existing callers. */
export async function openDrEventsRow(page: Page, programId: string, eventId?: string): Promise<Locator> {
  return findEventRow(page, { where: 'dr', programId, eventId });
}

/**
 * Read the event id from the Schedule Event wizard header ("Event ID: H6X1U"), which appears once the draft exists
 * (after answering 'Create Draft Event?' with Yes). Use this instead of reading a list row.
 */
export async function readWizardEventId(page: Page): Promise<string> {
  let id = '';
  await expect
    .poll(
      async () => {
        const text = (await dialog(page).innerText().catch(() => '')).replace(/\s+/g, ' ');
        id = text.match(/Event ID\s*:?\s*([A-Z0-9]{4,10})\b/)?.[1] ?? '';
        return id;
      },
      { message: 'the wizard header must show "Event ID: <id>" once the draft exists', timeout: 20_000 },
    )
    .not.toBe('');
  return id;
}

export interface EventDetail {
  /** Every label/value row of the dialog, label as shown (for example 'Dispatch type', '# Targeted resources'). */
  fields: Record<string, string>;
  dispatchType: string;
  targetedResources: string;
  targetedGroups: string;
  /** The open event dialog (call `closeEventDetail` when done). */
  dialog: Locator;
}

/**
 * Read the "Status" and "Targeted resources" cells of an event's row in the DR Management > Events table.
 * The count is a COLUMN of that table (observed 2026-12-03: event with 3 subscribed accounts shows 3). The Program
 * Details > Events detail dialog has no targeted-resources row at all, so a count must be read here. The cell is empty
 * while the event is a Draft or before the app has calculated it (asynchronous, SME: about two minutes).
 */
export async function readEventTableCount(
  page: Page,
  programId: string,
  eventId: string,
): Promise<{ status: string; targetedResources: string }> {
  const row = await findEventRow(page, { where: 'dr', programId, eventId });
  const clean = (t: string): string => t.replace(/\s+/g, ' ').trim();
  const headers = (await row.locator('xpath=ancestor::table[1]').locator('th').allInnerTexts()).map(clean);
  const cells = (await row.locator('td').allInnerTexts()).map(clean);
  const at = (pattern: RegExp): string => {
    const i = headers.findIndex((h) => pattern.test(h));
    return i >= 0 ? (cells[i] ?? '') : '';
  };
  return { status: at(/^status$/i), targetedResources: at(/^targeted resources$/i) };
}

/**
 * Open a PUBLISHED event's read-only detail dialog: Program Details > Events tab > click the event id cell
 * (`targetedResources` comes from the DR Management Events table column, see `readEventTableCount`; the dialog has no such row)
 * (route /pages/programs/program_details/<programId>). Draft rows do not open it (probe-tc08). The dialog is left open.
 * Label variants seen in the app ('Dispatch type', 'Resource dispatch type'; '# Targeted resources'; 'Targeted group(s)')
 * are matched by pattern.
 */
export async function readEventDetail(page: Page, programId: string, eventId: string): Promise<EventDetail> {
  const tableCount = await readEventTableCount(page, programId, eventId).catch(() => ({ status: '', targetedResources: '' }));
  await openRoute(page, `/pages/programs/program_details/${programId}`);
  await page.waitForLoadState('networkidle', { timeout: 60_000 }).catch(() => undefined);
  await page.getByText('Events', { exact: true }).filter({ visible: true }).first().click();
  const cell = page.getByRole('cell', { name: eventId, exact: true }).filter({ visible: true }).first();
  await expect(cell, `Program Details > Events must list event ${eventId}`).toBeVisible({ timeout: 30_000 });
  await cell.click();
  const dlg = dialog(page);
  await expect(dlg.getByText(/Dispatch type/i).first()).toBeVisible({ timeout: 20_000 });
  const rows = await dlg.evaluate((el) =>
    Array.from(el.querySelectorAll('tr')).map((tr) =>
      Array.from(tr.querySelectorAll('td,th')).map((c) => (c.textContent ?? '').replace(/\s+/g, ' ').trim()),
    ),
  );
  const fields: Record<string, string> = {};
  for (const [label, ...rest] of rows) if (label) fields[label] = rest.join(' ').trim();
  const pick = (pattern: RegExp): string => {
    const key = Object.keys(fields).find((k) => pattern.test(k));
    return key ? fields[key] : '';
  };
  return {
    fields,
    dispatchType: pick(/dispatch type/i),
    targetedResources: pick(/targeted resources/i) || tableCount.targetedResources,
    targetedGroups: pick(/targeted group/i),
    dialog: dlg,
  };
}

/** Close the event detail dialog opened by `readEventDetail`. */
export async function closeEventDetail(page: Page): Promise<void> {
  const dlg = dialog(page);
  await dlg.getByRole('button', { name: /close|×/i }).first().click();
  await expect(dlg).toBeHidden({ timeout: 10_000 });
}

/**
 * Re-read the event detail until `ready(detail)` is true. For values the app calculates asynchronously after Publish
 * (# Targeted resources: SME says 'a couple of minutes'). Never assert right after Publish; poll up to `timeoutMs`
 * (default 3 min), reopening the dialog each time. Returns the ready detail (dialog open) and the time spent here.
 */
export async function waitForEventDetail(
  page: Page,
  programId: string,
  eventId: string,
  ready: (detail: EventDetail) => boolean,
  opts: { timeoutMs?: number; intervalMs?: number } = {},
): Promise<{ detail: EventDetail; waitedMs: number }> {
  const timeoutMs = opts.timeoutMs ?? 180_000;
  const intervalMs = opts.intervalMs ?? 10_000;
  const started = Date.now();
  let lastFields: Record<string, string> = {};
  let lastError = '';
  for (;;) {
    try {
      const detail = await readEventDetail(page, programId, eventId);
      lastFields = detail.fields;
      if (ready(detail)) return { detail, waitedMs: Date.now() - started };
      await closeEventDetail(page);
    } catch (error) {
      lastError = (error as Error).message.split('\n')[0];
    }
    if (Date.now() - started + intervalMs > timeoutMs) break;
    await page.waitForTimeout(intervalMs);
  }
  throw new Error(
    `Event ${eventId} detail did not reach the expected state within ${Math.round(timeoutMs / 1000)} s. ` +
      `Last fields: ${JSON.stringify(lastFields)}${lastError ? `; last error: ${lastError}` : ''}`,
  );
}
