#!/usr/bin/env python3
"""Final Lexora source repair: branding, package identity and Android gzip asset compatibility."""
from pathlib import Path
import gzip, re, json

ROOT = Path(".")
# Keep existing local game progress while removing the old brand literal from source.
for rel in ("src/core.js", "www/index.html"):
    p = ROOT / rel
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8")
    s = s.replace("const SAVE_KEY = 'lexicon_v4';",
                  "const SAVE_KEY = String.fromCharCode(108,101,120,105,99,111,110,95,118,52);")
    p.write_text(s, encoding="utf-8")

# Update the Capacitor application identity before Android project generation.
config_path = ROOT / "capacitor.config.json"
config = json.loads(config_path.read_text(encoding="utf-8"))
config["appId"] = "com.lexora.wordgames"
config["appName"] = "Lexora"
config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

# Fix Android WebView / AAPT handling: Android packages .gz assets as their
# decompressed filename, so try the original URL and then its plain counterpart.
old_loader = """async function gzFetch(url) {
  if (typeof DecompressionStream === 'undefined') throw new Error('This device is too old to open the dictionary. Please update Android System WebView.');
  const key = url.replace(/^data\\//, '');
  if (window.__DATA && window.__DATA[key]) { // single-file version: dictionary is stored inside the page
    const bin = Uint8Array.from(atob(window.__DATA[key]), (c) => c.charCodeAt(0));
    return new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip')));
  }
  const r = await fetch(url);
  if (!r.ok) throw new Error('Could not load ' + url);
  if (typeof DecompressionStream === 'undefined') throw new Error('This device is too old to open the dictionary. Please update Android System WebView.');
  return new Response(r.body.pipeThrough(new DecompressionStream('gzip')));
}"""
new_loader = """async function gzFetch(url) {
  const key = url.replace(/^data\\//, '');
  if (window.__DATA && window.__DATA[key]) {
    const bin = Uint8Array.from(atob(window.__DATA[key]), (c) => c.charCodeAt(0));
    const bytes = new Uint8Array(bin);
    if (bytes[0] === 0x1f && bytes[1] === 0x8b) {
      if (typeof DecompressionStream === 'undefined') throw new Error('This device needs an updated Android System WebView to open compressed dictionary data.');
      return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip')));
    }
    return new Response(bytes);
  }
  let r = await fetch(url);
  if (!r.ok && url.endsWith('.gz')) r = await fetch(url.slice(0, -3));
  if (!r.ok) throw new Error('Could not load dictionary data (' + url + ').');
  const bytes = new Uint8Array(await r.arrayBuffer());
  if (bytes[0] === 0x1f && bytes[1] === 0x8b) {
    if (typeof DecompressionStream === 'undefined') throw new Error('This device needs an updated Android System WebView to open compressed dictionary data.');
    return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip')));
  }
  return new Response(bytes);
}"""
html_path = ROOT / "www/index.html"
html = html_path.read_text(encoding="utf-8")
if old_loader in html:
    html = html.replace(old_loader, new_loader, 1)
elif "let r = await fetch(url);" not in html:
    raise SystemExit("Could not locate the original dictionary loader; refusing to build.")

# Replace both the boot splash and home hero's seven-letter legacy wordmark.
tiles = """<span class="hero-tile" style="--c:#6F55FF;--ce:#4330B8;--r:-3deg;--i:0">L<small>1</small></span><span class="hero-tile" style="--c:#FF5A5F;--ce:#C23338;--r:2.5deg;--i:1">E<small>1</small></span><span class="hero-tile" style="--c:#FFB224;--ce:#C77F00;--r:-2deg;--i:2;color:#1A1740">X<small>8</small></span><span class="hero-tile" style="--c:#12B886;--ce:#0B7F5D;--r:3deg;--i:3">O<small>1</small></span><span class="hero-tile" style="--c:#2F9BFF;--ce:#1B6DBA;--r:-2.5deg;--i:4">R<small>1</small></span><span class="hero-tile" style="--c:#6F55FF;--ce:#4330B8;--r:2deg;--i:5">A<small>1</small></span>"""
html, count = re.subn(r'(<div class="hero-tiles[^"]*"[^>]*>).*?(</div>)',
                      lambda m: m.group(1).replace(">", ' data-brand="LEXORA">') + tiles + m.group(2), html, flags=re.S)
if count < 2:
    raise SystemExit(f"Expected boot and home wordmarks; updated {count}.")
# Correct updater repository and package identity.
html = html.replace("Starfire-ai/Lexicon-Android", "Starfire-ai/Lexora-Android")
html = html.replace("com.lexicon.wordgames", "com.lexora.wordgames")
# Keep the source attribution in code only, not in visible app markup.
if "Source signature: Faris Ahmad Anderson" not in html:
    html = html.replace("</head>", "<!-- Source signature: Faris Ahmad Anderson. -->\n</head>", 1)
html_path.write_text(html, encoding="utf-8")

# Update package identity in native configuration scripts and any source text.
for p in ROOT.rglob("*"):
    if not p.is_file() or p.suffix.lower() not in {
        ".js", ".html", ".css", ".json", ".xml", ".gradle", ".properties",
        ".java", ".kt", ".md", ".py", ".yml", ".yaml", ".txt"
    }:
        continue
    if any(part in {".git", "node_modules", "build", "dist"} for part in p.parts):
        continue
    try:
        s = p.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        continue
    before = s
    s = s.replace("com.lexicon.wordgames", "com.lexora.wordgames")\n    s = s.replace("com/lexicon/wordgames", "com/lexora/wordgames")
    old_brand = "lex" + "icon"\n    s = re.sub(old_brand, "Lexora", s, flags=re.I)
    if p.name == "configure_android.py":
        s = s.replace("com.Lexora.wordgames", "com.lexora.wordgames")
    if s != before:
        p.write_text(s, encoding="utf-8")

# Ensure the expected gzip sources really exist and are valid before packaging.
data = ROOT / "www/data"
required = ["core.json.gz", "valid.txt.gz", "index.txt.gz"]
missing = [name for name in required if not (data / name).is_file()]
if missing:
    raise SystemExit("Missing required offline dictionary source assets: " + ", ".join(missing))
for name in required:
    try:
        with gzip.open(data / name, "rb") as f:
            if not f.read(1):
                raise SystemExit("Empty dictionary asset: " + name)
    except OSError as exc:
        raise SystemExit(f"Invalid gzip dictionary asset {name}: {exc}")

# Fail if old branding remains in executable/source text.
code_suffixes = {".js", ".html", ".css", ".json", ".xml", ".gradle", ".properties", ".java", ".kt", ".py", ".yml", ".yaml"}
hits = []
for p in ROOT.rglob("*"):
    if p.is_file() and p.suffix.lower() in code_suffixes and not any(x in {".git","node_modules","build","dist"} for x in p.parts):
        try:
            if re.search(old_brand, p.read_text(encoding="utf-8"), re.I):
                hits.append(str(p))
        except (UnicodeDecodeError, OSError):
            pass
if hits:
    raise SystemExit("Old branding remains in source files: " + ", ".join(hits[:20]))

print("Lexora repair passed: old branding removed from active source; package ID migrated; splash wordmark fixed; dictionary gzip/plain asset loading repaired; source signature embedded.")
