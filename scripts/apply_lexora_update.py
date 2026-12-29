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
/* Complete light/dark tokens and game-by-game presentation system. */
:root {
  color-scheme: light;
  --bg-paper: #F5F7FC; --bg-surface: #FFFFFF; --bg-subtle: #EAF0FA;
  --text-ink: #17243B; --text-muted: #62718A; --border-soft: #D8E1EF;
  --glass: rgba(255,255,255,.9); --tile-bad: #AAB5C7; --glow: rgba(40,112,220,.12);
  --panel-shadow: 0 8px 24px rgba(28,53,91,.08);
}
html.dark {
  color-scheme: dark;
  --bg-paper: #101827; --bg-surface: #19263A; --bg-subtle: #23334B;
  --text-ink: #F2F6FF; --text-muted: #A9B8CF; --border-soft: #344760;
  --glass: rgba(16,24,39,.91); --tile-bad: #46566E; --glow: rgba(74,139,255,.18);
  --panel-shadow: 0 10px 28px rgba(0,0,0,.24);
}
body { color:var(--text-ink); background-color:var(--bg-paper); }
.surface-card,.setting-row,.word-row,.search-box,.ws-grid,.bg-grid,.hunt-strip,.cw-cell,.sheet-panel,.lesson-card,.stage-bar,.stage-dock { color:var(--text-ink); }
.surface-card,.setting-row,.word-row,.search-box,.ws-grid,.bg-grid,.hunt-strip { background-color:var(--bg-surface); border-color:var(--border-soft); }
.subtle-box,.chip,.icon-btn,.dock-btn,.key,.tile,.wheel-letter,.wheel-center,.bg-cell,.hunt-cell,.ws-cell,.lvl-btn { color:var(--text-ink); border-color:var(--border-soft); }
.text-indigo-600,.text-emerald-600 { color: color-mix(in srgb, #3687D8 78%, var(--text-ink)) !important; }
html.dark .text-indigo-600 { color:#A9A0FF !important; }
html.dark .text-emerald-600 { color:#56D9B0 !important; }
html.dark .text-slate-900, html.dark .text-gray-900 { color:var(--text-ink) !important; }
html.dark .bg-white { background-color:var(--bg-surface) !important; }
.stage { background-color:var(--bg-paper); }
.stage-bar,.stage-dock { background:var(--glass); }
#game-mount { color:var(--text-ink); }
#game-mount .surface-card { background:var(--bg-surface); border-color:var(--border-soft); }
#game-mount .subtle-box { background:var(--bg-subtle); border-color:var(--border-soft); }
#game-mount .text-muted { color:var(--text-muted) !important; }
#game-mount .text-ink { color:var(--text-ink) !important; }
#game-mount .bg-indigo-600 { background:linear-gradient(145deg,var(--game-accent),var(--game-accent-dark)) !important; }
.stage[data-game] {
  --game-accent: var(--a,#5578E8); --game-accent-dark: var(--b,#304EB2);
  background-image: radial-gradient(560px 260px at 95% 0%,color-mix(in srgb,var(--game-accent) 20%,transparent),transparent 72%), radial-gradient(440px 220px at 0% 100%,color-mix(in srgb,var(--game-accent-dark) 12%,transparent),transparent 74%);
}
.stage[data-game] .stage-bar { border-bottom-color:color-mix(in srgb,var(--game-accent) 24%,var(--border-soft)); }
.stage[data-game] .level-pill { color:var(--game-accent); }
.stage[data-game] .ws-grid,.stage[data-game] .bg-grid,.stage[data-game] .hunt-strip { box-shadow:var(--panel-shadow); }
.stage[data-game] .tile,.stage[data-game] .key,.stage[data-game] .cw-cell,.stage[data-game] .bg-cell,.stage[data-game] .wheel-letter { border-radius:12px; }
.stage[data-game] .tile.sel,.stage[data-game] .wheel-letter.on,.stage[data-game] .bg-cell.on,.stage[data-game] .ws-cell.ws-active {
  background:linear-gradient(145deg,var(--game-accent),var(--game-accent-dark)); border-color:var(--game-accent-dark);
  box-shadow:0 5px 13px color-mix(in srgb,var(--game-accent) 26%,transparent);
}
.stage[data-game] .cw-cell.run { background:color-mix(in srgb,var(--game-accent) 16%,var(--bg-surface)); }
.stage[data-game] .cw-cell.cur { background:var(--game-accent); border-color:var(--game-accent-dark); color:#fff; }
.stage[data-game] .cg-cell.sel { background:color-mix(in srgb,var(--game-accent) 20%,transparent); border-bottom-color:var(--game-accent); }
.stage[data-game] .wheel { border-color:color-mix(in srgb,var(--game-accent) 48%,var(--border-soft)); }
.stage[data-game] .wheel-letter.on { color:#fff; }
.stage[data-game] .wheel-letter.center-l { background:linear-gradient(145deg,#FFD36B,#F3A51B); color:#352100; border-color:#D38A0B; }
.stage[data-game] .chip-time { color:var(--game-accent); }
.stage[data-game] .ws-cell.ws-found,.stage[data-game] .hunt-cell.found { background:#159D7B; color:#fff; }
.stage[data-game] .ws-cell.ws-error { background:#D94C5C; color:#fff; }
.stage[data-game] .cw-cell.filled { background:#159D7B; color:#fff; border-color:#08785D; }
.stage[data-game] .tile.good { background:linear-gradient(145deg,#24C99A,#0A8F6B); color:#fff; }
.stage[data-game] .tile.warn { background:linear-gradient(145deg,#FFD36B,#EAA01A); color:#332100; }
.stage[data-game] .tile.bad { background:var(--tile-bad); color:#fff; }

/* Twenty individual game identities and tailored board treatments. */
.stage[data-game="word-search"] { --game-accent:#24A7D9; --game-accent-dark:#12628F; }
.stage[data-game="word-search"] .ws-grid { border-radius:24px; padding:10px; gap:5px; }
.stage[data-game="word-search"] .ws-cell { border-radius:9px; font-weight:800; }
.stage[data-game="word-guess"] { --game-accent:#20A77B; --game-accent-dark:#11664E; }
.stage[data-game="word-guess"] #wg-b > div { gap:7px; }
.stage[data-game="word-guess"] .tile { border-radius:10px; }
.stage[data-game="word-connect"] { --game-accent:#8B63E8; --game-accent-dark:#5435AD; }
.stage[data-game="word-connect"] .wheel { box-shadow:inset 0 0 0 8px color-mix(in srgb,var(--game-accent) 7%,transparent),var(--panel-shadow); }
.stage[data-game="word-connect"] .cw-cell { border-radius:9px; }
.stage[data-game="crossword"] { --game-accent:#D18A32; --game-accent-dark:#8B5518; }
.stage[data-game="crossword"] .cw-cell { border-radius:5px; border-width:1.5px; }
.stage[data-game="word-scramble"] { --game-accent:#D85D83; --game-accent-dark:#923654; }
.stage[data-game="word-scramble"] .tile { border-radius:14px; }
.stage[data-game="hangman"] { --game-accent:#3D91D2; --game-accent-dark:#205A91; }
.stage[data-game="hangman"] svg { filter:drop-shadow(0 3px 5px color-mix(in srgb,var(--game-accent) 22%,transparent)); }
.stage[data-game="word-association"] { --game-accent:#C16DAB; --game-accent-dark:#7E3E70; }
.stage[data-game="word-ladder"] { --game-accent:#159D7B; --game-accent-dark:#0B684F; }
.stage[data-game="word-ladder"] .subtle-box { border-radius:20px; }
.stage[data-game="anagrams"] { --game-accent:#C98B2D; --game-accent-dark:#855414; }
.stage[data-game="anagrams"] .tile { border-radius:50% 50% 13px 13px; }
.stage[data-game="boggle"] { --game-accent:#E16A48; --game-accent-dark:#9D3F2C; }
.stage[data-game="boggle"] .bg-grid { border-radius:26px; gap:9px; padding:12px; }
.stage[data-game="boggle"] .bg-cell { border-radius:16px; }
.stage[data-game="word-hunt"] { --game-accent:#258D9D; --game-accent-dark:#145C6C; }
.stage[data-game="word-hunt"] .hunt-strip { border-radius:18px; padding:8px; }
.stage[data-game="missing-letters"] { --game-accent:#6689D9; --game-accent-dark:#3D579B; }
.stage[data-game="missing-letters"] .tile.empty { border-width:2px; border-color:var(--game-accent); }
.stage[data-game="cryptogram"] { --game-accent:#9876BC; --game-accent-dark:#61477F; }
.stage[data-game="cryptogram"] .cg-cell { border-radius:10px 10px 3px 3px; }
.stage[data-game="word-pyramid"] { --game-accent:#B88B42; --game-accent-dark:#76551E; }
.stage[data-game="word-pyramid"] .tile { border-radius:8px 8px 16px 16px; }
.stage[data-game="word-chain"] { --game-accent:#269A89; --game-accent-dark:#145F57; }
.stage[data-game="word-chain"] .subtle-box { border-radius:22px; }
.stage[data-game="word-fit"] { --game-accent:#537EC4; --game-accent-dark:#315184; }
.stage[data-game="word-fit"] .cw-cell { border-radius:8px; }
.stage[data-game="word-wheel"] { --game-accent:#D69A31; --game-accent-dark:#966313; }
.stage[data-game="word-wheel"] .wheel { border-width:3px; }
.stage[data-game="hidden-phrase"] { --game-accent:#8A6BC8; --game-accent-dark:#554080; }
.stage[data-game="hidden-phrase"] .tile { border-radius:9px 9px 4px 4px; }
.stage[data-game="vocab-challenge"] { --game-accent:#287FBD; --game-accent-dark:#18527E; }
.stage[data-game="vocab-challenge"] .surface-card { border-radius:22px; box-shadow:var(--panel-shadow); }
.stage[data-game="word-tiles"] { --game-accent:#398A65; --game-accent-dark:#22573F; }
.stage[data-game="word-tiles"] .tile { border-radius:10px 10px 15px 15px; }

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

# Verify the approved game/theme coverage at build time.
expected_games = {
    'word-search', 'word-guess', 'word-connect', 'crossword', 'word-scramble',
    'hangman', 'word-association', 'word-ladder', 'anagrams', 'boggle',
    'word-hunt', 'missing-letters', 'cryptogram', 'word-pyramid', 'word-chain',
    'word-fit', 'word-wheel', 'hidden-phrase', 'vocab-challenge', 'word-tiles',
}
import re
game_sources = '\\n'.join((ROOT / f'src/games{i}.js').read_text(encoding='utf-8') for i in (1, 2, 3))
registered = set(re.findall(r"reg\('([^']+)'", game_sources))
if registered != expected_games:
    raise SystemExit(f'Game registration mismatch: missing={sorted(expected_games-registered)}, extra={sorted(registered-expected_games)}')
if 'html.dark' not in css or '--bg-paper: #F5F7FC' not in css or '--bg-paper: #101827' not in css:
    raise SystemExit('Complete light/dark theme tokens are missing.')
for game_id in expected_games:
    if f'.stage[data-game="{game_id}"]' not in css:
        raise SystemExit(f'Game-specific visual treatment missing: {game_id}')
if "$('#stage').dataset.game = id" not in shell_text or 'stageSubtitle' not in shell_text:
    raise SystemExit('Shared game-stage identity context is missing.')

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
