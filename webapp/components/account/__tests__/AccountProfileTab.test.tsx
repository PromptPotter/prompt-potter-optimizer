import { act, fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { clearReadCache } from "@/lib/read-cache";
import { InWorkspace } from "@/lib/test-utils/in-workspace";
import { COMMAND_KINDS, type Filable, type MeResponse } from "@/lib/api/types";
import { AccountProfileTab } from "../AccountProfileTab";

function me(filable: Filable[], deletable: boolean): MeResponse {
  return {
    user_id: "ada-id",
    tenant_id: "ada-id",
    email: "ada@x.com",
    name: "Ada",
    provider: "google",
    connected_accounts: [{ provider: "google", email: "ada@x.com" }],
    available_providers: [],
    capabilities: [],
    filable,
    filable_refusal: { key: "read_only", tone: "quiet", label: "read only", value: null, sub: null, detail: null },
    access_state: "active",
    terms_version: "1",
    terms_accepted_version: "1",
    deletable,
    release: null,
  };
}

// The probe answers *filable*; the deletion is refused, so the browser stays where it is.
function serve(filable: Filable[], deletable = true): string[] {
  const sent: string[] = [];
  vi.stubGlobal("fetch", async (url: string, init: RequestInit = {}) => {
    if (url.endsWith("/auth/me")) return Response.json(me(filable, deletable));
    if ((init.method ?? "GET") === "GET")
      return new Response(null, { status: 404 });
    sent.push(`${url} ${String(init.body)}`);
    const message = "ada-id runs 1 job(s): stop them, then delete it.";
    return Response.json(
      { code: "account_running", error_id: "e1", details: {}, message },
      { status: 409 },
    );
  });
  return sent;
}

describe("AccountProfileTab's deletion", () => {
  beforeEach(() => clearReadCache(true));

  it("deletes the account only once its address is typed out, and says why it was refused", async () => {
    const sent = serve([...COMMAND_KINDS]);
    render(
      <InWorkspace>
        <AccountProfileTab />
      </InWorkspace>,
    );
    const press = await screen.findByRole("button", { name: "Delete account" });
    const field = screen.getByLabelText(
      "Type ada@x.com to confirm the deletion",
    );
    fireEvent.change(field, { target: { value: "ada@x.co" } });
    expect((press as HTMLButtonElement).disabled).toBe(true);
    fireEvent.change(field, { target: { value: "ada@x.com" } });
    await act(async () => {
      fireEvent.click(press);
    });
    expect(sent).toEqual([
      '/api/v1/commands/delete-account {"user_id":"ada-id"}',
    ]);
    expect((await screen.findByRole("alert")).textContent).toContain(
      "stop them",
    );
  });

  it.each([
    [
      "an account that may not file it",
      [...COMMAND_KINDS].filter((k) => k !== "delete-account"),
      true,
    ],
    [
      "the host, who files it for other accounts only",
      [...COMMAND_KINDS],
      false,
    ],
  ])("offers no deletion to %s", async (_, filable, deletable) => {
    serve(filable, deletable);
    render(
      <InWorkspace>
        <AccountProfileTab />
      </InWorkspace>,
    );
    expect(
      await screen.findByRole("button", { name: "Sign out" }),
    ).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Delete account" })).toBeNull();
  });
});
