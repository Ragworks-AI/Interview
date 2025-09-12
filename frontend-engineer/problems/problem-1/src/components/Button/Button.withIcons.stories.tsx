import { type StoryFn } from "@storybook/react";
import Button from "./Button";
import ViteLogo from "../../../public/vite.svg";

export default {
  title: "Button/With Icons",
  component: Button,
  parameters: {
    layout: "centered",
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Button> = (args) => <Button {...args} />;

// Icon at the start
export const IconAtBeginning = Template.bind({});
IconAtBeginning.args = {
  startIcon: <img src={ViteLogo} alt="vite logo" />,
  children: "Vite Icon",
};

// Icon at the end
export const IconAtEnd = Template.bind({});
IconAtEnd.args = {
  endIcon: <img src={ViteLogo} alt="vite logo" />,
  children: "Vite Icon",
};
