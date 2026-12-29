#!/usr/bin/env python3
"""Inject the manual GitHub Releases updater into the compiled Lexora web app."""
from pathlib import Path
import os

p = Path("www/index.html")
html = p.read_text(encoding="utf-8")
version = os.environ.get("LEXORA_VERSION", "1.3.0")
if not version or any(ch not in "0123456789." for ch in version):
    raise SystemExit("Invalid Lexora version.")

script = r"""
<script id="lexora-manual-updater">
(() => {
  const CURRENT_VERSION = "__LEXORA_VERSION__";
  const RELEASES = "https://api.github.com/repos/Starfire-ai/Lexicon-Android/releases/latest";
  const compare = (a, b) => {
    const x = a.split(".").map(Number), y = b.split(".").map(Number);
    for (let i = 0; i < 3; i++) {
      if ((x[i] || 0) > (y[i] || 0)) return 1;
      if ((x[i] || 0) < (y[i] || 0)) return -1;
    }
    return 0;
  };
  window.lexoraCheckForUpdates = async () => {
    const say = (message, kind = "neutral") => {
      if (typeof toast === "function") toast(message, kind);
      else window.alert(message);
    };
    say("Checking for Lexora updates…");
    try {
      const response = await fetch(RELEASES, { headers: { Accept: "application/vnd.github+json" }, cache: "no-store" });
      if (!response.ok) throw new Error("GitHub could not be reached (HTTP " + response.status + ").");
      const release = await response.json();
      const latest = String(release.tag_name || "").replace(/^v/, "");
      if (!/^\d+\.\d+\.\d+$/.test(latest)) throw new Error("The latest release version is invalid.");
      if (compare(latest, CURRENT_VERSION) <= 0) {
        say("Lexora is up to date (v" + CURRENT_VERSION + ").", "success");
        return;
      }
      const asset = (release.assets || []).find(a => a.name === "latest.json");
      if (!asset) throw new Error("The update manifest is missing from the latest release.");
      const mr = await fetch(asset.browser_download_url, { cache: "no-store" });
      if (!mr.ok) throw new Error("Could not retrieve update details.");
      const manifest = await mr.json();
      if (manifest.version !== latest || manifest.packageName !== "com.lexicon.wordgames" ||
          !/^https:\/\/.+\.apk$/i.test(manifest.apk || "") ||
          !/^[a-f0-9]{64}$/i.test(manifest.sha256 || "")) {
        throw new Error("The update details failed validation.");
      }
      if (!window.confirm("Lexora v" + latest + " is available. Download and install it now?")) return;
      const updater = window.Capacitor && window.Capacitor.Plugins && window.Capacitor.Plugins.LexoraUpdater;
      if (!updater) throw new Error("The Android installer component is unavailable in this build.");
      await updater.downloadAndInstall({ url: manifest.apk, sha256: manifest.sha256 });
      say("The update has been downloaded. Follow Android's installation prompt.", "success");
    } catch (error) {
      say("Update check failed: " + (error && error.message ? error.message : "Unknown error"), "error");
    }
  };
})();
</script>
""".replace("__LEXORA_VERSION__", version)

# Remove the previous automatic banner updater; updates are now user-initiated in Settings.
if 'id="lexora-direct-updater"' in html:
    start = html.index('<script id="lexora-direct-updater">')
    end = html.index("</script>", start) + len("</script>")
    html = html[:start] + html[end:]

if 'id="lexora-manual-updater"' not in html:
    if "</body>" not in html:
        raise SystemExit("Could not locate the closing body tag.")
    html = html.replace("</body>", script + "\n</body>", 1)
else:
    start = html.index('<script id="lexora-manual-updater">')
    end = html.index("</script>", start) + len("</script>")
    html = html[:start] + script.strip() + html[end:]

p.write_text(html, encoding="utf-8")
print("Manual GitHub Releases updater installed for Lexora", version)
