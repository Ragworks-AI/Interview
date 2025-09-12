import { type StoryFn } from "@storybook/react";
import Card, { CardTitle, CardBody, CardImage } from "./Card";
import backgroundImage from "../../../public/avatar.jpg";
export default {
  title: "Card/Card With Images",
  component: Card,
  parameters: {
    layout: "centered", // <-- This is what you're asking about
  },
  tags: ["autodocs"],
};

// Template function
const Template: StoryFn<typeof Card> = (args) => <Card {...args} />;

export const OverlayCard = Template.bind({});
OverlayCard.args = {
  imageFull: true,
  border: "solid",

  children: (
    <>
      <CardImage src={backgroundImage} alt="background-image" />
      <CardBody>
        <CardTitle>Overlay Card</CardTitle>
        <p>Text on top of image</p>
      </CardBody>
    </>
  ),
};

export const CardWithAnImage = Template.bind({});
CardWithAnImage.args = {
  border: "solid",
  size: "large",
  children: (
    <>
      <CardImage src={backgroundImage} alt="Avatar" />
      <CardBody>
        <CardTitle>Side Card</CardTitle>
        <p>This has an image on the side</p>
      </CardBody>
    </>
  ),
};
