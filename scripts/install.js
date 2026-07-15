#!/usr/bin/env node

const { spawnSync } = require("child_process");
const fs = require("fs");
const os = require("os");
const path = require("path");

function usage() {
  console.log(`
Codex Bug Reproducer installer

Usage:
  npx codex-bug-reproducer
  codex-bug-reproducer --skills-dir ~/.codex/skills

Options:
  --skills-dir PATH     Install into a custom Codex skills directory
  --dry-run             Print source, destination, and version without writing
  --require-python      Exit non-zero if python3 is missing or scripts fail compile
  --help                Show this help
`);
}

function expandHome(value) {
  if (!value) return value;
  if (value === "~") return os.homedir();
  if (value.startsWith("~/")) return path.join(os.homedir(), value.slice(2));
  return value;
}

function parseArgs(argv) {
  const options = {};
  for (let index = 0; index < argv.length; index += 1) {
    const arg = argv[index];
    if (arg === "--help" || arg === "-h") {
      options.help = true;
      continue;
    }
    if (arg === "--dry-run") {
      options.dryRun = true;
      continue;
    }
    if (arg === "--require-python") {
      options.requirePython = true;
      continue;
    }
    if (arg === "--skills-dir") {
      const value = argv[index + 1];
      if (!value) throw new Error("--skills-dir requires a value");
      options.skillsDir = expandHome(value);
      index += 1;
      continue;
    }
    throw new Error(`Unknown option: ${arg}`);
  }
  return options;
}

function defaultSkillsDir() {
  const codexHome = process.env.CODEX_HOME || path.join(os.homedir(), ".codex");
  return path.join(codexHome, "skills");
}

function packageVersion() {
  const pkgPath = path.resolve(__dirname, "..", "package.json");
  const pkg = JSON.parse(fs.readFileSync(pkgPath, "utf8"));
  return pkg.version || "0.0.0";
}

function readInstalledVersion(destination) {
  const versionPath = path.join(destination, "VERSION");
  if (!fs.existsSync(versionPath)) return null;
  try {
    return fs.readFileSync(versionPath, "utf8").trim() || null;
  } catch {
    return null;
  }
}

function copyDirectory(source, destination) {
  fs.mkdirSync(destination, { recursive: true });
  for (const entry of fs.readdirSync(source, { withFileTypes: true })) {
    const sourcePath = path.join(source, entry.name);
    const destinationPath = path.join(destination, entry.name);
    if (entry.isDirectory()) copyDirectory(sourcePath, destinationPath);
    else if (entry.isFile()) fs.copyFileSync(sourcePath, destinationPath);
  }
}

function checkPython(destination, requirePython) {
  const versionCheck = spawnSync("python3", ["--version"], { encoding: "utf8" });
  if (versionCheck.status !== 0) {
    const message =
      "Warning: python3 not found. Bug Reproducer scripts require Python 3.";
    if (requirePython) {
      throw new Error(message.replace(/^Warning: /, ""));
    }
    console.warn(message);
    return;
  }
  const versionText = (versionCheck.stdout || versionCheck.stderr || "").trim();
  console.log(`Python check: ${versionText}`);

  const scriptsDir = path.join(destination, "scripts");
  if (!fs.existsSync(scriptsDir)) return;
  const scriptFiles = fs
    .readdirSync(scriptsDir)
    .filter((name) => name.endsWith(".py"))
    .map((name) => path.join(scriptsDir, name));
  if (!scriptFiles.length) return;

  const compile = spawnSync("python3", ["-m", "py_compile", ...scriptFiles], {
    encoding: "utf8",
  });
  if (compile.status !== 0) {
    const detail = (compile.stderr || compile.stdout || "py_compile failed").trim();
    const message = `Warning: python3 could not compile installed scripts: ${detail}`;
    if (requirePython) {
      throw new Error(message.replace(/^Warning: /, ""));
    }
    console.warn(message);
    return;
  }
  console.log(`Python compile: ok (${scriptFiles.length} scripts)`);
}

function main() {
  const options = parseArgs(process.argv.slice(2));
  if (options.help) {
    usage();
    return;
  }

  const version = packageVersion();
  const source = path.resolve(__dirname, "..", "bug-reproducer");
  const skillsDir = path.resolve(options.skillsDir || defaultSkillsDir());
  const destination = path.join(skillsDir, "bug-reproducer");
  if (!fs.existsSync(source)) throw new Error(`Cannot find bundled skill at ${source}`);
  if (path.basename(destination) !== "bug-reproducer") {
    throw new Error(`Refusing to install: destination must end with bug-reproducer (${destination})`);
  }

  const previousVersion = readInstalledVersion(destination);

  if (options.dryRun) {
    console.log("Dry run — no files will be written.");
    console.log(`Package version: ${version}`);
    console.log(`Source: ${source}`);
    console.log(`Destination: ${destination}`);
    if (previousVersion) {
      console.log(`Currently installed: bug-reproducer@${previousVersion}`);
    } else if (fs.existsSync(destination)) {
      console.log("Destination exists (no VERSION stamp).");
    } else {
      console.log("Destination does not exist yet.");
    }
    return;
  }

  if (previousVersion) {
    console.log(`Replacing bug-reproducer@${previousVersion} with @${version}`);
  } else if (fs.existsSync(destination)) {
    console.log(`Replacing existing bug-reproducer install with @${version}`);
  }

  fs.mkdirSync(skillsDir, { recursive: true });
  fs.rmSync(destination, { recursive: true, force: true });
  copyDirectory(source, destination);

  fs.writeFileSync(path.join(destination, "VERSION"), version + "\n", "utf8");
  const meta = {
    version,
    installedAt: new Date().toISOString(),
    package: "codex-bug-reproducer",
  };
  fs.writeFileSync(
    path.join(destination, "INSTALL_META.json"),
    JSON.stringify(meta, null, 2) + "\n",
    "utf8"
  );

  console.log(`Installed bug-reproducer skill v${version} at ${destination}`);
  checkPython(destination, Boolean(options.requirePython));
  console.log("");
  console.log("Restart Codex, then run:");
  console.log("  Use $bug-reproducer to scan this codebase for likely bugs, rank the strongest candidates, and ask before creating tests or changing code.");
}

try {
  main();
} catch (error) {
  console.error(`Error: ${error.message}`);
  process.exit(1);
}
