import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import Card, { CardTitle, CardBody, CardActions, CardImage } from "./Card";

describe("Card component", () => {
  it("renders children", () => {
    render(<Card>Content</Card>);
    expect(screen.getByText("Content")).toBeInTheDocument();
  });

  it("applies border class based on 'border' prop", () => {
    const { container: solidContainer } = render(
      <Card border="solid">Solid</Card>
    );
    expect(solidContainer.firstChild).toHaveClass("cardBorder");

    const { container: dashContainer } = render(
      <Card border="dash">Dash</Card>
    );
    expect(dashContainer.firstChild).toHaveClass("cardDash");
  });

  it("applies size class based on 'size' prop", () => {
    const { container } = render(<Card size="large">Large Card</Card>);
    expect(container.firstChild).toHaveClass("card-large");
  });

  it("applies side and imageFull classes when props are true", () => {
    const { container } = render(
      <Card side imageFull>
        Card
      </Card>
    );
    expect(container.firstChild).toHaveClass("cardSide");
    expect(container.firstChild).toHaveClass("imageFull");
  });

  it("renders CardTitle correctly", () => {
    render(<CardTitle>Title</CardTitle>);
    expect(screen.getByText("Title")).toBeInTheDocument();
  });

  it("renders CardBody correctly", () => {
    render(<CardBody>Body content</CardBody>);
    expect(screen.getByText("Body content")).toBeInTheDocument();
  });

  it("renders CardActions correctly", () => {
    render(<CardActions>Actions here</CardActions>);
    expect(screen.getByText("Actions here")).toBeInTheDocument();
  });

  it("renders CardImage with correct src and alt", () => {
    render(<CardImage src="/photo.jpg" alt="Example" />);
    const img = screen.getByAltText("Example") as HTMLImageElement;
    expect(img).toBeInTheDocument();
    expect(img.src).toContain("/photo.jpg");
  });
});
