import { defineConfig, globalIgnores } from "eslint/config";
import jsxA11y from "eslint-plugin-jsx-a11y";
import react from "eslint-plugin-react";
import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

// The components whose `title` is a heading drawn on the page, not a hover text.
const HEADINGS = new Set(["AccountSection", "Card", "Dialog", "Empty", "Overrides"]);
// A label fits on one hover line; past this, or past a sentence's end, a title is prose.
const LABEL_MAX = 60;
const SENTENCE_END = /[.!?](\s|$)/;

const staticText = (node) => {
  if (node?.type === "JSXExpressionContainer") return staticText(node.expression);
  if (node?.type === "Literal" && typeof node.value === "string") return node.value;
  // A template's interpolations are words too: each reads as one.
  if (node?.type === "TemplateLiteral") return node.quasis.map((q) => q.value.cooked ?? "").join("x");
  // Either branch may be what shows: the longer one is measured.
  if (node?.type === "ConditionalExpression" || node?.type === "LogicalExpression") {
    const [a, b] = node.type === "LogicalExpression" ? [node.left, node.right] : [node.consequent, node.alternate];
    const [ta, tb] = [staticText(a), staticText(b)];
    return ta.length >= tb.length ? ta : tb;
  }
  return "";
};

const titleIsALabel = {
  meta: { type: "suggestion", schema: [] },
  create: (context) => ({
    JSXAttribute(node) {
      if (node.name.name !== "title") return;
      const el = node.parent.name;
      if (el.type === "JSXIdentifier" && HEADINGS.has(el.name)) return;
      const text = staticText(node.value);
      if (text.length < LABEL_MAX && !SENTENCE_END.test(text)) return;
      context.report({ node, message: "Teaching prose in `title=`: say it through `ui/Term` or `ui/HoverCard`." });
    },
  }),
};

// Siblings INSIDE a barrel dir use relative imports, which these patterns do not match.
const BARRELS = [
  { group: ["@/lib/derivations/*"], message: "Import from the @/lib/derivations barrel, not a deep path." },
  { group: ["@/lib/types/*"], message: "Import from the @/lib/types barrel, not a deep path." },
  { group: ["@/components/ui/*", "!@/components/ui/*.css"], message: "Import from the @/components/ui barrel, not a deep path (CSS modules excepted)." },
];
// What knows a campaign, by the name of its module or folder.
const CAMPAIGN = {
  group: ["act", "address", "campaign-reads", "candidates", "dashboard", "derivations", "lineage", "searchpoint", "setting/Changed", "useFiles", "useRegistry", "workspace"],
  message: "This side knows no campaign: the campaign's side hands in the word, the unit or the row.",
};

const eslintConfig = defineConfig([
  {
    files: ["**/*.{js,jsx,mjs,ts,tsx,mts}"],
    extends: [reactHooks.configs.flat.recommended, jsxA11y.flatConfigs.recommended],
    plugins: { react },
    settings: { react: { version: "detect" } },
    rules: {
      "react/jsx-key": "error",
      "react/no-unescaped-entities": "error",
      "react/display-name": "error",
      "react/jsx-no-target-blank": "error",
    },
  },
  // A focusable `separator` is the ARIA window-splitter widget, so its tab stop is its own.
  {
    rules: {
      "jsx-a11y/label-has-associated-control": ["error", { controlComponents: ["CommitInput"] }],
      "jsx-a11y/no-noninteractive-tabindex": ["error", { tags: [], roles: ["tabpanel", "separator"], allowExpressionValues: true }],
    },
  },
  {
    files: ["**/*.ts", "**/*.tsx"],
    extends: [tseslint.configs.recommended],
    languageOptions: { parserOptions: { projectService: true } },
    rules: {
      "@typescript-eslint/no-unused-vars": "warn",
      "@typescript-eslint/no-unused-expressions": "warn",
      "@typescript-eslint/no-unnecessary-condition": "error",
      // `||` on a string reads "" as unset (an env var, a served label); `??` would keep it.
      "@typescript-eslint/prefer-nullish-coalescing": ["error", { ignorePrimitives: { string: true } }],
      "@typescript-eslint/no-unnecessary-type-assertion": "error",
    },
  },
  // A `title=` is a label; teaching prose goes through `ui/Term` or `ui/HoverCard` (components/CLAUDE.md).
  {
    files: ["components/**/*.tsx"],
    plugins: { local: { rules: { "title-is-a-label": titleIsALabel } } },
    rules: { "local/title-is-a-label": "error" },
  },
  // A value the server did not serve is unknown, never 0 (webapp/CLAUDE.md § Scoring authority). A Map counter (its
  // left side calls `.get(`) is exempt: its absence is its count. Tests are outside by construction: their own
  // `no-restricted-syntax` block below replaces this one.
  {
    files: ["app/**", "components/**", "lib/**"],
    ignores: ["**/__tests__/**"],
    rules: {
      "no-restricted-syntax": [
        "error",
        {
          selector:
            "LogicalExpression[operator='??'][right.value=0]:not(:has(CallExpression[callee.property.name='get']))",
          message: "A value the server did not serve is unknown, never 0: branch on the absence.",
        },
      ],
    },
  },
  // `vitest.config.ts` isolates no file, so a mock misses a module another file loaded first: a fact
  // mounts the real providers (`lib/test-utils/in-workspace.ts`) and serves their reads off `fetch`.
  {
    files: ["**/__tests__/**"],
    rules: {
      "no-restricted-syntax": [
        "error",
        {
          selector:
            "CallExpression[callee.object.name='vi'][callee.property.name=/^(mock|doMock)$/]",
          message: "Mount the real provider (lib/test-utils/in-workspace.ts) and serve its reads off `fetch`: a mock silently misses a module another file loaded.",
        },
      ],
    },
  },
  globalIgnores([
    "out/**",
  ]),
  { rules: { "no-restricted-imports": ["error", { patterns: BARRELS }] } },
  // The shared parts, the account, the sign-in and the bulletins know no campaign; the Usage tab alone links to them.
  {
    files: ["components/{ui,account,login,onboarding}/**", "components/shell/Bulletins.tsx", "lib/api/{errors,reads}.ts", "lib/plot-axis.ts", "lib/state/auth.tsx"],
    ignores: ["components/account/AccountUsageTab.tsx"],
    rules: { "no-restricted-imports": ["error", { patterns: [...BARRELS, CAMPAIGN] }] },
  },
]);

export default eslintConfig;
