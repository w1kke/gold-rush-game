import { access, readdir, readFile, stat } from 'node:fs/promises';
import { basename, extname, join, relative } from 'node:path';

if (process.env.GR_RELEASE !== 'e1') throw new Error('build:release requires GR_RELEASE=e1');

const root = process.cwd();
const dist = join(root, 'dist');
const files = await walk(dist);
// A guard must never clear a subject it did not read. With no dist/ every check below iterates
// an empty list and the summary line reports an affirmative all-clear over zero bytes (s1251).
if (!files.length) fail(`no build to check — ${dist} is missing or empty; run \`npm run build:release\` first`);
const textFiles = files.filter((file) => ['.css', '.html', '.js', '.json'].includes(extname(file)));
const laterEpoch = /epoch-(?:[2-9]|10)-/;
for (const file of textFiles) {
  const text = await readFile(file, 'utf8');
  if (laterEpoch.test(text)) fail(`later epoch manifest id in ${relative(dist, file)}`);
  if (/t[3-8]-the-(?:refinery|boat|deep-reactor|calculating-house|starship|colony-seed)/.test(text)) {
    fail(`later ceremony script in ${relative(dist, file)}`);
  }
  for (const match of text.matchAll(/\.\.\/\.\.\/assets\/((?:pilots|raw)\/[^"'`?\)]+)/g)) {
    const sourceAsset = match[1];
    if (sourceAsset.includes('${')) continue;
    await access(join(root, 'assets', sourceAsset)).catch(() => {
      fail(`missing source asset ${sourceAsset} referenced by ${relative(dist, file)}`);
    });
  }
}
// Dist filenames are `<module>-<hash>-diet-<fingerprint><ext>` (vite.config.ts:51-53). That hash is
// 8 chars of base64url and MAY contain '-' (187 of 1869 did at s1382), so an era pattern matched
// against the whole basename can fire on hash text: rolldown minted `e4-RHTJh` for the E1 frame
// char-bandit-base-sheet-walk8-r2c6, and this check read it as an E4 leak and held the release door
// shut on CLEAN MAIN. Match the module name only, and anchor the tail with `$` so a genuine era
// suffix (`icons-e2`, `...-e4`) is still caught once the hash is stripped (F-1382-1).
const moduleName = (file) => basename(file, extname(file)).replace(/-[A-Za-z0-9_-]{8}-diet-[0-9a-f]{8}$/, '');
const laterEraNamed = files.filter((file) => /(?:^|[.-])e(?:[2-9]|10)(?:[.-]|$)/.test(moduleName(file)));
if (laterEraNamed.length) fail(`later era assets emitted: ${laterEraNamed.map((file) => basename(file)).slice(0, 8).join(', ')}`);
const laterEraAssets = files.map((file) => basename(file)).filter((file) =>
  /^(?:boss-railcar-|char-(?:railtough|steamwrecker|coalthief)-|bld-boiler-house-|ceremony-stage-t(?:[2-9]|10)-|kit-era-(?:[2-9]|10)-)/.test(file),
);
if (laterEraAssets.length) fail(`later era assets emitted: ${laterEraAssets.slice(0, 8).join(', ')}`);

const bytes = (await Promise.all(files.map((file) => stat(file)))).reduce((sum, entry) => sum + entry.size, 0);
console.log(`[release-build] E1-only: ${files.length} files, ${bytes} bytes, zero later-era names or missing concrete source assets`);

async function walk(dir) {
  const entries = await readdir(dir, { withFileTypes: true }).catch(() => []);
  return (await Promise.all(entries.map((entry) => {
    const path = join(dir, entry.name);
    return entry.isDirectory() ? walk(path) : [path];
  }))).flat();
}

function fail(message) {
  throw new Error(`[release-build] ${message}`);
}
