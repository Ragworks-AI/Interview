import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import Input from "./Input";

describe("Input component", () => {
  it("renders with a label and placeholder", () => {
    render(<Input label="Username" placeholder="Enter username" />);
    expect(screen.getByLabelText("Username")).toBeInTheDocument();
    expect(screen.getByPlaceholderText("Enter username")).toBeInTheDocument();
  });

  it("renders without label and uses placeholder as aria-label", () => {
    render(<Input placeholder="Email" />);
    const input = screen.getByLabelText("Email");
    expect(input).toBeInTheDocument();
  });

  it("calls onChange handler when typing", () => {
    const handleChange = vi.fn();
    render(<Input value="" onChange={handleChange} placeholder="Type here" />);
    const input = screen.getByPlaceholderText("Type here") as HTMLInputElement;

    fireEvent.change(input, { target: { value: "Hello" } });
    expect(handleChange).toHaveBeenCalledTimes(1);
  });

  it("renders disabled input", () => {
    render(<Input disabled placeholder="Disabled input" />);
    const input = screen.getByPlaceholderText(
      "Disabled input"
    ) as HTMLInputElement;
    expect(input.disabled).toBe(true);
  });

  it("renders required input", () => {
    render(<Input required placeholder="Required input" />);
    const input = screen.getByPlaceholderText(
      "Required input"
    ) as HTMLInputElement;
    expect(input.required).toBe(true);
  });

  it("renders error message and sets aria-invalid / aria-describedby", () => {
    render(<Input error="Invalid value" placeholder="Input with error" />);
    const input = screen.getByPlaceholderText(
      "Input with error"
    ) as HTMLInputElement;
    const errorMsg = screen.getByText("Invalid value");

    expect(input).toHaveAttribute("aria-invalid", "true");
    expect(input).toHaveAttribute("aria-describedby", errorMsg.id);
  });

  it("renders success state", () => {
    render(<Input success placeholder="Success input" />);
    const input = screen.getByPlaceholderText("Success input");
    expect(input.className).toMatch(/successState/);
  });

  it("applies size, fullWidth, and fullHeight classes", () => {
    const { container } = render(
      <Input size="large" fullWidth fullHeight placeholder="Large input" />
    );
    const input = screen.getByPlaceholderText("Large input");

    expect(input.className).toMatch(/large/);
    expect(input.className).toMatch(/fullWidth/);
    expect(input.className).toMatch(/fullHeight/);
  });

  it("supports different input types", () => {
    render(<Input type="password" placeholder="Password" />);
    const input = screen.getByPlaceholderText("Password") as HTMLInputElement;
    expect(input.type).toBe("password");
  });
});
