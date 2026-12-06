import { defineConfig } from "vite";

export default defineConfig({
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
