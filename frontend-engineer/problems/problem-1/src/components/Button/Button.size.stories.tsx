import { type StoryFn } from "@storybook/react";
import Button from "./Button";

export default {
  title: "Button/Size",
  component: Button,
  parameters: {
    layout: "centered",
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Button> = (args) => <Button {...args} />;

// Small Button
export const Small = Template.bind({});
Small.args = {
  size: "small",
  children: "Small Button",
};

// Medium Button
export const Medium = Template.bind({});
Medium.args = {
  size: "medium",
  children: "Medium Button",
};

// Large Button
export const Large = Template.bind({});
Large.args = {
  size: "large",
  children: "Large Button",
};
