import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ConfirmDialog } from "../../src/components/ui/ConfirmDialog";

describe("ConfirmDialog", () => {
  it("calls onConfirm when confirmed", () => {
    const onConfirm = vi.fn();
    render(
      <ConfirmDialog
        isOpen={true}
        onClose={() => {}}
        onConfirm={onConfirm}
        title="Deactivate"
        confirmLabel="Yes, Deactivate"
      />
    );
    fireEvent.click(screen.getByRole("button", { name: "Yes, Deactivate" }));
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });
});
