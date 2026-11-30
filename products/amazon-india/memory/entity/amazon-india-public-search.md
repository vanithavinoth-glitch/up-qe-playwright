# Amazon India Public Search

- Public Amazon India homepage exposes an accessible searchbox named `Search Amazon.in`.
- Observed searchbox selector: `#twotabsearchtextbox`.
- Searching for `wireless mouse` follows `/s?k=wireless+mouse`.
- The search-results page returns relevant product listings.
- Access should remain public and unauthenticated; CAPTCHA, consent, outage, or region restriction is blocked rather than bypassed.
- Verified RUN-20261125-093600 (`e2e/amazon/bluetooth-speaker-pdp.spec.ts` PASSED): searching `Bluetooth speaker` reaches results with a URL matching `/s?...k=bluetooth+speaker` (case-insensitive); result cards use `[data-component-type="s-search-result"]` and the test opened the first card without “Sponsored”.

## Product detail page (PDP) — verified RUN-20261124-183600 (spec `e2e/amazon/noise-cancelling-headphones-pdp.spec.ts` PASSED; journey UJ-AMZ-002)
- Search `noise cancelling headphones` follows `/s?k=noise+cancelling+headphones`; result cards use `[data-component-type="s-search-result"]`; skip "Sponsored" cards for the first organic result.
- Result title links may carry `target=_blank` — handle the popup page (or strip the target) before asserting the PDP URL (`/dp/`).
- Product title: use `span#productTitle` — assert visible with non-empty text. **STRICT-MODE REGRESSION (verified RUN-20261125-132600): bare `#productTitle` now matches 2 nodes (`span#productTitle` + hidden `input[name="productTitle"]`) and violates strict mode. Always use `span#productTitle`.** Known risk: older passing specs (`bluetooth-speaker-pdp.spec.ts`, `noise-cancelling-headphones-pdp.spec.ts`, `mechanical-keyboard-filter-pdp.spec.ts`) still use bare `#productTitle` and may break on their next run.
- Price: use the visible price via `#corePriceDisplay_desktop_feature_div .a-price-whole` (digits) plus sibling `.a-price-symbol` showing `₹`. **`.a-offscreen` textContent is EMPTY on the PDP — never assert it.**
- Add to Cart: `getByRole('button', { name: 'Add to cart', exact: true })` (unique match `input#add-to-cart-button`). `exact: true` is REQUIRED — non-exact also matches the hidden shortcuts-menu button "Add to cart, shift, option, K". Clicking it is allowed when the case requires it (see Add-to-cart flow below); read-only cases must still only assert visibility.
- Token-efficiency lesson: on amazon pages use targeted eval/find queries via playwright-cli; never take full-page snapshots.

## Rating filter and keyboard PDP — verified UJ-AMZ-003 (RUN-20261124-193945; spec `e2e/amazon/mechanical-keyboard-filter-pdp.spec.ts` PASSED)
- On mechanical-keyboard search results, the **4 Stars & Up** customer-review link is under `#reviewsRefinements`; observed as `locator('#reviewsRefinements').getByRole('link', { name: '4 Stars & Up' })`. The applied URL filter is `rh=p_72%3A1318476031` (`p_72`).
- The passing keyboard PDP spec covers applying that filter, opening the first organic result (which opened a new tab in the observed journey), then read-only visibility checks for a non-empty `#productTitle`, visible price digits and `₹` symbol, and the exact `Add to cart` button. Do not click Add to Cart.
- The first organic result and its price can vary; assert generic visible content, not a fixed product title or price. UJ-AMZ-003 records the selectors and behavior observed for this journey.

## Add-to-cart flow — verified RUN-20261125-132600 (spec `e2e/amazon/portable-ssd-1tb-pdp.spec.ts` PASSED; journey UJ-AMZ-004; TestRail C9078561)
- Search `portable ssd 1tb` follows `/s?k=portable+ssd+1tb&ref=nb_sb_noss`; same result-card and first-non-sponsored pattern as above.
- PDP product link had `target=_blank` again — popup handling (`page.waitForEvent('popup')`) confirmed still required; run all PDP and add-to-cart steps on the popup page object.
- Clicking Add to Cart **navigates in-place** (on the popup/PDP page object) to `https://www.amazon.in/cart/smart-wagon?newItems=<uuid>,1&ref_=sw_refresh` — NOT a side-sheet in this flow.
- Reliable cart-added confirmation asserts: URL `/\/cart\/smart-wagon/`; `getByRole('heading', { name: 'Added to cart' })` (heading level 1); `locator('#nav-cart-count')` has text `'1'` (was `'0'` before the click).
- Caveat (unverified): confirmation may render as a side-sheet in some sessions; only the in-place navigation variant above has been observed and verified.
- No CAPTCHA/robot-check/consent interstitial encountered in this session; the BLOCK-never-bypass rule stands.
