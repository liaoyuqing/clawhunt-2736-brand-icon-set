#!/usr/bin/env node
// Regenerate docs/checks/figma-structure.json from the .fig using the pinned parsers.
// Install: npm ci     Run: npm run snapshot:fig     Node.js >= 18, ESM.
// Semantic decode comes from @open-pencil/cli (scene tree) and openfig-core (stored nodes).
// Both are independent open-source fig-kiwi parsers, not a Figma validator.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join, resolve } from "node:path";
import { parseFig } from "openfig-core";

const require = createRequire(import.meta.url);
const figPath = process.argv[2] ?? "figma/2736-brand-icon-components.fig";
const outPath = process.argv[3] ?? "docs/checks/figma-structure.json";
const pkg = JSON.parse(readFileSync(resolve("package.json"), "utf8"));
const cliPkgPath = require.resolve("@open-pencil/cli/package.json");
const cliPkg = JSON.parse(readFileSync(cliPkgPath, "utf8"));
const figPkgPath = join(dirname(require.resolve("openfig-core")), "..", "package.json");
const figPkg = JSON.parse(readFileSync(figPkgPath, "utf8"));
const pin = pkg.devDependencies ?? {};
if (pin["@open-pencil/cli"] !== cliPkg.version || pin["openfig-core"] !== figPkg.version) {
  throw new Error(`installed parsers ${cliPkg.version}/${figPkg.version} do not match package.json pins`);
}

const bytes = readFileSync(figPath);
const cliBin = join(dirname(cliPkgPath), "bin", "openpencil.js");
const tree = JSON.parse(execFileSync(process.execPath, [cliBin, "tree", figPath, "--json"],
  { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }));
const doc = parseFig(new Uint8Array(bytes));

const sortObj = (o) => Object.fromEntries(Object.entries(o).sort(([a], [b]) => a.localeCompare(b)));
const countTypes = (nodes) => { const t = {}; for (const n of nodes) t[n.type] = (t[n.type] ?? 0) + 1; return sortObj(t); };
const walk = (n, out = []) => { out.push(n); for (const c of n.children ?? []) walk(c, out); return out; };

const artboards = tree.children.map((board) => {
  const inst = walk(board).filter((n) => n.type === "INSTANCE");
  const dims = {};
  for (const n of inst) { const k = `${Math.round(n.w)}x${Math.round(n.h)}`; dims[k] = (dims[k] ?? 0) + 1; }
  return { name: board.name, type: board.type, width: board.w, height: board.h,
    childCount: (board.children ?? []).length, instanceCount: inst.length, instanceDims: sortObj(dims) };
});
const sceneNodes = tree.children.flatMap((board) => walk(board));
const sets = (tree.children[0].children ?? []).filter((n) => n.type === "COMPONENT_SET");
const items = sets.map((s) => ({ name: s.name, width: s.w, height: s.h,
  variants: (s.children ?? []).map((v) => ({ name: v.name, type: v.type, width: v.w, height: v.h })) }));
const allHaveStyleLineAndFill = items.length > 0 && items.every((s) => {
  const names = s.variants.map((v) => v.name).sort();
  return s.variants.length === 2 && names[0] === "Style=fill" && names[1] === "Style=line"
    && s.variants.every((v) => v.type === "COMPONENT");
});

const snapshot = {
  schema: "2736-fig-structure/1",
  source: { file: figPath.replaceAll("\\", "/"), bytes: bytes.length,
    sha256: createHash("sha256").update(bytes).digest("hex") },
  parsers: {
    scene: { package: "@open-pencil/cli", version: cliPkg.version,
      command: "openpencil tree figma/2736-brand-icon-components.fig --json", official: false },
    stored: { package: "openfig-core", version: figPkg.version,
      command: "node tools/fig_structure_audit.mjs figma/2736-brand-icon-components.fig", official: false }
  },
  page: { name: tree.page },
  artboards,
  componentSets: { count: sets.length, allHaveStyleLineAndFill, items },
  sceneCounts: { totalNodes: sceneNodes.length, types: countTypes(sceneNodes) },
  storedCounts: { nodes: doc.nodes.length, types: countTypes(doc.nodes), header: doc.header }
};
writeFileSync(outPath, JSON.stringify(snapshot, null, 2) + "\n", "utf8");
console.log(`wrote ${outPath}: page=${snapshot.page.name} sets=${sets.length} variants=${items.reduce((n, s) => n + s.variants.length, 0)} sceneNodes=${sceneNodes.length} storedNodes=${doc.nodes.length}`);
