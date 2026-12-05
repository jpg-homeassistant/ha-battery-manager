import { defineConfig } from "vite";

export default defineConfig({
  build: {
    target: "es2022",
    lib: {
      entry: "src/panel.ts",
      formats: ["es"],
      fileName: () => "panel.js",
    },
    minify: true,
    sourcemap: false,
    license: { fileName: "panel-licenses.md" },
  },
});
