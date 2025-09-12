import { type StoryFn } from "@storybook/react";
import Card, { CardTitle, CardBody, CardActions } from "./Card";

export default {
  title: "Card/borders",
  component: Card,
  parameters: {
    layout: "centered", // <-- This is what you're asking about
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Card> = (args) => <Card {...args} />;

export const SolidBorder = Template.bind({});
SolidBorder.args = {
  border: "solid",
  children: (
    <>
      <CardTitle>Solid Border Card</CardTitle>
      <CardBody>This is a medium card</CardBody>
      <CardActions>
        <button>Cancel</button>
        <button>Save</button>
      </CardActions>
    </>
  ),
};

export const DashedBorder = Template.bind({});
DashedBorder.args = {
  border: "dash",
  children: (
    <>
      <CardTitle>Dash Border Card</CardTitle>
      <CardBody>This is a medium card</CardBody>
      <CardActions>
        <button>Cancel</button>
        <button>Save</button>
      </CardActions>
    </>
  ),
};
