import { describe, it, expect } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ToastProvider, useToast } from "../../src/contexts/ToastContext";
import { ToastContainer } from "../../src/components/ui/ToastContainer";

function TriggerToast() {
  const { toast } = useToast();
  return <button onClick={() => toast.success("Complaint saved!")}>Notify</button>;
}

describe("ToastContext and ToastContainer", () => {
  it("displays and dismisses toast notifications", () => {
    render(
      <ToastProvider>
        <TriggerToast />
        <ToastContainer />
      </ToastProvider>
    );
    fireEvent.click(screen.getByText("Notify"));
    expect(screen.getByRole("alert")).toHaveTextContent("Complaint saved!");
    fireEvent.click(screen.getByLabelText("Dismiss"));
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });
});
