Perfect 👌 Here’s your polished **final README** with the missing sections added and fully consistent with your TOC:

````markdown
# React UI Component Library

A reusable and accessible React component library built with **TypeScript**.  
Includes **Button**, **Input**, **Modal**, and **Card** components with responsive design and **Storybook** documentation.

---

## Table of Contents

- [Installation](#installation)
- [Setup](#setup)
- [Available Components](#available-components)
  - [Button](#button)
  - [Input](#input)
  - [Modal](#modal)
  - [Card](#card)
- [Usage](#usage)
- [Storybook](#storybook)
- [Accessibility](#accessibility)
- [Testing](#testing)
- [Deployment](#deployment)
- [Future Improvements](#future-improvements)

---

## Installation

Instructions to install the library:

```bash
npm install my-react-ui-library
# or
yarn add my-react-ui-library
```
````

---

## Setup

After installing, import the components into your project:

```tsx
import { Button, Input, Modal, Card } from "my-react-ui-library";
```

---

## Available Components

### Button

The `Button` component is a reusable and customizable button for your UI.

#### Props

| Prop       | Type                                                | Default     | Description                          |
| ---------- | --------------------------------------------------- | ----------- | ------------------------------------ |
| children   | `React.ReactNode`                                   | —           | Content inside the button            |
| variant    | `"primary" \| "secondary" \| "danger" \| "outline"` | `"primary"` | Button style variant                 |
| size       | `"small" \| "medium" \| "large"`                    | `"small"`   | Button size                          |
| onClick    | `() => void`                                        | —           | Click handler                        |
| loading    | `boolean`                                           | `false`     | Show spinner and disable interaction |
| startIcon  | `React.ReactNode`                                   | —           | Icon displayed on the left           |
| endIcon    | `React.ReactNode`                                   | —           | Icon displayed on the right          |
| shape      | `"rounded" \| "square" \| "pill"`                   | `"square"`  | Button shape                         |
| fullWidth  | `boolean`                                           | `false`     | Stretch button to container width    |
| fullHeight | `boolean`                                           | `false`     | Stretch button height                |

#### Example

```tsx
<Button variant="primary" size="medium" onClick={() => alert("Clicked")}>
  Click Me
</Button>
```

---

### Input

The `Input` component is a reusable input field with support for labels, validation, and different sizes.

#### Props

| Prop        | Type                                               | Default   | Description                  |
| ----------- | -------------------------------------------------- | --------- | ---------------------------- |
| label       | `string`                                           | —         | Optional visible label       |
| type        | `"text" \| "password" \| "email" \| "number"`      | `"text"`  | Input type                   |
| placeholder | `string`                                           | —         | Placeholder text             |
| value       | `string`                                           | —         | Controlled value             |
| onChange    | `(e: React.ChangeEvent<HTMLInputElement>) => void` | —         | Change handler               |
| disabled    | `boolean`                                          | `false`   | Disable input                |
| required    | `boolean`                                          | `false`   | Required field               |
| error       | `string`                                           | —         | Error message                |
| success     | `boolean`                                          | `false`   | Success border state         |
| fullWidth   | `boolean`                                          | `false`   | Stretch input to full width  |
| fullHeight  | `boolean`                                          | `false`   | Stretch input to full height |
| size        | `"small" \| "medium" \| "large"`                   | `"small"` | Size of the input            |

#### Example

```tsx
<Input label="Username" placeholder="Enter username" size="medium" />
```

---

### Modal

The `Modal` component is used to display content in an overlay dialog with customizable placement and alignment.

#### Props

| Prop      | Type                            | Default           | Description                         |
| --------- | ------------------------------- | ----------------- | ----------------------------------- |
| isOpen    | `boolean`                       | —                 | Show or hide modal                  |
| onClose   | `() => void`                    | —                 | Function to close modal             |
| children  | `React.ReactNode`               | —                 | Modal content                       |
| placement | `"top" \| "middle" \| "bottom"` | `"middle"`        | Vertical placement                  |
| align     | `"start" \| "middle" \| "end"`  | `"middle"`        | Horizontal alignment                |
| closeIcon | `React.ReactNode`               | —                 | Optional custom close icon          |
| title     | `string`                        | `"Dialog window"` | Accessible title for screen readers |

#### Example

```tsx
<Modal
  isOpen={true}
  onClose={() => console.log("Closed")}
  placement="top"
  align="middle"
>
  <p>This is the modal content</p>
</Modal>
```

---

### Card

The `Card` component is used to display content in a structured container, with optional border styles, sizes, and side images.

#### Props

| Prop      | Type                                                               | Default    | Description                 |
| --------- | ------------------------------------------------------------------ | ---------- | --------------------------- |
| children  | `React.ReactNode`                                                  | —          | Content inside the card     |
| border    | `"solid" \| "dash"`                                                | —          | Border style                |
| size      | `"extra-small" \| "small" \| "medium" \| "large" \| "extra-large"` | `"medium"` | Card width                  |
| side      | `boolean`                                                          | `false`    | Display image on side       |
| imageFull | `boolean`                                                          | `false`    | Full-width image background |

#### Sub-components

- `CardTitle`
- `CardBody`
- `CardActions`
- `CardImage`

#### Example

```tsx
<Card size="medium" border="solid">
  <CardTitle>Title</CardTitle>
  <CardBody>Body content</CardBody>
  <CardActions>
    <button>Cancel</button>
    <button>Save</button>
  </CardActions>
</Card>
```

---

## Usage

Import and use components in your React app:

```tsx
import { Button, Input, Modal, Card } from "my-react-ui-library";
```

---

## Storybook

You can view and interact with all components in **Storybook**, with props controls, variants, and accessibility checks.

#### Start Storybook

```bash
npm run storybook
```

---

## Accessibility

All components are built with accessibility in mind:

- **Interactive elements** have ARIA labels or roles.
- **Inputs** include `aria-label` or `label`.
- **Modals** have `role="dialog"` and `aria-labelledby`.
- **Buttons** support `aria-busy` and `aria-disabled` for loading/disabled states.

---

## Testing

Run unit and integration tests with Vitest:

```bash
npm run test
```

Target: **80%+ coverage** for all components, including accessibility features.

---

## Deployment

Build and publishing the library:

#### Build the library

```bash
npm run build
```

---

## Future Improvements

- Add more components (Dropdown, Tooltip, Tabs)
- Dark mode support
- Theming system with styled tokens
- CI/CD integration for automated publishing

```

---


```
