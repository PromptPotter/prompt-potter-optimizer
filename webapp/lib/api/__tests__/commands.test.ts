import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { commands } from "@/lib/api/commands";
import { BROWSER_BODIES, type CommandPayloads } from "@/lib/api/types";

// Every kind's sender is folded from the generated table: its body form is the route's, never typed here.
describe("the browser's command senders", () => {
  let posted: { url: string; init: RequestInit }[];

  beforeEach(() => {
    posted = [];
    vi.stubGlobal("fetch", async (url: string, init: RequestInit) => {
      posted.push({ url, init });
      return Response.json({});
    });
  });
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("holds a sender for every kind the browser presses, and no other", () => {
    expect(Object.keys(commands).sort()).toEqual(Object.keys(BROWSER_BODIES).sort());
  });

  it("posts an upload as the form its route reads, with no Content-Type of its own", async () => {
    const file = new File(["a,b\n1,2\n"], "rows.csv", { type: "text/csv" });
    await commands["ingest-upload"]({ file, slug: "rows" });
    const [{ url, init }] = posted as [{ url: string; init: RequestInit }];
    expect(url).toBe("/api/v1/commands/ingest-upload");
    expect(init.method).toBe("POST");
    const headers = init.headers as Record<string, string>;
    expect(headers["Idempotency-Key"]).toBeTruthy();
    expect(headers).not.toHaveProperty("Content-Type");
    const form = init.body as FormData;
    expect(form).toBeInstanceOf(FormData);
    expect([...form.keys()]).toEqual(["file", "slug"]);
    expect((form.get("file") as File).name).toBe("rows.csv");
    expect(form.get("slug")).toBe("rows");
  });

  it("skips an absent form field, as the route's default fills it", async () => {
    const file = new File(["x"], "x.csv");
    await commands["ingest-upload"]({ file, slug: null });
    const form = posted[0]?.init.body as FormData;
    expect([...form.keys()]).toEqual(["file"]);
  });

  it("posts a JSON kind's payload with its Command-Id when given", async () => {
    const payload = { campaign_id: "c1" } as CommandPayloads["pause"];
    await commands.pause(payload, "cmd-1");
    const [{ url, init }] = posted as [{ url: string; init: RequestInit }];
    expect(url).toBe("/api/v1/commands/pause");
    expect(init.method).toBe("POST");
    const headers = init.headers as Record<string, string>;
    expect(headers["Content-Type"]).toBe("application/json");
    expect(headers["Idempotency-Key"]).toBeTruthy();
    expect(headers["Command-Id"]).toBe("cmd-1");
    expect(init.body).toBe(JSON.stringify(payload));
  });

  it("sends no Command-Id where none is given", async () => {
    await commands.pause({ campaign_id: "c1" } as CommandPayloads["pause"]);
    expect(posted[0]?.init.headers).not.toHaveProperty("Command-Id");
  });
});
