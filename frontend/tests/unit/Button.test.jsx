import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Button } from "../../src/components/ui/Button";

describe("Button", () => {
  it("renders children and handles click", () => {
    const onClick = vi.fn();
    render(<Button onClick={onClick}>Submit Grievance</Button>);
    fireEvent.click(screen.getByRole("button", { name: /Submit Grievance/i }));
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it("disables button when loading is true", () => {
    render(<Button loading>Saving</Button>);
    expect(screen.getByRole("button", { name: /Saving/i })).toBeDisabled();
  });
});
