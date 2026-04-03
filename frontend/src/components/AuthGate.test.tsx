import { render, screen } from "@testing-library/react";
import { vi } from "vitest";
import { AuthGate } from "@/components/AuthGate";

describe("AuthGate", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("shows the login screen when logged out", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ authenticated: false }),
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<AuthGate />);

    expect(
      await screen.findByRole("heading", { name: /sign in to kanban studio/i })
    ).toBeInTheDocument();
  });
});
