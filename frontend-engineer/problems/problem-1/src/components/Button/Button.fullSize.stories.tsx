import { type StoryFn } from "@storybook/react";
import Button from "./Button";

export default {
  title: "Button/Full Size",
  component: Button,
  parameters: {
    layout: "centered",
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Button> = (args) => <Button {...args} />;

// Full Width Button
export const FullWidth = Template.bind({});
FullWidth.args = {
  fullWidth: true,
  children: "Full Width Button",
};

// Full Height Button
export const FullHeight = Template.bind({});
FullHeight.args = {
  fullHeight: true,
  children: "Full Height Button",
};
