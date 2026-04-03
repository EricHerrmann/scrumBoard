import { expect, test, type Page } from "@playwright/test";

const baselineBoard = {
  columns: [
    { id: "col-backlog", title: "Backlog", cardIds: ["card-1", "card-2"] },
    { id: "col-discovery", title: "Discovery", cardIds: ["card-3"] },
    { id: "col-progress", title: "In Progress", cardIds: ["card-4", "card-5"] },
    { id: "col-review", title: "Review", cardIds: ["card-6"] },
    { id: "col-done", title: "Done", cardIds: ["card-7", "card-8"] },
  ],
  cards: {
    "card-1": {
      id: "card-1",
      title: "Align roadmap themes",
      details: "Draft quarterly themes with impact statements and metrics.",
    },
    "card-2": {
      id: "card-2",
      title: "Gather customer signals",
      details: "Review support tags, sales notes, and churn feedback.",
    },
    "card-3": {
      id: "card-3",
      title: "Prototype analytics view",
      details: "Sketch initial dashboard layout and key drill-downs.",
    },
    "card-4": {
      id: "card-4",
      title: "Refine status language",
      details: "Standardize column labels and tone across the board.",
    },
    "card-5": {
      id: "card-5",
      title: "Design card layout",
      details: "Add hierarchy and spacing for scanning dense lists.",
    },
    "card-6": {
      id: "card-6",
      title: "QA micro-interactions",
      details: "Verify hover, focus, and loading states.",
    },
    "card-7": {
      id: "card-7",
      title: "Ship marketing page",
      details: "Final copy approved and asset pack delivered.",
    },
    "card-8": {
      id: "card-8",
      title: "Close onboarding sprint",
      details: "Document release notes and share internally.",
    },
  },
};

const resetBoard = async (page: Page) => {
  const response = await page.request.put("/api/board", { data: baselineBoard });
  await expect(response.ok()).toBeTruthy();
};

const signIn = async (page: Page) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: /sign in to kanban studio/i })
  ).toBeVisible();
  await page.getByLabel("Username").fill("user");
  await page.getByLabel("Password").fill("password");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
  await resetBoard(page);
  await page.reload();
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
};

test("loads the kanban board", async ({ page }) => {
  await signIn(page);
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
});

test("adds a card to a column", async ({ page }) => {
  await signIn(page);
  const firstColumn = page.locator('[data-testid^="column-"]').first();
  const cardTitle = `Playwright card ${Date.now().toString().slice(-5)}`;
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill(cardTitle);
  await firstColumn.getByPlaceholder("Details").fill("Added via e2e.");
  await firstColumn.getByRole("button", { name: /add card/i }).click();
  await expect(firstColumn.getByText(cardTitle)).toBeVisible();
});

test("moves a card between columns", async ({ page }) => {
  await signIn(page);
  const card = page.getByTestId("card-card-1");
  const targetColumn = page.getByTestId("column-col-review");
  await card.scrollIntoViewIfNeeded();
  await targetColumn.scrollIntoViewIfNeeded();
  const cardBox = await card.boundingBox();
  const columnBox = await targetColumn.boundingBox();
  if (!cardBox || !columnBox) {
    throw new Error("Unable to resolve drag coordinates.");
  }
  await page.mouse.move(
    cardBox.x + cardBox.width / 2,
    cardBox.y + cardBox.height / 2
  );
  await page.mouse.down();
  await page.mouse.move(
    columnBox.x + columnBox.width / 2,
    columnBox.y + Math.min(120, columnBox.height - 20),
    { steps: 16 }
  );
  await page.mouse.up();
  await expect(targetColumn.getByTestId("card-card-1")).toBeVisible();
});

test("login and logout flow", async ({ page }) => {
  await signIn(page);
  await page.getByRole("button", { name: /log out/i }).click();
  await expect(
    page.getByRole("heading", { name: /sign in to kanban studio/i })
  ).toBeVisible();
});

test("persists board updates after refresh", async ({ page }) => {
  await signIn(page);

  const firstColumn = page.locator('[data-testid^="column-"]').first();
  const titleInput = firstColumn.getByLabel("Column title");
  const persistedTitle = `Persisted ${Date.now().toString().slice(-5)}`;
  await titleInput.fill(persistedTitle);
  await expect(titleInput).toHaveValue(persistedTitle);

  await page.reload();
  await expect(
    page.locator('[data-testid^="column-"]').first().getByLabel("Column title")
  ).toHaveValue(persistedTitle);
});

test("shows AI chat response in sidebar", async ({ page }) => {
  await page.route("**/api/ai/board-assistant", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        response: "Use backlog grooming first, then review in-progress blockers.",
        board_update: null,
        board_update_applied: false,
      }),
    });
  });

  await signIn(page);
  await expect(page.getByTestId("ai-sidebar")).toBeVisible();
  await page
    .getByPlaceholder("Ask AI to help with your board...")
    .fill("What should I focus on?");
  await page.getByRole("button", { name: /send/i }).click();

  await expect(page.getByText("What should I focus on?")).toBeVisible();
  await expect(
    page.getByText("Use backlog grooming first, then review in-progress blockers.")
  ).toBeVisible();
});

test("applies AI board update automatically", async ({ page }) => {
  await page.route("**/api/ai/board-assistant", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        response: "Updated your first column title.",
        board_update: {
          columns: [
            { id: "col-backlog", title: "AI Updated", cardIds: ["card-1", "card-2"] },
            { id: "col-discovery", title: "Discovery", cardIds: ["card-3"] },
            { id: "col-progress", title: "In Progress", cardIds: ["card-4", "card-5"] },
            { id: "col-review", title: "Review", cardIds: ["card-6"] },
            { id: "col-done", title: "Done", cardIds: ["card-7", "card-8"] },
          ],
          cards: {
            "card-1": {
              id: "card-1",
              title: "Align roadmap themes",
              details: "Draft quarterly themes with impact statements and metrics.",
            },
            "card-2": {
              id: "card-2",
              title: "Gather customer signals",
              details: "Review support tags, sales notes, and churn feedback.",
            },
            "card-3": {
              id: "card-3",
              title: "Prototype analytics view",
              details: "Sketch initial dashboard layout and key drill-downs.",
            },
            "card-4": {
              id: "card-4",
              title: "Refine status language",
              details: "Standardize column labels and tone across the board.",
            },
            "card-5": {
              id: "card-5",
              title: "Design card layout",
              details: "Add hierarchy and spacing for scanning dense lists.",
            },
            "card-6": {
              id: "card-6",
              title: "QA micro-interactions",
              details: "Verify hover, focus, and loading states.",
            },
            "card-7": {
              id: "card-7",
              title: "Ship marketing page",
              details: "Final copy approved and asset pack delivered.",
            },
            "card-8": {
              id: "card-8",
              title: "Close onboarding sprint",
              details: "Document release notes and share internally.",
            },
          },
        },
        board_update_applied: true,
      }),
    });
  });

  await signIn(page);
  await page
    .getByPlaceholder("Ask AI to help with your board...")
    .fill("Rename first column");
  await page.getByRole("button", { name: /send/i }).click();
  await expect(
    page.locator('[data-testid="column-col-backlog"]').getByLabel("Column title")
  ).toHaveValue("AI Updated");
});

test("core board interactions still work with sidebar open", async ({ page }) => {
  await signIn(page);
  await expect(page.getByTestId("ai-sidebar")).toBeVisible();

  const firstColumn = page.locator('[data-testid^="column-"]').first();
  const cardTitle = `Sidebar regression ${Date.now().toString().slice(-5)}`;
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill(cardTitle);
  await firstColumn.getByPlaceholder("Details").fill("Still works with sidebar open.");
  await firstColumn.getByRole("button", { name: /add card/i }).click();
  await expect(firstColumn.getByText(cardTitle)).toBeVisible();
});
