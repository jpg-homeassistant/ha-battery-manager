import ts from "typescript";
import { defineConfig } from "vite";

// Compact the static parts of Lit templates while preserving expressions and
// intentional inline spaces. This panel has no preformatted HTML or CSS strings.
function compactPanelTemplates() {
  return {
    name: "compact-panel-templates",
    enforce: "pre",
    transform(source, id) {
      if (!id.endsWith("/src/panel.ts")) return;
      const file = ts.createSourceFile(id, source, ts.ScriptTarget.Latest, true);
      const edits = [];
      function visit(node) {
        if (ts.isTaggedTemplateExpression(node) && ts.isIdentifier(node.tag)) {
          const tag = node.tag.text;
          if (tag === "html" || tag === "css") {
            const template = node.template;
            const parts = ts.isTemplateExpression(template)
              ? [template.head, ...template.templateSpans.map((span) => span.literal)]
              : [template];
            for (const part of parts) {
              const start = part.getStart(file);
              const original = source.slice(start, part.end);
              const compact = tag === "css"
                ? original.replace(/\s+/g, " ").replace(/\s*([{}:;,])\s*/g, "$1").replace(/;}/g, "}")
                : original.replace(/\n[ \t]*/g, " ").replace(/> +</g, "><");
              edits.push({ start, end: part.end, compact });
            }
          }
        }
        ts.forEachChild(node, visit);
      }
      visit(file);
      for (const { start, end, compact } of edits.sort((a, b) => b.start - a.start)) {
        source = source.slice(0, start) + compact + source.slice(end);
      }
      return source;
    },
  };
}

export default defineConfig({
  plugins: [compactPanelTemplates()],
  build: {
    target: "es2022",
    rolldownOptions: {
      input: "src/panel.ts",
      output: { entryFileNames: "panel.js" },
    },
    minify: true,
    sourcemap: false,
    license: { fileName: "panel-licenses.md" },
  },
});
