import { stripVTControlCharacters } from "node:util";
import { chromium } from "playwright";

export function launchDiagnostic(error) {
  const message = stripVTControlCharacters(String(error?.message ?? error));
  const library = /(?:error while loading shared libraries:\s*)([\w.+-]+)[^\r\n]*/i.exec(message);
  const exit = /exitCode=(-?\d+)/.exec(message);
  if (/Executable doesn't exist at/i.test(message)) {
    return "Chromium executable is missing. Run playwright install chromium from frontend.";
  }
  if (library) {
    return "Chromium is missing native library " + library[1] +
      (exit ? " (browser exit " + exit[1] + ")" : "") +
      ". On Ubuntu/WSL2 run playwright install-deps --dry-run chromium from frontend.";
  }
  return "Chromium could not start" + (exit ? " (browser exit " + exit[1] + ")" : "") +
    ". Check the Playwright host requirements and the local browser installation.";
}

if (process.argv[2] === "--probe") {
  let browser;
  try {
    browser = await chromium.launch({timeout: 15_000});
  } catch (error) {
    console.error(launchDiagnostic(error));
    process.exitCode = 1;
  } finally {
    await browser?.close();
  }
}
