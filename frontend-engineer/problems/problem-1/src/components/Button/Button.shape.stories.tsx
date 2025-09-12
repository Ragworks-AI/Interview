import { type StoryFn } from "@storybook/react";
import Button from "./Button";

export default {
  title: "Button/Shapes",
  component: Button,
  parameters: {
    layout: "centered",
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Button> = (args) => <Button {...args} />;

// Rounded Button
export const Rounded = Template.bind({});
Rounded.args = {
  shape: "rounded",
  children: "Rounded Button",
};

// Square Button
export const Square = Template.bind({});
Square.args = {
  shape: "square",
  children: "Square Button",
};

// Pill Button
export const Pill = Template.bind({});
Pill.args = {
  shape: "pill",
  children: "Pill Button",
};
