# Accessibility Guidelines – Component Library

This document outlines the accessibility (a11y) features and best practices applied to the components in **Problem-1: Component Library Development**.  
The goal is to ensure components are usable by **all users**, including those relying on assistive technologies.

---

## General Principles

- All interactive components are **keyboard navigable** (`Tab`, `Shift+Tab`, `Enter`, `Space`, `Esc`).
- Proper use of **ARIA attributes** where semantic HTML is not sufficient.
- Support for **screen readers** with `aria-label`, `aria-describedby`, and `aria-labelledby`.
- Color choices respect **WCAG AA contrast ratios** (minimum 4.5:1 for text).
- Focus states are **visible and distinguishable**.

---

## Component Accessibility Details

### 1. Button

- Uses semantic `<button>` element by default.
- Supports `aria-disabled` when `disabled={true}`.
- Accessible label is provided via button text or `aria-label`.
- Keyboard support:
  - `Enter` or `Space` triggers button action.

### 2. Input

- Uses native `<input>` and `<label>` for correct screen reader support.
- `id` and `htmlFor` link ensures label is read by assistive tech.
- Validation states:
  - `aria-invalid="true"` when error present.
  - `aria-describedby` points to error/help text.
- Keyboard support:
  - `Tab` focuses input, `Shift+Tab` reverses navigation.

### 3. Modal

- Uses `role="dialog"` with `aria-modal="true"`.
- Focus trap ensures users cannot tab outside modal while it is open.
- `Esc` key closes modal for quick navigation.
- Initial focus is set on the first interactive element inside the modal.
- `aria-labelledby` for modal title, `aria-describedby` for modal body.

### 4. Card

- Uses semantic `<section>` or `<article>` where appropriate.
- Titles use heading tags (`<h2>` or `<h3>`) for hierarchy.
- Interactive elements inside cards (like buttons) follow their own accessibility rules.

---

## Keyboard Navigation Summary

| Key             | Action                                       |
| --------------- | -------------------------------------------- |
| **Tab**         | Move to next focusable element               |
| **Shift+Tab**   | Move to previous focusable element           |
| **Enter/Space** | Activate button, submit form, toggle element |
| **Esc**         | Close modal/dialog                           |

---

## Testing Accessibility

- **Screen reader testing**: NVDA, VoiceOver, JAWS.
- **Keyboard-only testing**: Ensure no mouse needed.
- **Automated tools**: axe-core, Lighthouse Accessibility audit.
- **Color contrast check**: WebAIM Contrast Checker.

---

## Conclusion

By following these practices:

- Components are **inclusive and usable** by diverse users.
- Meet industry accessibility standards (**WCAG 2.1 AA**).
- Ready for integration into real-world applications with strong accessibility compliance.
