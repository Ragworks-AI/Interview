import { useState } from "react";
import { type StoryFn } from "@storybook/react";
import Modal from "./Modal";

export default {
  title: "Modal/Position",
  component: Modal,
  parameters: {
    layout: "centered", // <-- This is what you're asking about
  },
  tags: ["autodocs"],
};

const Template: StoryFn<typeof Modal> = (args) => {
  const [isOpen, setIsOpen] = useState(args.isOpen);

  return (
    <>
      <button onClick={() => setIsOpen(true)}>Open Modal</button>
      <Modal {...args} isOpen={isOpen} onClose={() => setIsOpen(false)}>
        <p>This is the modal content</p>
      </Modal>
    </>
  );
};

export const TopModal = Template.bind({});
TopModal.args = {
  isOpen: false, // start closed
  placement: "top",
  align: "end",
};

export const MiddleModel = Template.bind({});
MiddleModel.args = {
  isOpen: false, // start closed
  placement: "top",
  align: "middle",
};

export const BottomModel = Template.bind({});
BottomModel.args = {
  isOpen: false, // start closed
  placement: "bottom",
  align: "middle",
};
