import { type StoryFn } from "@storybook/react";
import Input from "./Input";

export default {
  title: "Input/Others",
  component: Input,
  parameters: {
    layout: "centered", // <-- This is what you're asking about
  },
  tags: ["autodocs"],
};

const Template: StoryFn<typeof Input> = (args) => <Input {...args} />;

export const DisabledInput = Template.bind({});
DisabledInput.args = {
  size: "medium",
  placeholder: "Enter your text",
  type: "text",
  disabled: true,
};

export const RequiredInput = Template.bind({});
RequiredInput.args = {
  size: "medium",
  placeholder: "Enter your password",
  type: "password",
  required: true,
};

export const ErrorInput = Template.bind({});
ErrorInput.args = {
  size: "medium",
  placeholder: "Enter your email id",
  type: "email",
  error: "Error has occured",
};

export const SuccessInput = Template.bind({});
SuccessInput.args = {
  size: "medium",
  placeholder: "Enter your age",
  type: "number",
  success: true,
};
