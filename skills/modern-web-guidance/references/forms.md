# Forms

[Controls](#choosing-controls) · [Labels](#labels-and-layout) · [Autofill](#autofill-and-keyboards) · [Validation](#validation) · [Styling](#styling) · [Accounts and payment](#accounts-payment-and-security) · [Names and addresses](#names-and-addresses) · [Multi-page](#multi-page-forms)

## Choosing controls

| Options | Choice | Element |
| :--- | :--- | :--- |
| 1-5 | Single | Radio buttons: every choice is visible |
| 6+ | Single | `<select>` |
| 10+ or dynamic | Single | `<input list>` + `<datalist>` (cannot be styled; screen-reader quirks) |
| Any | Multiple | Checkboxes |

Every control needs a `name`. Group related controls with `<fieldset>` and `<legend>`. A control outside the form can join it with `form="form-id"`. Do not use GET for sensitive data or state changes.

## Labels and layout

- Use a visible `<label for>` above each control, closer to its own input than to the previous group. A placeholder is not a label.
- Link help and error text with `aria-describedby`. Mark required fields clearly.
- Use one column. Text inputs need at least `1rem` (16px) font size, or iOS zooms on focus. Tap targets: at least `48px`.
- Name the action on the submit button ("Save changes").

## Autofill and keyboards

`type` controls validation, `inputmode` the keyboard, and `autocomplete` autofill. Set them together: `type="email" inputmode="email" autocomplete="email"`.

- Do not use `autocomplete="off"` on credential, address, payment, or contact fields: browsers and password managers ignore it there by design. Use the specific token.
- `autocomplete="current-password"` for sign-in, `new-password` for sign-up and password change.
- Do not use `type="number"` for card numbers or ZIP codes; it drops leading zeros and changes on scroll. Use `inputmode="numeric"`.
- Use one field for a card or phone number; split fields break autofill.
- `enterkeyhint` (`next`, `previous`, `done`) labels the Enter key.

```html
<label for="zip">ZIP Code:</label>
<input type="text" id="zip" name="zip" autocomplete="postal-code" inputmode="numeric" pattern="\d{5}">
```

## Validation

| Event | Do |
| :--- | :--- |
| `input` | Only **clear** existing errors |
| `blur` / `focusout` | Check the field and show its error |
| `submit` | Block, and move focus to the error summary or first invalid field |

- Style with `:user-invalid`/`:user-valid`, which match only after interaction, not `:invalid`/`:valid`.
- Use native constraints (`required`, `minlength`, `pattern`) first, and `setCustomValidity` for custom messages. Clear it on `input`, or the field stays invalid:

  ```js
  input.addEventListener('invalid', () => input.setCustomValidity('Please enter exactly 4 digits.'));
  input.addEventListener('input', () => input.setCustomValidity(''));
  ```

- Announce errors added after load with `aria-live`.
- Do not disable the submit button to block invalid input; let users submit and see the errors. Do disable it *after* a valid submission, to prevent double posts.
- Client-side validation is for usability. Always validate on the server, and keep the form working if JS fails.

## Styling

- See [css.md](css.md#form-controls-and-browser-ui) for branded selects, checkboxes, and other controls.
- Input borders need 3:1 contrast.
- To replace a checkbox or radio visually, hide the input with [`.visually-hidden`](accessibility.md#visually-hidden), not `display: none`, which removes it from the accessibility tree. Show focus on the label: `input:focus-visible + .checkbox-label::before { outline: 2px solid #0b57d0; }`.

## Accounts, payment, and security

- Allow pasting into password fields. Offer a show/hide toggle: a `<button type="button">` with an accessible name and `aria-pressed`, and a warning that the password will be visible.
- Use `autocomplete="username"` on the sign-up email field when the email is the login.
- Payment tokens: `cc-number`, `cc-exp`, `cc-csc`. Put the exact amount on the button ("Pay $100").
- Use HTTPS everywhere, CSRF tokens on state-changing requests, and spam protection on open forms. Sanitize user input (for example with DOMPurify) before putting it in the DOM. Avoid inline handlers so a strict CSP works.

```html
<label for="password">Password</label>
<button id="toggle-password" type="button" aria-pressed="false" aria-label="Show password" aria-describedby="toggle-warning">…</button>
<span id="toggle-warning" class="visually-hidden">Warning: this will display your password on the screen.</span>
<input id="password" name="password" type="password" autocomplete="new-password" minlength="8" aria-describedby="password-constraints" required>
<div id="password-constraints">Eight or more characters.</div>
```

## Names and addresses

- Use one name field (`autocomplete="name"`), and do not limit it to Latin characters: `pattern="[\p{L}\.\- ]+"`.
- For international users, use `<textarea autocomplete="street-address">`. If you split the address, use `address-line1`, `address-line2`, `address-level2` (city), and so on. Make postal codes optional.

## Multi-page forms

- Show progress in an `<ol>` with `aria-current="step"`, and let users go back without losing data.
- Keep inputs and buttons clear of the on-screen keyboard, for example with `scroll-padding`.

Test with the keyboard and on real devices. Track completion and drop-off, but never put personal data in analytics events.
