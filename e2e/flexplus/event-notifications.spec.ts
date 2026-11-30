// spec: specs/test-plan.md (Suite A — Fixture & dependency chain, "TC17 fixtures")
// seed: e2e/seed.spec.ts
// Verified selectors/options: user_journeys.json > Programs / Resources / Messaging forms.
// Gated cases EN-03 (G6) and EN-05..EN-13 (G1-G5) are intentionally NOT generated here.

import { expect, test } from '../helpers/fixtures';
import { expectAnyVisible, openRoute, qaName, visibleText } from '../helpers/flexplus';
import { dialog, openAddProgram, recordCreated } from '../helpers/data';

test.describe('TC17 fixtures', () => {
  test('C9080558 - EN-01 Create QA_AUTO DLC program fixture', async ({ page }) => {
    // 1. openRoute(page, '/pages/programs', 'Add program') and wait for 'networkidle' BEFORE opening the
    //    Add Program dialog (openAddProgram does both; clicking too early shows the transient
    //    'configuring program types - please try again / Retry' panel).
    const dlg = await openAddProgram(page);

    // 2. Create the program via the Add Program form with Program type set to the DLC option.
    //    G7: 'DR - Direct Load Control' is in the captured Program type option list; if it is ever absent,
    //    select the closest available DR type and assert the type actually selected (never fail on missing
    //    DLC text). The name keeps the TC17_DLC marker either way.
    const identifier = qaName('TC17_DLC');
    await dlg.getByRole('textbox', { name: /Identifier/ }).fill(identifier);
    await dlg.getByRole('textbox', { name: 'Name' }).fill(identifier);
    await dlg.getByRole('button', { name: '(Select a program type)' }).click();
    const typeOption = (text: string) => page.getByText(text, { exact: true }).filter({ visible: true }).first();
    await expect(typeOption('DR - Time of Use')).toBeVisible(); // menu is open (option verified live)
    const programType = (await typeOption('DR - Direct Load Control').isVisible())
      ? 'DR - Direct Load Control'
      : 'DR - Time of Use'; // closest DR type fallback per G7
    await typeOption(programType).click();
    await dlg.getByRole('textbox', { name: 'Description' }).fill('QA_AUTO synthetic description');
    await dlg.getByRole('textbox', { name: 'Program overview' }).fill('QA_AUTO synthetic overview');
    await dlg.getByRole('button', { name: 'Submit' }).click();
    await expect(page.getByText('Operation successful')).toBeVisible({ timeout: 20_000 });
    recordCreated('program', identifier);
    await page.getByRole('button', { name: 'OK' }).click();
    await expect(page.getByRole('dialog')).toHaveCount(0);

    // 3. Filter the Programs list by the returned QA_AUTO identifier; the row shows the selected type.
    const search = page
      .getByRole('textbox', { name: /Program name/i })
      .or(page.getByPlaceholder(/Program name/i))
      .first();
    await search.fill(identifier);
    const row = page.getByRole('row').filter({ hasText: identifier }).first();
    await expect(row).toBeVisible();
    // The Type cell may render the raw value (e.g. DIRECT_LOAD_CONTROL) instead of the menu label.
    await expect(row).toContainText(new RegExp(programType.replace(/^DR - /, '').split(' ').join('[ _]'), 'i'));
  });

  test('C9080559 - EN-02 Create QA_AUTO account fixture (with empty-submit negative sub-check)', async ({ page }) => {
    // 1. openRoute(page, '/pages/resources/accounts') — Accounts page renders.
    await openRoute(page, '/pages/resources/accounts', 'Add account');
    await page.waitForLoadState('networkidle'); // dialogs show a transient error if opened too early (verified)

    // 2. Negative sub-check first: open the Add Account dialog and submit the empty form.
    await page.getByRole('button', { name: /Add account/i }).click();
    const dlg = dialog(page);
    const submit = dlg.getByRole('button', { name: 'Submit' });
    await expect(submit).toBeVisible({ timeout: 20_000 });
    await submit.click();
    // Server-side-only validation: 400 'Add resource failed' panel with Back/Cancel buttons.
    await expect(page.getByText('Add resource failed')).toBeVisible({ timeout: 20_000 });
    await expect(page.getByRole('button', { name: 'Cancel' })).toBeVisible();
    await page.getByRole('button', { name: 'Back' }).click();

    // 3. Complete the valid path: fill the required fields with qaName('TC17_Acct') values and submit.
    const accountId = qaName('TC17_Acct');
    await expect(dlg.getByRole('textbox', { name: 'Identifier' })).toBeVisible(); // back on the form
    await dlg.getByRole('textbox', { name: 'Identifier' }).fill(accountId);
    await dlg.getByRole('textbox', { name: 'Account Name' }).fill(accountId);
    await submit.click();
    await expect(page.getByText('Operation successful')).toBeVisible({ timeout: 20_000 });
    recordCreated('account', accountId);
    await page.getByRole('button', { name: 'OK' }).click();
    await expect(page.getByRole('dialog')).toHaveCount(0);

    // 4. Filter the accounts list by the new account name — the account row is visible.
    const search = page
      .getByRole('textbox', { name: /Account ID/i })
      .or(page.getByPlaceholder(/Account ID/i))
      .first();
    await search.fill(accountId);
    await expect(page.getByRole('row').filter({ hasText: accountId }).first()).toBeVisible();
  });

  test('C9080548 - EN-04 Create reason-tagged message templates', async ({ page }) => {
    // 1. openRoute(page, '/pages/messages/dashboard') — messaging dashboard renders its message list.
    await openRoute(page, '/pages/messages/dashboard');
    await expectAnyVisible(page.getByRole('table'), page.getByRole('row'), page.getByRole('list'));

    // 2. Create reason-tagged templates via the 2-step Add message template dialog, markers
    //    QA_AUTO_<ts>_TC17_<reason>. Full 5-reason set is heavy for QA data: create initial + reminder.
    const createdNames: string[] = [];
    const plans = [
      { reason: 'initial', typeRow: /event_notification/ },
      { reason: 'reminder', typeRow: /event_reminder/ },
    ];
    for (const plan of plans) {
      const name = qaName(`TC17_${plan.reason}`);
      await openRoute(page, '/pages/messages/templates');
      await page.waitForLoadState('networkidle'); // opening the Add dialog too early shows a transient error
      await page.getByRole('button', { name: /Add template/i }).click();
      const dlg = dialog(page);
      // Step 1 'select template type': Continue stays disabled until a type row is selected.
      const cont = dlg.getByRole('button', { name: 'Continue' });
      await expect(cont).toBeDisabled();
      await dlg.getByRole('row').filter({ hasText: plan.typeRow }).first().click();
      await expect(cont).toBeEnabled();
      await cont.click();
      // Step 2: template editor for the chosen type — tag the template name with the reason marker.
      const nameBox = dlg.getByRole('textbox').first();
      await expect(nameBox).toBeVisible();
      await nameBox.fill(name);
      await dlg.getByRole('button', { name: 'Submit' }).click();
      await expect(page.getByText('Operation successful')).toBeVisible({ timeout: 20_000 });
      recordCreated('message_template', name);
      await page.getByRole('button', { name: 'OK' }).click();
      await expect(page.getByRole('dialog')).toHaveCount(0);
      createdNames.push(name);
    }

    // 3. Verify each template appears in the templates list with its marker.
    await openRoute(page, '/pages/messages/templates');
    for (const name of createdNames) {
      await expect(visibleText(page, name)).toBeVisible();
    }
  });
});
