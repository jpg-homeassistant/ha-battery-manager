import { defineConfig } from "vite";

export default defineConfig({
  base: "./",
  build: {
    assetsInlineLimit: 0,
    target: "es2022",
    rolldownOptions: {
      input: "src/panel.ts",
      output: {
        entryFileNames: "panel.js",
        assetFileNames: "styles/[name]-[hash][extname]",
      },
    },
    minify: true,
    sourcemap: false,
    license: { fileName: "panel-licenses.md" },
  },
});
