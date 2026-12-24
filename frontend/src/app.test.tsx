import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";
import App from "./App";
import { Grid } from "./components/Grid";

const reply = (data: unknown, status = 200) =>
  new Response(JSON.stringify(status < 400 ? { data } : { error: { message: data } }), { status });

function mock(routes: Record<string, () => Response>) {
  vi.stubGlobal("fetch", vi.fn(async (url: string) => routes[url.replace("/api/v1", "")]?.() ?? reply("not found", 404)));
}
const show = (path = "/") => render(
  <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>
    <MemoryRouter initialEntries={[path]}><App /></MemoryRouter>
  </QueryClientProvider>,
);
afterEach(() => { cleanup(); sessionStorage.clear(); vi.unstubAllGlobals(); });

test("grid labels the agent, door and goal", () => {
  render(<Grid state={{ ok: true, step: 0, position: [0, 0], energy: 30, keys: [], carrying: null, goal: [4, 4],
    items: [], doors: [{ pos: [4, 3], colour: "red", open: false }], walls: [] }} />);
  expect(screen.getAllByRole("gridcell")).toHaveLength(25);
  expect(screen.getByLabelText("0,0 agent")).toBeTruthy();
  expect(screen.getByLabelText("4,3 red door")).toBeTruthy();
  expect(screen.getByLabelText("4,4 goal")).toBeTruthy();
});

test("dashboard shows backend figures and marks unavailable values", async () => {
  mock({
    "/health": () => reply({ auth_enabled: false }),
    "/analytics/overview": () => reply({ experiments: 7, executions: 12, success_rate: 0.75, mean_steps: 15,
      mean_cost_usd: null, recovery_rate: 0.5, agents: [] }),
  });
  show();
  expect(await screen.findByText("75%")).toBeTruthy();
  expect(screen.getByText("n/a")).toBeTruthy();
});

test("requires sign-in and shows a rejected password", async () => {
  mock({ "/health": () => reply({ auth_enabled: true }), "/auth/login": () => reply("wrong username or password", 401) });
  show();
  fireEvent.change(await screen.findByLabelText("Username"), { target: { value: "admin" } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: "bad" } });
  fireEvent.submit(screen.getByLabelText("Password").closest("form")!);
  expect((await screen.findByRole("alert")).textContent).toContain("wrong username");
});

test("API errors are shown, not swallowed", async () => {
  mock({ "/health": () => reply({ auth_enabled: false }), "/architecture-guide": () => reply("boom", 500) });
  show("/guide");
  expect((await screen.findByRole("alert")).textContent).toContain("boom");
});
