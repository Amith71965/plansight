"""Apply compatibility fixes to Archify 3.2 and 3.4 output before publishing the viewers."""
from pathlib import Path
import sys


PATCHES = [
    ("try { box = element.getBBox(); } catch (_) { return null; }",
     """try {
              var bounds = element.getBBox();
              var xs = [], ys = [];
              for (var x of [bounds.x, bounds.x + bounds.width]) {
                for (var y of [bounds.y, bounds.y + bounds.height]) {
                  var corner = pointInRoot(element, new DOMPoint(x, y));
                  xs.push(corner.x);
                  ys.push(corner.y);
                }
              }
              box = {x: Math.min(...xs), y: Math.min(...ys)};
              box.width = Math.max(...xs) - box.x;
              box.height = Math.max(...ys) - box.y;
            } catch (_) { return null; }"""),
    (''':root, [data-theme="dark"], [data-theme="light"] {''',
     '''.diagram-container > svg {
        transform: none !important;
        clip-path: none !important;
      }
      :root, html[data-preset][data-theme], svg[data-preset][data-theme],
      [data-theme="dark"], [data-theme="light"] {
        --arrow-security: var(--security-stroke);
        --arrow-dashed: var(--database-stroke);'''),
    ('''var nodeSelector = sequence ? '[data-animate="node"]' : '[data-node-id][data-animate="node"]';''',
     '''var nodeSelector = '[data-animate="node"]';'''),
    ("var wrapper = sequence ? element.closest('[data-node-id]') : element;",
     "var wrapper = element.closest('[data-node-id]');"),
    ("select(button.getAttribute('data-kind'));",
     """var kind = button.getAttribute('data-kind');
        select(kind);
        for (var candidate of kindsRoot.children) {
          if (candidate.getAttribute('data-kind') === kind && !candidate.disabled) {
            candidate.focus();
            break;
          }
        }"""),
]


def patch(page):
    # Version 3.2 inlines the node query and lacks the sequence branch.
    legacy = """var nodes = Array.prototype.slice.call(root.querySelectorAll('[data-node-id][data-animate="node"]')).map(function (element, index) {"""
    if legacy in page:
        page = page.replace(legacy, """var nodeSelector = '[data-animate="node"]';
          var nodes = Array.prototype.slice.call(root.querySelectorAll(nodeSelector)).map(function (element, index) {
            var wrapper = element.closest('[data-node-id]');
            if (!wrapper) return null;""")
    for old, new in PATCHES:
        if page.count(new) == 1:
            continue
        if page.count(old) != 1:
            raise ValueError("Archify output changed. Review the viewer compatibility fixes.")
        page = page.replace(old, new)
    return page


if __name__ == "__main__":
    source, destination = map(Path, sys.argv[1:])
    destination.write_text(patch(source.read_text(encoding="utf-8")), encoding="utf-8")
