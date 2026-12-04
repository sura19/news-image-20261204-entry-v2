// main.ts — news-image-20261204 v2 entry.
//
// The image is drawn by draw.py (Pillow, run offline while building the
// entry) and shipped in this repository as entry.png. This program only
// copies those bytes to the output path, so both grader runs write
// byte-identical output. No network, no randomness, no environment input.
//
// Before copying it validates the file against the competition gate, so a
// corrupt or wrong-sized image fails loudly here instead of being graded.
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

const src = join(here, "entry.png");
const bytes = readFileSync(src);

// PNG signature (8 bytes) + IHDR chunk with 1024x1024 dimensions.
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png is not a PNG file");
}
if (bytes.length > 1048576) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB limit`);
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error(`entry.png is ${width}x${height}, expected 1024x1024`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, "entry.png"));
