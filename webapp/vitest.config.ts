import { defineConfig } from "vitest/config";
import { brandOf } from "./lib/brand-of.ts";
import { defines, RESOLVE } from "./vite.config.ts";

// Files share module state, so a test that writes a module-level store or a global resets it itself.
export default defineConfig({
  resolve: RESOLVE,
  // A test sees the defaults, never the deploy's `VITE_*`.
  define: defines(brandOf({})),
  test: {
    isolate: false,
    pool: "threads",
    fileParallelism: false,
    include: ["{lib,components}/**/__tests__/**/*.test.ts"],
    environment: "node",
  },
});
