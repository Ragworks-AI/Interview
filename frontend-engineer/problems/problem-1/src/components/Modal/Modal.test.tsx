import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import Modal from "./Modal";

describe("Modal component accessibility & focus behavior", () => {
  it("focuses first focusable element when opened", () => {
    render(
      <Modal isOpen={true} onClose={() => {}}>
        <button>First</button>
        <button>Second</button>
      </Modal>
    );

    const firstButton = screen.getByText("First");
    expect(document.activeElement).toBe(firstButton);
  });

  it("traps focus inside modal when tabbing forward", () => {
    render(
      <Modal isOpen={true} onClose={() => {}}>
        <button>First</button>
        <button>Second</button>
      </Modal>
    );

    const firstButton = screen.getByText("First");
    const secondButton = screen.getByText("Second");

    // Initial focus is first button
    expect(document.activeElement).toBe(firstButton);

    // Tab to next element
    fireEvent.keyDown(document, { key: "Tab" });
    expect(document.activeElement).toBe(secondButton);

    // Tab again cycles back to first
    fireEvent.keyDown(document, { key: "Tab" });
    expect(document.activeElement).toBe(firstButton);
  });

  it("traps focus inside modal when shift+tabbing backward", () => {
    render(
      <Modal isOpen={true} onClose={() => {}}>
        <button>First</button>
        <button>Second</button>
      </Modal>
    );

    const firstButton = screen.getByText("First");
    const secondButton = screen.getByText("Second");

    // Initial focus is first button
    expect(document.activeElement).toBe(firstButton);

    // Shift+Tab should go to last focusable element
    fireEvent.keyDown(document, { key: "Tab", shiftKey: true });
    expect(document.activeElement).toBe(secondButton);
  });

  it("restores focus to opener element after closing", () => {
    const opener = document.createElement("button");
    opener.textContent = "Open Modal";
    document.body.appendChild(opener);
    opener.focus();

    const { rerender } = render(
      <Modal isOpen={true} onClose={() => {}}>
        <button>Inside Modal</button>
      </Modal>
    );

    // Focus inside modal
    expect(document.activeElement?.textContent).toBe("Inside Modal");

    // Close modal
    rerender(
      <Modal isOpen={false} onClose={() => {}}>
        <button>Inside Modal</button>
      </Modal>
    );

    expect(document.activeElement).toBe(opener);
    document.body.removeChild(opener);
  });

  it("closes modal on Escape key press", () => {
    const onClose = vi.fn();
    render(
      <Modal isOpen={true} onClose={onClose}>
        <button>Inside Modal</button>
      </Modal>
    );

    fireEvent.keyDown(document, { key: "Escape" });
    expect(onClose).toHaveBeenCalled();
  });
});
