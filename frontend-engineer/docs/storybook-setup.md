Here’s a complete **`docs/storybook-setup.md`** in one Markdown block:

````markdown
# Storybook Setup Guide

This document explains how Storybook was configured for the **Component Library** project, along with addons, usage, and best practices.

---

## 1. Installation

Install Storybook using the official CLI:

```bash
npx storybook@latest init
```
````

This sets up Storybook in the project with a default configuration.

---

## 2. Configuration

Storybook configuration files live in `.storybook/`.

### `.storybook/main.ts`

Defines addons, stories location, and framework.

```ts
import type { StorybookConfig } from "@storybook/react-vite";

const config: StorybookConfig = {
  stories: ["../src/components/**/*.stories.@(js|jsx|ts|tsx)"],
  addons: [
    "@storybook/addon-essentials",
    "@storybook/addon-a11y",
    "@storybook/addon-interactions",
  ],
  framework: {
    name: "@storybook/react-vite",
    options: {},
  },
  docs: {
    autodocs: "tag",
  },
};
export default config;
```

### `.storybook/preview.ts`

Sets global parameters and decorators.

```ts
import type { Preview } from "@storybook/react";

const preview: Preview = {
  parameters: {
    actions: { argTypesRegex: "^on.*" },
    controls: {
      matchers: {
        color: /(background|color)$/i,
        date: /Date$/,
      },
    },
    layout: "centered",
  },
};

export default preview;
```

---

## 3. Addons Used

- **@storybook/addon-essentials**

  - Docs, controls, actions, viewport, backgrounds, etc.

- **@storybook/addon-a11y**

  - Accessibility checks inside Storybook.

- **@storybook/addon-interactions**

  - Simulates user interactions (clicks, typing).

- **storybook-addon-designs** _(optional)_

  - Embed Figma/Sketch designs.

---

## 4. Writing Stories

Each component has its own story file (`.stories.tsx`).

### Example: Button with Icons

```tsx
import Button from "./Button";
import ViteLogo from "/vite.svg";

export default {
  title: "Button/With Icons",
  component: Button,
  parameters: { layout: "centered" },
  tags: ["autodocs"],
};

export const IconAtBeginning = () => (
  <Button startIcon={<img src={ViteLogo} alt="vite logo" />}>Vite Icon</Button>
);

export const IconAtEnd = () => (
  <Button endIcon={<img src={ViteLogo} alt="vite logo" />}>Vite Icon</Button>
);
```

---

## 5. Running Storybook

Start development server:

```bash
npm run storybook
```

Build static Storybook site:

```bash
npm run build-storybook
```

---

## 6. Best Practices

- Write **one story per component variation** (size, type, state).
- Use **controls** (`argTypes`) for live prop editing.
- Document accessibility behavior (e.g., keyboard navigation).
- Group stories logically (`Button/Variants`, `Input/States`).
- Keep stories simple and focused on **one behavior**.

---

## Conclusion

Storybook provides:

- **Interactive docs** for every component,
- **Live prop editing** with controls,
- **Accessibility validation**,
- A **shared UI library** reference for developers and designers.

This setup ensures the component library is **documented, testable, and accessible**.

```

```
