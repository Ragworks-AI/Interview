import { type StoryFn } from "@storybook/react";
import Card, { CardTitle, CardBody, CardActions } from "./Card";

export default {
  title: "Card/Size",
  component: Card,
  parameters: {
    layout: "centered", // <-- This is what you're asking about
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Card> = (args) => <Card {...args} />;

// Extra-small Card
export const ExtraSmall = Template.bind({});
ExtraSmall.args = {
  size: "extra-small",
  children: <CardBody>This is an extra-small card</CardBody>,
};

// Small Card
export const Small = Template.bind({});
Small.args = {
  size: "small",
  children: (
    <>
      <CardTitle>Small Card</CardTitle>
      <CardBody>This is a small card</CardBody>
      <CardActions>
        <button>Cancel</button>
        <button>Save</button>
      </CardActions>
    </>
  ),
};

// Medium Card
export const Medium = Template.bind({});
Medium.args = {
  size: "medium",
  children: (
    <>
      <CardTitle>Medium Card</CardTitle>
      <CardBody>This is a medium card</CardBody>
      <CardActions>
        <button>Cancel</button>
        <button>Save</button>
      </CardActions>
    </>
  ),
};

// Large Card
export const Large = Template.bind({});
Large.args = {
  size: "large",
  children: (
    <>
      <CardTitle>Large Card</CardTitle>
      <CardBody>This is a large card</CardBody>
      <CardActions>
        <button>Cancel</button>
        <button>Save</button>
      </CardActions>
    </>
  ),
};

// Extra-large Card
export const ExtraLarge = Template.bind({});
ExtraLarge.args = {
  size: "extra-large",
  children: (
    <>
      <CardTitle>Extra-large Card</CardTitle>
      <CardBody>This is an extra-large card</CardBody>
      <CardActions>
        <button>Cancel</button>
        <button>Save</button>
      </CardActions>
    </>
  ),
};
