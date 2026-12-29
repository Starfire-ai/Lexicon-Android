#!/usr/bin/env python3
"""Apply the approved Lexora 1.3.0 source updates safely and idempotently."""
from pathlib import Path
import json

ROOT = Path(".")
config_path = ROOT / "capacitor.config.json"
config = json.loads(config_path.read_text(encoding="utf-8"))
if config.get("appId") != "com.lexicon.wordgames":
    raise SystemExit("Refusing to change unexpected Android package ID.")
config["appName"] = "Lexora"
config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")

# Remove the old sharing row and replace it with an explicit manual update check.
old_share = """  box.appendChild(linkRow('Share Lexicon', 'Tell a friend', async () => { try { if (navigator.share) await navigator.share({ title: 'Lexicon', text: 'Try Lexicon: 20 offline word games that teach you real vocabulary.' }); else toast('Sharing is not available on this device'); } catch (e) {} }));"""
new_update = """  sec('Updates'); box.appendChild(linkRow('Check for updates', 'Check whether a newer Lexora version is available', () => { if (window.lexoraCheckForUpdates) window.lexoraCheckForUpdates(); else toast('Update checking is unavailable in this build', 'neutral'); }));"""
for rel in ("src/shell.js", "www/index.html"):
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    if old_share in s:
        s = s.replace(old_share, new_update, 1)
    elif "Check for updates" not in s:
        raise SystemExit(f"Could not locate the expected Share Lexicon row in {rel}; refusing an unsafe edit.")
    s = s.replace("About Lexicon", "About Lexora")
    s = s.replace("Lexicon", "Lexora")
    p.write_text(s, encoding="utf-8")

# Update the source template's visible app branding as well.
template = ROOT / "template.html"
template_text = template.read_text(encoding="utf-8").replace("Lexicon", "Lexora")
template.write_text(template_text, encoding="utf-8")

# Keep the Word Connect gesture path smooth while retaining the original selection logic.
old_path = r"""    path.forEach((i, k) => { const r = nodes[i].getBoundingClientRect(); const x = r.left - b.left + 22, y = r.top - b.top + 22; d += (k ? 'L' : 'M') + x + ' ' + y; });
    svg.innerHTML = d ? `<path d="${d}" fill="none" stroke="#6F55FF" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" opacity=".5"/>` : '';"""
new_path = r"""    const pts = path.map((i) => { const r = nodes[i].getBoundingClientRect(); return { x: r.left - b.left + 22, y: r.top - b.top + 22 }; });
    if (pts.length) {
      d = `M ${pts[0].x} ${pts[0].y}`;
      for (let i = 1; i < pts.length - 1; i++) {
        const mid = { x: (pts[i].x + pts[i + 1].x) / 2, y: (pts[i].y + pts[i + 1].y) / 2 };
        d += ` Q ${pts[i].x} ${pts[i].y} ${mid.x} ${mid.y}`;
      }
      if (pts.length > 1) d += ` L ${pts[pts.length - 1].x} ${pts[pts.length - 1].y}`;
    }
    svg.innerHTML = d ? `<path d="${d}" fill="none" stroke="#6F55FF" stroke-width="12" stroke-linecap="round" stroke-linejoin="round" opacity=".72"/><path d="${d}" fill="none" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" opacity=".55"/>` : '';"""
for rel in ("src/games1.js", "www/index.html"):
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    if old_path in s:
        s = s.replace(old_path, new_path, 1)
    elif "const pts = path.map((i)" not in s:
        raise SystemExit(f"Could not locate Word Connect path renderer in {rel}; refusing an unsafe edit.")
    p.write_text(s, encoding="utf-8")

# Give every game a concise identity line and its own accent context in the stage header.
shell = ROOT / "src/shell.js"
shell_text = shell.read_text(encoding="utf-8")
shell_text = shell_text.replace("'No. Every game, the dictionary and the music work fully offline.'", "'The games, dictionary and music work offline. Checking for or downloading an app update requires an internet connection.'")
stage_line = "  $('#stage-title').textContent = m.name; $('#stage-level').innerHTML ="
if stage_line in shell_text:
    shell_text = shell_text.replace(stage_line, "  $('#stage-title').textContent = m.name;\n  $('#stage').dataset.game = id; $('#stage').style.setProperty('--b', c[1]);\n  const stageSubtitle = $('#stage-subtitle'); if (stageSubtitle) stageSubtitle.textContent = m.sub;\n  $('#stage-level').innerHTML =", 1)
elif "stageSubtitle = $('#stage-subtitle')" not in shell_text:
    raise SystemExit("Could not locate the shared game-stage header.")
shell.write_text(shell_text, encoding="utf-8")

html_path = ROOT / "www/index.html"
html_text = html_path.read_text(encoding="utf-8")
title_markup = '<h2 id="stage-title" class="font-editorial text-lg text-ink leading-tight truncate"></h2><button id="stage-level"'
title_replacement = '<h2 id="stage-title" class="font-editorial text-lg text-ink leading-tight truncate"></h2><p id="stage-subtitle" class="stage-subtitle"></p><button id="stage-level"'
if title_markup in html_text:
    html_text = html_text.replace(title_markup, title_replacement, 1)
elif 'id="stage-subtitle"' not in html_text:
    raise SystemExit("Could not locate the shared game-stage title markup.")
html_text = html_text.replace("Lexicon is a fully offline app. It does not collect, send or share any personal data.", "Lexora keeps games, dictionary content and saved progress on your device. It does not use accounts, analytics or advertising.")
html_text = html_text.replace("There is no account, no advertising and no analytics. The app does not connect to the internet.", "An internet connection is used only when you manually check for or download an app update.")
html_text = html_text.replace("'No. Every game, the dictionary and the music work fully offline.'", "'The games, dictionary and music work offline. Checking for or downloading an app update requires an internet connection.'")
html_path.write_text(html_text, encoding="utf-8")

# Add a restrained visual refinement layer; preserve the app's existing blue/purple identity.
css = r"""
/* Lexora 1.3 — polished shared game and navigation interactions */
/* Consistent stage header for all 20 games; retain each game's accent colour. */
.stage { background-image: radial-gradient(760px 280px at 50% -7%, color-mix(in srgb, var(--a, #7C5CFF) 24%, transparent), transparent 74%), radial-gradient(560px 220px at 100% 100%, color-mix(in srgb, var(--b, #4B2FD6) 12%, transparent), transparent 72%); }
.stage-subtitle { color: var(--text-muted); font-size: 10px; line-height: 1.25; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: min(68vw, 340px); margin-top: 1px; }
.stage-bar > div:first-of-type { min-width: 0; }
#game-mount { overscroll-behavior: contain; }
#game-mount > * { animation: lexoraGameEnter .22s ease-out both; }
@keyframes lexoraGameEnter { from { opacity: .65; transform: translateY(5px); } to { opacity: 1; transform: none; } }

:root {
  --lexora-focus: #8b78ff;
  --lexora-ease: cubic-bezier(.2,.75,.25,1);
  --lexora-shadow: 0 8px 22px rgba(31, 24, 92, .09);
}
button, a, .surface-card, .setting-row, .game-card, .wheel-letter, .tile, .key, .ws-cell, .cw-cell, .bg-cell {
  transition: transform .18s var(--lexora-ease), box-shadow .18s var(--lexora-ease),
    background-color .18s ease, border-color .18s ease, color .18s ease, filter .18s ease;
  -webkit-tap-highlight-color: transparent;
}
button:active, .setting-row:active { transform: scale(.985); }
button:focus-visible, a:focus-visible, input:focus-visible {
  outline: 3px solid var(--lexora-focus); outline-offset: 3px;
}
.surface-card, .setting-row {
  box-shadow: 0 2px 0 color-mix(in srgb, var(--border-soft) 75%, transparent);
}
.game-card {
  isolation: isolate;
  box-shadow: 0 5px 0 color-mix(in srgb, var(--border-soft) 78%, transparent), var(--lexora-shadow);
}
.game-card:active { transform: translateY(2px) scale(.99); box-shadow: 0 2px 0 var(--border-soft); }
.gc-art, .cc-art, .dh-art { filter: drop-shadow(0 5px 8px rgba(13, 20, 65, .16)); }
.tile:active, .key:active, .bg-cell:active { transform: translateY(2px) scale(.97); }
.tile.sel, .tile.good, .tile.warn { filter: saturate(1.08); }
.wheel-letter.on {
  transform: scale(1.09);
  box-shadow: 0 0 0 4px color-mix(in srgb, #8b78ff 24%, transparent), 0 7px 18px #20145b35;
}
.ws-cell.ws-active, .bg-cell.on { box-shadow: 0 5px 14px rgba(70, 48, 190, .22); }
.sheet-panel, .lesson-card { box-shadow: 0 -12px 40px rgba(10, 8, 40, .16); }
.setting-row:focus-visible, .game-card:focus-visible { outline-offset: 4px; }
@media (hover:hover) and (pointer:fine) {
  .game-card:hover, .surface-card:hover { transform: translateY(-2px); box-shadow: 0 8px 22px rgba(31, 24, 92, .13); }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; transition-duration: .01ms !important; scroll-behavior: auto !important; }
}
"""
for rel in ("style.css",):
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    if "Lexora 1.3 — consistent premium interaction refinement" not in s:
        p.write_text(s.rstrip() + "\n\n" + css, encoding="utf-8")

# The built www/index.html contains the compiled CSS. Append the same refinement there.
p = ROOT / "www/index.html"
s = p.read_text(encoding="utf-8")
if "Lexora 1.3 — consistent premium interaction refinement" not in s:
    marker = "</style>"
    pos = s.rfind(marker)
    if pos < 0:
        raise SystemExit("Could not find compiled style closing tag.")
    s = s[:pos] + css + "\n" + s[pos:]
p.write_text(s, encoding="utf-8")


# Surface the IPA transcription in dictionary cards. The same source is embedded
# in www/index.html, so update both source and the compiled offline page.
for rel in ("src/core.js", "www/index.html"):
    p = ROOT / rel
    s = p.read_text(encoding="utf-8")
    replacements = [
        ("cat: Dict.cats[e[7]] };", "cat: Dict.cats[e[7]], pron: e[8] || '' };"),
        ("cat: Dict.cats[s[5]] }))", "cat: Dict.cats[s[5]], pron: s[6] || '' }))"),
        ('<span class="italic text-muted mr-1.5">${esc(s.pos)}</span>${esc(s.def)}</p>',
         '<span class="italic text-muted mr-1.5">${esc(s.pos)}</span>${s.pron ? `<span class="text-xs text-muted font-mono ml-1">/${esc(s.pron)}/</span>` : \'\'}${esc(s.def)}</p>')
    ]
    for old, new in replacements:
        if old in s:
            s = s.replace(old, new, 1)
        elif new not in s:
            raise SystemExit(f"Could not safely add pronunciation display in {rel}: {old[:50]}")
    p.write_text(s, encoding="utf-8")

# Preserve all existing dictionary shards, game registrations, save key and launcher resources.
core = (ROOT / "src/core.js").read_text(encoding="utf-8")
if "const SAVE_KEY = 'lexicon_v4';" not in core:
    raise SystemExit("Save key changed unexpectedly; refusing to continue.")
if not (ROOT / "resources/icon.png").is_file():
    raise SystemExit("Original launcher icon asset is missing.")
if not (ROOT / "www/data/core.json.gz").is_file():
    raise SystemExit("Original offline dictionary data is missing.")

print("Lexora source patch applied: branding, manual-update entry, Word Connect path, interaction polish.")
print("Preserved: package ID, save key, original icon, offline dictionary assets and game source.")
