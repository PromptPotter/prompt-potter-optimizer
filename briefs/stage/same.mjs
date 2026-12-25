// Are two folders of `shoot.mjs` pictures the same, pixel by pixel?
//
//   node same.mjs <before> <after> [--out DIR] [--repo DIR]
//
// says for every picture `equal`, or how many pixels differ and in which box, and leaves `<name>.png` in DIR for each that
// differs: before | after | the differing pixels in red. Take both folders with the same `--now`, over the same laid runs.
import { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { parseArgs } from "node:util";
import { browserAlone } from "./shoot.mjs";

const { values, positionals } = parseArgs({ options: { out: { type: "string", default: "differs" }, repo: { type: "string" } }, allowPositionals: true });
const [before, after] = positionals;
const pictures = (folder) => readdirSync(folder).filter((name) => name.endsWith(".png") && !name.endsWith("-failed.png"));
const names = [...new Set([...pictures(before), ...pictures(after)])].sort();
const engine = await browserAlone(values.repo);
const page = await engine.newPage();
const inlined = (folder, name) => existsSync(join(folder, name)) && `data:image/png;base64,${readFileSync(join(folder, name)).toString("base64")}`;
let equal = 0;
const moved = [];
for (const name of names) {
  const [a, b] = [inlined(before, name), inlined(after, name)];
  if (!a || !b) {
    moved.push(`${name}: only in ${a ? before : after}`);
    continue;
  }
  const told = await page.evaluate(async ([a, b]) => {
    const drawn = async (url) => {
      const image = await createImageBitmap(await (await fetch(url)).blob());
      const pen = new OffscreenCanvas(image.width, image.height).getContext("2d", { willReadFrequently: true });
      pen.drawImage(image, 0, 0);
      return { image, data: pen.getImageData(0, 0, image.width, image.height).data };
    };
    const [one, two] = [await drawn(a), await drawn(b)];
    const [w, h] = [Math.max(one.image.width, two.image.width), Math.max(one.image.height, two.image.height)];
    if (one.image.width !== two.image.width || one.image.height !== two.image.height) return { size: `${one.image.width}x${one.image.height} against ${two.image.width}x${two.image.height}` };
    const marks = new ImageData(w, h);
    let [count, left, top, right, bottom] = [0, w, h, 0, 0];
    for (let i = 0; i < one.data.length; i += 4) {
      if (one.data[i] === two.data[i] && one.data[i + 1] === two.data[i + 1] && one.data[i + 2] === two.data[i + 2]) continue;
      const [x, y] = [(i / 4) % w, Math.floor(i / 4 / w)];
      count += 1;
      [left, top, right, bottom] = [Math.min(left, x), Math.min(top, y), Math.max(right, x), Math.max(bottom, y)];
      marks.data.set([255, 0, 0, 255], i);
    }
    if (!count) return null;
    const sheet = new OffscreenCanvas(w * 3 + 40, h);
    const pen = sheet.getContext("2d");
    pen.drawImage(one.image, 0, 0);
    pen.drawImage(two.image, w + 20, 0);
    pen.putImageData(marks, 2 * w + 40, 0);
    const bytes = new Uint8Array(await (await sheet.convertToBlob()).arrayBuffer());
    let text = "";
    for (let i = 0; i < bytes.length; i += 8192) text += String.fromCharCode(...bytes.subarray(i, i + 8192));
    return { count, box: `${left},${top} to ${right},${bottom} of ${w}x${h}`, sheet: btoa(text) };
  }, [a, b]);
  if (!told) {
    equal += 1;
    continue;
  }
  if (told.sheet) {
    mkdirSync(values.out, { recursive: true });
    writeFileSync(join(values.out, name), Buffer.from(told.sheet, "base64"));
  }
  moved.push(`${name}: ${told.size ? `another size, ${told.size}` : `${told.count} pixels differ, ${told.box}`}`);
}
await engine.close();
console.log(`${equal} of ${names.length} pictures equal`);
for (const line of moved) console.log(`  ${line}`);
process.exitCode = moved.length ? 1 : 0;
