import {readFileSync, writeFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {resolve} from "node:path";

const [root, name] = process.argv.slice(2);
const exporter = resolve(root, "renderers/shared/svg-bake.mjs");
const {extractCanonicalSvg, bakeSvg, assertCamoSafeSvg} = await import(pathToFileURL(exporter));
const page = readFileSync(`docs/interactive/${name}.html`, "utf8");
const svg = bakeSvg(extractCanonicalSvg(page), {theme: "light", diagramType: "architecture"});
assertCamoSafeSvg(svg);
writeFileSync(`docs/diagrams/${name}.svg`, svg);

// Keep the raster input compatible with Inkscape's CSS parser.
const raster = svg.replace(/<style><!\[CDATA\[([\s\S]*?)\]\]><\/style>/, (_, css) => {
    const rules = css.split("\n").filter(line => /^\.[catm]-[\w-]+ \{/.test(line));
    for (const [, cls, fill, stroke] of css.matchAll(/rect\.(c-\w+)\[data-animate="node"\] \{ fill: (#[a-f0-9]+); stroke: (#[a-f0-9]+);/g)) {
        rules.push(`.${cls} { fill: ${fill}; stroke: ${stroke}; }`);
    }
    return `<style>text{font-family:DejaVu Sans Mono}
        ${rules.join("\n")}
        .semantic-sigil{fill:none;stroke:#334155;stroke-width:1.45}
        .sigil-badge{stroke:none;fill:#e3eaf0}
        .sigil-fill{stroke:none;fill:#334155}
        .c-grid{stroke:none;fill:none}</style>`;
});
writeFileSync(`.archify/${name}/raster.svg`, raster);
