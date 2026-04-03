import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import type { BoardData } from "@/lib/kanban";
import { AIChatSidebar } from "@/components/AIChatSidebar";

const makeJsonResponse = (payload: unknown, status = 200) =>
  new Response(JSON.stringify(payload), {
    status,
    headers: { "Content-Type": "application/json" },
  });

describe("AIChatSidebar", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders starter state", () => {
    render(<AIChatSidebar onApplyBoardUpdate={vi.fn()} />);
    expect(screen.getByText(/cursor-style assistant/i)).toBeInTheDocument();
    expect(
      screen.getByText(/Start a conversation\. For example/i)
    ).toBeInTheDocument();
  });

  it("shows assistant response and applies board updates", async () => {
    const applyBoardUpdate = vi.fn();
    const updatedBoard: BoardData = {
      columns: [{ id: "col-a", title: "A", cardIds: ["card-a"] }],
      cards: {
        "card-a": { id: "card-a", title: "Card A", details: "From assistant" },
      },
    };

    const fetchMock = vi.fn(async () =>
      makeJsonResponse({
        response: "Updated as requested.",
        board_update: updatedBoard,
        board_update_applied: true,
      })
    );
    vi.stubGlobal("fetch", fetchMock);

    render(<AIChatSidebar onApplyBoardUpdate={applyBoardUpdate} />);

    const textarea = screen.getByPlaceholderText(/Ask AI to help with your board/i);
    fireEvent.change(textarea, { target: { value: "Please update my board" } });
    fireEvent.click(screen.getByRole("button", { name: /send/i }));

    expect(await screen.findByText("Please update my board")).toBeInTheDocument();
    expect(await screen.findByText("Updated as requested.")).toBeInTheDocument();

    await waitFor(() => {
      expect(applyBoardUpdate).toHaveBeenCalledWith(updatedBoard);
    });
  });
});
