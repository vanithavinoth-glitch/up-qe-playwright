# Procedural Memory: QA Pipeline Standards

## Locator Strategy (Strict Priority)
1. `getByRole()`
2. `getByLabel()`
3. `getByPlaceholder()`
4. `getByText()`
5. `getByTestId()`

## Healer Guardrails
- Only repair broken selectors, timeouts, or navigation waits.
- NEVER delete or weaken `expect()` assertions to force a passing test.

## TestRail Mapping Rules
- Every test case must map to: `Title`, `Preconditions`, `Steps`, `Expected Result`, `Priority`, and `Module`.
- Prefix generated Playwright test titles with the approved TestRail ID (e.g., `C101 - Verify login`).


## Test Plan Design Scope
- Do NOT limit test plans to read-only checks.
- For every discovered creation, configuration, or dispatch workflow (such as Creating a Program or Triggering a Dispatch), generate complete end-to-end positive, negative, and validation test cases covering form inputs, submission, and resulting state verification.

## Product-specific rules
Spec structure, banned patterns, selectors and environment facts for the active product are in its `standards` file (see `products/<id>/product.json`). Read that file together with this one.
