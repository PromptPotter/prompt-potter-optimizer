// The throwaway PROMPTPOTTER_HOME the cold and spend server binds, which a spec may stock before it
// asks: `start.mjs` picks it and hands it down, and a walk started any other way names none.
const coldHome = process.env.PP_E2E_COLD_HOME;
if (!coldHome) throw new Error("PP_E2E_COLD_HOME is unset: start the walk through `e2e/start.mjs`.");
export const COLD_HOME: string = coldHome;

// The walk runs on the phone (`touch`); a spec whose layout exists only at desktop width carries
// this tag, and only it runs again at that width (`walk`).
export const DESKTOP = { tag: "@desktop" } as const;
