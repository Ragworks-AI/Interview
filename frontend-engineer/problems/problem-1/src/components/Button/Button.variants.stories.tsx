import { type StoryFn } from "@storybook/react";
import Button from "./Button";

export default {
  title: "Button/Variants",
  component: Button,
  parameters: {
    layout: "centered",
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Button> = (args) => <Button {...args} />;

// Primary Button
export const Primary = Template.bind({});
Primary.args = {
  variant: "primary",
  children: "Primary Button",
};

// Secondary Button
export const Secondary = Template.bind({});
Secondary.args = {
  variant: "secondary",
  children: "Secondary Button",
};

// Danger Button
export const Danger = Template.bind({});
Danger.args = {
  variant: "danger",
  children: "Danger Button",
};

// Outline Button
export const Outline = Template.bind({});
Outline.args = {
  variant: "outline",
  children: "Outline Button",
};

// Disabled Button
export const Disabled = Template.bind({});
Disabled.args = {
  disabled: true,
  children: "Disabled Button",
};

// Loading Button
export const Loading = Template.bind({});
Loading.args = {
  loading: true,
  variant: "secondary",
  children: "Loading Button",
};
