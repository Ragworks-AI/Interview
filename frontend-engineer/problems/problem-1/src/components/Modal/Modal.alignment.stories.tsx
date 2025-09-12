import { useState } from "react";
import { type StoryFn } from "@storybook/react";
import Modal from "./Modal";

export default {
  title: "Modal/Alignment",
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

// Align start
export const AlignStart = Template.bind({});
AlignStart.args = {
  isOpen: false,
  placement: "top",
  align: "start",
};

// Align middle
export const AlignMiddle = Template.bind({});
AlignMiddle.args = {
  isOpen: false,
  placement: "middle",
  align: "middle",
};

// Align end
export const AlignEnd = Template.bind({});
AlignEnd.args = {
  isOpen: false,
  placement: "bottom",
  align: "end",
};
