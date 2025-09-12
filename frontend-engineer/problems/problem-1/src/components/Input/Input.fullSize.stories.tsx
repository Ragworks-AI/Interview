import { type StoryFn } from "@storybook/react";
import Input from "./Input";

export default {
  title: "Input/FullSize",
  component: Input,
  parameters: {
    layout: "centered", // <-- This is what you're asking about
  },
  tags: ["autodocs"],
};

const Template: StoryFn<typeof Input> = (args) => (
  <div style={{ width: "300px", height: "100px", padding: "16px" }}>
    <Input {...args} />
  </div>
);

export const FullWidthInput = Template.bind({});
FullWidthInput.args = {
  size: "medium",
  placeholder: "Enter your text",
  type: "text",
  fullWidth: true,
};

export const FullHeightInput = Template.bind({});
FullHeightInput.args = {
  size: "medium",
  placeholder: "Enter your text",
  type: "text",
  fullHeight: true,
};
