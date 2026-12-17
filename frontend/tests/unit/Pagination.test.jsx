import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { Pagination } from "../../src/components/ui/Pagination";

describe("Pagination", () => {
  it("renders page numbers and triggers onPageChange", () => {
    const onPageChange = vi.fn();
    render(<Pagination currentPage={2} totalPages={5} totalCount={95} onPageChange={onPageChange} />);
    expect(screen.getByText(/95 records/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Next/i }));
    expect(onPageChange).toHaveBeenCalledWith(3);
    fireEvent.click(screen.getByRole("button", { name: /Previous/i }));
    expect(onPageChange).toHaveBeenCalledWith(1);
  });
});
