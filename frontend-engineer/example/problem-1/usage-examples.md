Perfect 👍 Here’s the **`examples/problem-1/usage-examples.md`** in one clean Markdown block:

````markdown
# Usage Examples – Problem 1: Component Library

This file demonstrates example usage of the reusable components built for **Problem-1: Component Library Development**.  
Each example shows how to import and use the component with various props.

---

## 1. Button

### Variants & Sizes

```tsx
import { Button } from "@/components";

<Button variant="primary" size="medium">Primary</Button>
<Button variant="secondary" size="large">Secondary</Button>
<Button variant="outline" size="small">Outline</Button>
```
````

### With Icons

```tsx
import { Button } from "@/components";
import { Plus, Trash } from "lucide-react";

<Button startIcon={<Plus />}>Add Item</Button>
<Button endIcon={<Trash />} variant="danger">Delete</Button>
```

### Loading & Disabled

```tsx
<Button loading>Loading...</Button>
<Button disabled>Disabled</Button>
```

---

## 2. Input

### Basic Input

```tsx
import { Input } from "@/components";

<Input label="Username" placeholder="Enter username" />
<Input type="password" label="Password" placeholder="Enter password" />
```

### Validation States

```tsx
<Input placeholder="Email" error="Invalid email address" />
<Input placeholder="Name" success />
```

### Sizes & Full Width

```tsx
<Input size="small" placeholder="Small input" />
<Input size="large" placeholder="Large input" fullWidth />
```

---

## 3. Modal

### Basic Modal

```tsx
import { useState } from "react";
import { Modal, Button } from "@/components";

const Example = () => {
  const [open, setOpen] = useState(false);

  return (
    <>
      <Button onClick={() => setOpen(true)}>Open Modal</Button>
      <Modal isOpen={open} onClose={() => setOpen(false)} title="Example Modal">
        <p>This is modal content</p>
      </Modal>
    </>
  );
};
```

### Modal with Form

```tsx
<Modal isOpen={true} onClose={() => {}} title="Login">
  <Input placeholder="Username" />
  <Input type="password" placeholder="Password" />
  <Button variant="primary">Login</Button>
</Modal>
```

### Placement & Alignment

```tsx
<Modal
  isOpen={true}
  onClose={() => {}}
  placement="top"
  align="end"
  title="Top Right Modal"
>
  <p>Content aligned to top-right</p>
</Modal>
```

---

## 4. Card

### Basic Card

```tsx
import {
  Card,
  CardTitle,
  CardBody,
  CardActions,
  CardImage,
  Button,
} from "@/components";

<Card border="solid" size="large">
  <CardImage src="/avatar.jpg" alt="User" />
  <CardTitle>User Profile</CardTitle>
  <CardBody>
    <p>This is an example of a reusable card component.</p>
  </CardBody>
  <CardActions>
    <Button variant="primary">Follow</Button>
    <Button variant="secondary">Message</Button>
  </CardActions>
</Card>;
```

### Side Card

```tsx
<Card side>
  <CardImage src="/photo.jpg" alt="Example" />
  <CardBody>
    <CardTitle>Side Layout</CardTitle>
    <p>Image aligned to the side.</p>
  </CardBody>
</Card>
```

---

## Summary

- **Button**: Variants, icons, sizes, loading/disabled
- **Input**: Label, validation, sizes, full width
- **Modal**: Placement, alignment, accessibility, forms
- **Card**: Borders, sizes, side layout, with actions

These examples cover the most common usage scenarios and can be extended for production use.

```

Do you also want me to prepare a **problem-2 usage-examples.md** in the same style once you start the e-commerce dashboard?
```
