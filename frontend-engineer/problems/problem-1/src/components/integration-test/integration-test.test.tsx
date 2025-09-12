import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { useState } from "react";
import Modal from "../Modal/Modal";
import Button from "../Button/Button";
import Input from "../Input/Input";
describe("Modal integration flow", () => {
  it("opens modal, allows input, clicks action, and closes modal", () => {
    const ActionButton = vi.fn();

    const TestComponent = () => {
      const [isOpen, setIsOpen] = useState(false);
      return (
        <div>
          <Button onClick={() => setIsOpen(true)}>Open Modal</Button>
          <Modal
            isOpen={isOpen}
            onClose={() => setIsOpen(false)}
            title="Test Modal"
          >
            <Input label="Username" placeholder="Enter username" />
            <Button onClick={ActionButton}>Submit</Button>
          </Modal>
        </div>
      );
    };

    render(<TestComponent />);

    // 1️⃣ Modal is not visible initially
    expect(screen.queryByText("Test Modal")).toBeNull();

    // 2️⃣ Click "Open Modal" button
    fireEvent.click(screen.getByText("Open Modal"));

    // Modal opens
    expect(screen.getByText("Test Modal")).toBeInTheDocument();

    // 3️⃣ Input field is focusable and usable
    const input = screen.getByPlaceholderText(
      "Enter username"
    ) as HTMLInputElement;
    fireEvent.change(input, { target: { value: "Alice" } });
    expect(input.value).toBe("Alice");

    // 4️⃣ Click "Submit" button inside modal
    fireEvent.click(screen.getByText("Submit"));
    expect(ActionButton).toHaveBeenCalled();

    // 5️⃣ Close modal via close button
    fireEvent.click(screen.getByLabelText("Close modal"));
    expect(screen.queryByText("Test Modal")).toBeNull();
  });
});
