Perfect 👍 Here’s a **`docs/testing-guide.md`** in one complete Markdown block:

````markdown
# Testing Guide – Component Library

This document explains how the **Button, Input, Modal, and Card** components were tested to ensure correctness, accessibility, and reliability.

---

## 1. Testing Strategy

### Types of Tests

1. **Unit Tests**

   - Verify each component’s props, rendering, and event handling.
   - Example: Button click triggers `onClick`.

2. **Integration Tests**

   - Test user flows across multiple components.
   - Example: Modal opens with a Button, Input is focusable, Modal closes with `Esc`.

3. **Accessibility Tests**

   - Check ARIA attributes, keyboard navigation, and focus management.
   - Run automated tools (axe, Storybook A11y addon).

4. **Snapshot Tests**
   - Ensure UI does not change unexpectedly.
   - Run on core components after styling changes.

---

## 2. Tools & Frameworks

- **Vitest** – Unit & integration test runner.
- **React Testing Library (RTL)** – For testing components via user interactions.
- **Storybook Accessibility Addon** – Visual a11y checks.
- **axe-core / jest-axe** – Automated accessibility testing.
- **Testing Library User Events** – Simulate keyboard & mouse events.

---

## 3. Example Test Cases

### Button

- ✅ Renders with correct label.
- ✅ Calls `onClick` when clicked.
- ✅ Disabled button does not trigger `onClick`.
- ✅ Supports keyboard activation (Enter/Space).

### Input

- ✅ Renders with label and placeholder.
- ✅ Accepts and updates user input.
- ✅ Shows error message with `aria-invalid`.
- ✅ Accessible with `Tab` navigation.

### Modal

- ✅ Opens when trigger button is clicked.
- ✅ Focuses on the first interactive element when opened.
- ✅ Traps focus inside modal.
- ✅ Closes on `Esc` or close button.
- ✅ Restores focus to trigger button after closing.

### Card

- ✅ Renders children correctly.
- ✅ Supports nested components (Button, Input).
- ✅ Accessible with semantic markup.

---

## 4. Test Coverage Goals

- Minimum **80% test coverage** across:
  - Statements
  - Branches
  - Functions
  - Lines

---

## 5. Running Tests

Run all tests:

```bash
npm run test
```
````

Run with coverage:

```bash
npm run test:coverage
```

Run accessibility tests:

```bash
npm run test:a11y
```

---

## 6. Continuous Testing

- **Pre-commit hook** runs unit tests.
- **CI/CD pipeline** includes:

  - Build check
  - Test execution
  - Linting & formatting
  - Accessibility audit

---

## Conclusion

By combining **unit, integration, accessibility, and snapshot tests**, this component library achieves:

- **Robustness** (fewer runtime errors),
- **Accessibility compliance** (usable by all users),
- **Confidence** in future changes with reliable test coverage.

```

```
