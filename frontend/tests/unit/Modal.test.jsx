import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Modal } from "../../src/components/ui/Modal";

describe("Modal", () => {
  it("does not render when closed", () => {
    render(<Modal isOpen={false} onClose={() => {}} title="Hidden">Body</Modal>);
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("renders dialog and closes on button click", () => {
    const onClose = vi.fn();
    render(<Modal isOpen={true} onClose={onClose} title="Assign Officer">Content</Modal>);
    expect(screen.getByRole("dialog")).toBeInTheDocument();
    fireEvent.click(screen.getByLabelText("Close modal"));
    expect(onClose).toHaveBeenCalledTimes(1);
  });
});
