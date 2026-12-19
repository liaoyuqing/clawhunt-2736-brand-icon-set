#!/usr/bin/env node
// Independent structural audit of a .fig file using openfig-core (fig-kiwi parser).
// Install: npm install --no-save --no-package-lock openfig-core@0.4.1
// Usage:   node tools/fig_structure_audit.mjs figma/2736-brand-icon-components.fig
// This counts nodes actually stored in the file (no instance expansion) and
// prints the fig-kiwi header. It is not a Figma validator.
import { readFileSync } from "node:fs";
import { parseFig } from "openfig-core";

const file = process.argv[2] ?? "figma/2736-brand-icon-components.fig";
const bytes = readFileSync(file);
const doc = parseFig(new Uint8Array(bytes));
const types = {};
for (const node of doc.nodes) types[node.type] = (types[node.type] ?? 0) + 1;
const sortedTypes = Object.fromEntries(Object.entries(types).sort(([a], [b]) => a.localeCompare(b)));
console.log(JSON.stringify({
  file,
  bytes: bytes.length,
  header: doc.header,
  storedNodes: doc.nodes.length,
  types: sortedTypes,
}, null, 2));
