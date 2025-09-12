import { type StoryFn } from "@storybook/react";
import Input from "./Input";

export default {
  title: "Input/Type",
  component: Input,
  parameters: {
    layout: "centered", // <-- This is what you're asking about
  },
  tags: ["autodocs"],
};

const Template: StoryFn<typeof Input> = (args) => <Input {...args} />;

export const TextInput = Template.bind({});
TextInput.args = {
  size: "medium",
  placeholder: "Enter your text",
  type: "text",
};

export const PasswordInput = Template.bind({});
PasswordInput.args = {
  size: "medium",
  placeholder: "Enter your password",
  type: "password",
};

export const EmailInput = Template.bind({});
EmailInput.args = {
  size: "medium",
  placeholder: "Enter your email id",
  type: "email",
};

export const NumberInput = Template.bind({});
NumberInput.args = {
  size: "medium",
  placeholder: "Enter your age",
  type: "number",
};
