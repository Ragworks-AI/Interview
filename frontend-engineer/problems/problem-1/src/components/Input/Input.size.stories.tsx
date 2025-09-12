import { type StoryFn } from "@storybook/react";
import Input from "./Input";

export default {
  title: "Input/size",
  component: Input,
  parameters: {
    layout: "centered", // <-- This is what you're asking about
  },
  tags: ["autodocs"],
};

const Template: StoryFn<typeof Input> = (args) => <Input {...args} />;

export const SmallInput = Template.bind({});
SmallInput.args = {
  size: "small",
  placeholder: "Enter your text",
};
export const MediumInput = Template.bind({});
MediumInput.args = {
  size: "medium",
  placeholder: "Enter your text",
};
export const LargeInput = Template.bind({});
LargeInput.args = {
  size: "large",
  placeholder: "Enter your text",
};
