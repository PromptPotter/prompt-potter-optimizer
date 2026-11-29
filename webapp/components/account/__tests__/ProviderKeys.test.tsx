import {
  act,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { clearReadCache } from "@/lib/read-cache";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { accountKey, fixture } from "@/lib/test-fixtures";
import { COMMAND_KINDS, type CouponStatus } from "@/lib/api/types";
import { ProviderKeys } from "../AccountKeysTab";

interface Sent {
  method: string;
  url: string;
  body: string | null;
}

// The session probe answers the account's owner, who files every key act; a key write answers
// `reply`, and no other read stands.
let probes = 0;

function serve(reply: () => Response): Sent[] {
  const sent: Sent[] = [];
  probes = 0;
  vi.stubGlobal("fetch", async (url: string, init: RequestInit = {}) => {
    if (url.endsWith("/auth/me")) {
      probes += 1;
      return Response.json({
        tenant_id: "t",
        user_id: "u",
        filable: [...COMMAND_KINDS],
      });
    }
    if ((init.method ?? "GET") === "GET")
      return new Response(null, { status: 404 });
    sent.push({
      method: init.method ?? "GET",
      url,
      body: typeof init.body === "string" ? init.body : null,
    });
    return reply();
  });
  return sent;
}

// The session's one probe answers the kinds too: they stand once it lands.
async function view(coupon: CouponStatus) {
  render(
    <InWorkspace>
      <ProviderKeys coupon={coupon} />
    </InWorkspace>,
  );
  await waitFor(() => expect(probes).toBe(1));
  await act(async () => {});
  expect(probes).toBe(1);
}

// An account holding no key for *provider*, which the section offers a field for.
const unheld = (provider: string) =>
  fixture("CouponStatus", { routes: [fixture("ProviderRoute", { provider })] });

describe("ProviderKeys", () => {
  beforeEach(() => clearReadCache(true));

  it("shows a held key by its last four alone, and removing it asks once before the command", async () => {
    const sent = serve(() => Response.json({ provider: "anthropic" }));
    await view(
      fixture("CouponStatus", {
        routes: [
          fixture("ProviderRoute", {
            provider: "anthropic",
            payer: "user",
            key: accountKey("anthropic", "ab12"),
          }),
          fixture("ProviderRoute", { provider: "openai" }),
        ],
      }),
    );

    expect(
      (await screen.findByLabelText("anthropic key ending ab12")).textContent,
    ).toBe("…ab12");
    // The held provider offers no field to type into; the unheld one does.
    expect(screen.queryByLabelText("anthropic API key")).toBeNull();
    expect(await screen.findByLabelText("openai API key")).toBeTruthy();

    await act(async () => {
      fireEvent.click(
        screen.getByRole("button", { name: "Remove the anthropic key" }),
      );
    });
    // One tap leaves the key held: the dialog names it, and only its own Remove sends.
    expect(sent).toEqual([]);
    const asking = screen.getByRole("dialog", {
      name: "Remove the anthropic key …ab12?",
    });
    await act(async () => {
      fireEvent.click(within(asking).getByRole("button", { name: "Remove" }));
    });
    expect(sent).toEqual([
      {
        method: "POST",
        url: "/api/v1/commands/remove-api-key",
        body: JSON.stringify({ provider: "anthropic" }),
      },
    ]);
  });

  it("sends a pasted key once, on Enter, as the command body", async () => {
    const sent = serve(() => Response.json(accountKey("openai", "wxyz")));
    await view(unheld("openai"));

    const field = await screen.findByLabelText("openai API key");
    expect(field.getAttribute("type")).toBe("password");
    fireEvent.change(field, { target: { value: "sk-test-wxyz" } });
    await act(async () => {
      fireEvent.keyDown(field, { key: "Enter" });
    });
    expect(sent).toEqual([
      {
        method: "POST",
        url: "/api/v1/commands/set-api-key",
        body: JSON.stringify({ provider: "openai", secret: "sk-test-wxyz" }),
      },
    ]);
  });

  it("renders the server's own sentence for a refused key", async () => {
    const message =
      "A openai key is one unbroken string of at most 512 characters.";
    serve(() =>
      Response.json(
        { code: "api_key_malformed", error_id: "e1", details: {}, message },
        { status: 422 },
      ),
    );
    await view(unheld("openai"));

    const field = await screen.findByLabelText("openai API key");
    fireEvent.change(field, { target: { value: "sk-bad" } });
    await act(async () => {
      fireEvent.keyDown(field, { key: "Enter" });
    });
    expect(screen.getByRole("alert").textContent).toBe(message);
  });
});
