import { door } from "./client";
import { commands } from "./commands";
import type {
  MintedToken,
  UserSettings,
} from "@/lib/api/types";

export function patchUserSettings(settings: UserSettings): Promise<UserSettings> {
  return commands["set-user-settings"](settings);
}
// The token's text rides this answer alone; the listing names it by id, name and scopes.
export function mintApiToken(name: string, scopes: string[]): Promise<MintedToken> {
  return commands["mint-api-token"]({ name, scopes });
}
export async function revokeApiToken(tokenId: string): Promise<void> {
  await commands["revoke-api-token"]({ token_id: tokenId });
}
// `version` is the live `me.terms_version`; a stale one 409s so the gate re-renders current text.
export async function acceptTerms(version: string): Promise<void> {
  await commands["accept-terms"]({ version });
}
export async function postLogout(): Promise<void> {
  await door.send("/auth/logout", { method: "POST" });
}
