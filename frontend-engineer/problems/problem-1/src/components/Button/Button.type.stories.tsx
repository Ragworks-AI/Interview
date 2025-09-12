import { type StoryFn } from "@storybook/react";
import Button from "./Button";

export default {
  title: "Button/Types",
  component: Button,
  parameters: {
    layout: "centered",
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Button> = (args) => <Button {...args} />;

// Simple Button
export const Simple = Template.bind({});
Simple.args = {
  buttonType: "button",
  children: "Simple Button",
};

// Submit Button
export const Submit = Template.bind({});
Submit.args = {
  buttonType: "submit",
  children: "Submit Button",
};

// Reset Button
export const Reset = Template.bind({});
Reset.args = {
  buttonType: "reset",
  children: "Reset Button",
};
