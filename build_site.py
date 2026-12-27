import json
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MD_PATH = ROOT / "latest.md"
HTML_PATH = ROOT / "index.html"
JSON_PATH = ROOT / "script.json"

raw = MD_PATH.read_text(encoding="utf-8")
for ch in ["-", "+", ")", "(", "[", "]", "~", ".", "*"]:
    raw = raw.replace("\\" + ch, ch)
raw = raw.replace("\\", "")

SPEAKER_COLORS = {
    "Dr": "#4da3ff",
    "Real Dr": "#34a853",
    "Nurse 1": "#b366ff",
    "Sexy Nurse 2": "#ff9e2c",
    "Nurse 2": "#ff9e2c",
    "Nurse 1+ Sexy Nurse 2": "#b366ff",
    "Nurse 1+ Nurse 2": "#b366ff",
    "Dr + Nurse 1 + Sexy Nurse 2": "#4da3ff",
    "မယရ": "#26a69a",
    "Rapper": "#ef5350",
    "Gay": "#ec407a",
    "လင်": "#5c6bc0",
    "မယား ၁": "#ec407a",
    "မယား ၂": "#ab47bc",
    "Boss": "#ab47bc",
    "မယား ၁ + ၂": "#ec407a",
    "Patient": "#5c6bc0",
    "Human AI": "#ec407a",
    "Girl 1": "#5c6bc0",
    "Girl 2": "#ec407a",
    "Bestie": "#ec407a",
    "TT": "#26c6da",
    "အမေ": "#a1887f",
    "Miss": "#ffb300",
    "ဘိုးတော်": "#7e57c2",
    "ဘိုးတော်မယား": "#e53935",
    "SRK": "#29b6f6",
    "ဇမသ": "#66bb6a",
    "လူနာများ": "#78909c",
    "Real Dr + လူနာများ": "#34a853",
}

scenes = []
current_scene = None
all_speakers = []

for line in raw.splitlines():
    s = line.strip()
    if not s or s.startswith("|") or s == "---" or s.startswith("# ") or s == "##":
        continue
    if s.startswith("## "):
        title = s[3:].replace("*", "").strip()
        if not title or "ဇာတ်ကောင်" in title:
            continue
        current_scene = {"id": f"scene-{len(scenes)}", "title": title, "items": []}
        scenes.append(current_scene)
        continue
    if current_scene is None:
        continue

    if s.startswith("Pacing Key:") or s.startswith("ပြီးပါပြီ"):
        current_scene["items"].append({"type": "note", "text": s.replace("*", "")})
        continue

    s_nostar = s.strip("*").strip()
    if (s_nostar.startswith("[") and s_nostar.endswith("]")) or (s_nostar.startswith("(") and s_nostar.endswith(")")):
        current_scene["items"].append({"type": "cue", "text": s_nostar})
        continue

    m = re.match(r"^(?:\*\*)?([^*\n:]+?):(?:\*\*)?\s*(.*)$", s)
    if m:
        speaker = m.group(1).strip()
        body = m.group(2).strip().replace("**", "")
        if speaker not in all_speakers and speaker not in ("Pacing Key", "လူနာများ") and "+" not in speaker and not current_scene["title"].startswith("Draft"):
            all_speakers.append(speaker)
        current_scene["items"].append({
            "type": "line",
            "speaker": speaker,
            "color": SPEAKER_COLORS.get(speaker, "#90caf9"),
            "text": body,
        })
    else:
        prev_line = next((it for it in reversed(current_scene["items"]) if it["type"] == "line"), None)
        if prev_line:
            current_scene["items"].append({
                "type": "line",
                "speaker": prev_line["speaker"],
                "color": prev_line["color"],
                "text": s.replace("*", ""),
            })
        else:
            current_scene["items"].append({"type": "cue", "text": s.replace("*", "")})

build_id = str(int(time.time()))
mmt = timezone(timedelta(hours=6, minutes=30))
updated_at = datetime.now(mmt).strftime("%d %b · %I:%M %p")

script_payload = {
    "buildId": build_id,
    "updatedAt": updated_at,
    "scenes": scenes,
    "speakers": all_speakers,
    "speakerColors": SPEAKER_COLORS,
}
JSON_PATH.write_text(json.dumps(script_payload, ensure_ascii=False), encoding="utf-8")
data_json = json.dumps(script_payload, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="my">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#000000" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
  <meta name="apple-mobile-web-app-status-bar-style" content="black" />
  <link rel="manifest" href="./manifest.json" />
  <link rel="apple-touch-icon" href="./icon-192.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Myanmar:wght@400;600;700&display=swap" rel="stylesheet" />
  <title>ဒေါက်တာရမ်းကုနဲ့ သူ၏တနေ့တာ — Rehearsal Reader</title>
  <style>
    :root {{
      --bg: #000000;
      --surface: #0f0f11;
      --surface-2: #18181b;
      --border: #232327;
      --text: #e8eaed;
      --muted: #9aa0a6;
      --dim: 0.28;
      --font-size: 17px;
      --accent: #4da3ff;
      --hl-color: #4da3ff;
    }}
    body.light {{
      --bg: #f8f9fa;
      --surface: #ffffff;
      --surface-2: #eef0f3;
      --border: #dadce0;
      --text: #202124;
      --muted: #5f6368;
      --dim: 0.32;
      --accent: #1a73e8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Noto Sans Myanmar", "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.65;
      padding-top: var(--header-h, 54px);
    }}
    header {{
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      z-index: 100;
      background: var(--bg);
      border-bottom: 1px solid var(--border);
      padding: 6px 12px;
    }}
    .top-row {{
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      align-items: center;
      justify-content: center;
      max-width: 720px;
      margin: 0 auto;
    }}
    .controls {{
      display: flex;
      flex-wrap: nowrap;
      gap: 6px;
      align-items: center;
      width: 100%;
    }}
    .picker-btn {{
      flex: 1 1 0;
      min-width: 0;
      display: inline-flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      overflow: hidden;
      white-space: nowrap;
      text-overflow: ellipsis;
      font-size: 14px;
      font-weight: 600;
      padding: 8px 10px;
    }}
    .picker-label {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .dot {{
      width: 9px;
      height: 9px;
      border-radius: 999px;
      flex-shrink: 0;
      background: var(--muted);
    }}
    .extra-controls {{
      display: none;
      flex-wrap: wrap;
      gap: 6px;
      align-items: center;
      justify-content: center;
      width: 100%;
      padding-top: 6px;
    }}
    .extra-controls.open {{
      display: flex;
    }}
    button {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-size: 14px;
      min-height: 40px;
      cursor: pointer;
    }}
    button.active {{
      background: #1a73e8;
      border-color: #1a73e8;
      color: #fff;
    }}
    .page-title {{
      max-width: 720px;
      margin: 14px auto 2px;
      padding: 0 14px;
      font-size: 1.25em;
      font-weight: 700;
    }}
    .page-sub {{
      max-width: 720px;
      margin: 0 auto 10px;
      padding: 0 14px;
      font-size: 12px;
      color: var(--muted);
    }}
    .update-banner {{
      display: none;
      position: fixed;
      left: 50%;
      transform: translateX(-50%);
      bottom: 82px;
      z-index: 98;
      padding: 6px 8px 6px 14px;
      border-radius: 999px;
      background: #1a73e8;
      color: #fff;
      font-size: 13px;
      font-weight: 600;
      align-items: center;
      gap: 6px;
      white-space: nowrap;
      box-shadow: 0 4px 18px rgba(0, 0, 0, 0.55);
    }}
    .update-banner.show {{
      display: flex;
    }}
    .update-banner button {{
      min-height: 30px;
      padding: 4px 10px;
      font-size: 12px;
      font-weight: 700;
      border-radius: 999px;
      border: none;
      background: #fff;
      color: #1a73e8;
    }}
    .update-banner .dismiss {{
      background: transparent;
      color: #fff;
      padding: 4px 6px;
    }}
    main {{
      max-width: 720px;
      margin: 0 auto;
      padding: 8px 14px 90px;
      font-size: var(--font-size);
    }}
    .scene {{
      margin-bottom: 30px;
      padding-top: 10px;
      border-top: 1px solid var(--border);
    }}
    .scene:first-child {{ border-top: none; }}
    .scene h2 {{
      color: var(--accent);
      font-size: 1.15em;
      margin: 0 0 12px;
    }}
    .line {{
      position: relative;
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 10px 14px;
      margin: 8px 0;
      border-radius: 14px;
      border: 1px solid transparent;
      transition: opacity 0.15s ease, background 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
    }}
    .line-num {{
      display: none;
      font-size: 12px;
      font-weight: 600;
      color: var(--muted);
      opacity: 0.65;
      font-variant-numeric: tabular-nums;
      min-width: 20px;
      flex-shrink: 0;
    }}
    .line-content {{
      flex: 1 1 auto;
      min-width: 0;
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 6px;
    }}
    .speaker-pill {{
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-weight: 700;
      flex-shrink: 0;
    }}
    .speaker-dot {{
      display: none;
      width: 7px;
      height: 7px;
      border-radius: 999px;
      background: currentColor;
      box-shadow: 0 0 8px currentColor;
      flex-shrink: 0;
    }}
    .speaker-colon {{
      color: var(--muted);
      margin-right: 2px;
      font-weight: 600;
    }}
    .line-body {{
      display: inline;
      line-height: 1.7;
    }}
    .line-meta {{
      display: none;
      align-items: center;
      gap: 10px;
      margin-left: auto;
      flex-shrink: 0;
    }}
    .my-line-badge {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.06em;
      text-transform: uppercase;
      color: color-mix(in srgb, var(--hl-color) 85%, #ffffff);
      background: color-mix(in srgb, var(--hl-color) 15%, rgba(255, 255, 255, 0.03));
      border: 1px solid color-mix(in srgb, var(--hl-color) 38%, transparent);
      box-shadow: 0 0 14px color-mix(in srgb, var(--hl-color) 22%, transparent);
      white-space: nowrap;
    }}
    .wave-icon {{
      width: 18px;
      height: 18px;
      color: var(--muted);
      opacity: 0.6;
      flex-shrink: 0;
    }}
    .line.highlighted {{
      padding: 13px 16px;
      margin: 12px 0;
      background: linear-gradient(
        135deg,
        color-mix(in srgb, var(--hl-color) 11%, #131318) 0%,
        color-mix(in srgb, var(--hl-color) 4%, #0b0b0f) 100%
      );
      border: 1px solid color-mix(in srgb, var(--hl-color) 28%, rgba(255, 255, 255, 0.08));
      box-shadow:
        0 6px 24px rgba(0, 0, 0, 0.45),
        0 0 24px color-mix(in srgb, var(--hl-color) 8%, transparent),
        inset 0 1px 0 rgba(255, 255, 255, 0.07);
    }}
    .line.highlighted .line-num {{
      display: inline-block;
    }}
    .line.highlighted .speaker-pill {{
      padding: 3px 11px 3px 9px;
      border-radius: 999px;
      background: color-mix(in srgb, var(--hl-color) 16%, rgba(255, 255, 255, 0.02));
      border: 1px solid color-mix(in srgb, var(--hl-color) 36%, transparent);
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.06);
      font-size: 0.92em;
    }}
    .line.highlighted .speaker-dot {{
      display: inline-block;
    }}
    .line.highlighted .line-body {{
      color: #ffffff;
    }}
    .line.highlighted .line-meta {{
      display: inline-flex;
    }}
    .cue.highlighted {{
      background: color-mix(in srgb, var(--hl-color) 14%, var(--surface));
      border-color: color-mix(in srgb, var(--hl-color) 42%, transparent);
      color: var(--text);
    }}
    body.light .line.highlighted {{
      background: linear-gradient(
        135deg,
        color-mix(in srgb, var(--hl-color) 9%, #ffffff) 0%,
        color-mix(in srgb, var(--hl-color) 3%, #f8f9fb) 100%
      );
      border-color: color-mix(in srgb, var(--hl-color) 32%, #dadce0);
      box-shadow:
        0 4px 14px rgba(0, 0, 0, 0.06),
        inset 0 1px 0 rgba(255, 255, 255, 0.9);
    }}
    body.light .line.highlighted .line-body {{
      color: #111318;
    }}
    body.light .my-line-badge {{
      color: color-mix(in srgb, var(--hl-color) 80%, #000000);
      background: color-mix(in srgb, var(--hl-color) 12%, #ffffff);
      box-shadow: none;
    }}
    @media (max-width: 560px) {{
      .line.highlighted {{
        flex-wrap: wrap;
        align-items: flex-start;
        row-gap: 8px;
        padding: 12px 13px;
      }}
      .line.highlighted .line-content {{
        order: 2;
        flex-basis: 100%;
      }}
      .line.highlighted .line-num {{
        order: 1;
        align-self: center;
      }}
      .line.highlighted .line-meta {{
        order: 1;
        margin-left: auto;
      }}
    }}
    .line.dimmed, .cue.dimmed {{
      opacity: var(--dim);
    }}
    body.my-lines-only .line.dimmed, body.my-lines-only .cue.dimmed {{
      display: none;
    }}
    body.my-lines-only .line.cue-before {{
      display: flex;
      opacity: 0.62;
    }}
    body.practice-mode .line.highlighted:not(.revealed) .line-body {{
      filter: blur(8px);
      user-select: none;
      opacity: 0.7;
    }}
    body.practice-mode .line.dimmed,
    body.practice-mode .cue.dimmed {{
      opacity: 0.92;
    }}
    body.practice-mode .line.highlighted {{
      cursor: pointer;
    }}
    .cue {{
      display: inline-block;
      color: var(--muted);
      font-size: 0.86em;
      margin: 6px 0;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--surface);
    }}
    .inline-cue {{
      display: inline-block;
      color: var(--muted);
      font-size: 0.86em;
      padding: 1px 6px;
      margin: 0 2px;
      border-radius: 6px;
      background: var(--surface-2);
    }}
    body.hide-cues .cue, body.hide-cues .inline-cue {{
      display: none;
    }}
    .note {{
      color: var(--muted);
      font-size: 0.85em;
      margin: 8px 0 12px;
    }}
    .float-nav {{
      position: fixed;
      left: 50%;
      transform: translateX(-50%);
      bottom: 30px;
      z-index: 95;
      display: none;
      align-items: center;
      gap: 4px;
      padding: 4px 6px;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 999px;
      box-shadow: 0 4px 18px rgba(0, 0, 0, 0.55);
      white-space: nowrap;
      max-width: calc(100vw - 16px);
    }}
    .float-nav.visible {{
      display: flex;
    }}
    .float-nav button {{
      min-width: 38px;
      min-height: 38px;
      border-radius: 999px;
      padding: 6px 10px;
      font-size: 13px;
      font-weight: 600;
    }}
    .match-count {{
      font-size: 12px;
      font-weight: 700;
      color: var(--text);
      padding: 0 4px;
      min-width: 44px;
      text-align: center;
      font-variant-numeric: tabular-nums;
    }}
    /* Bottom-sheet Drawers */
    .backdrop {{
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.65);
      z-index: 200;
      display: none;
    }}
    .backdrop.open {{ display: block; }}
    .sheet {{
      position: fixed;
      left: 0;
      right: 0;
      bottom: 0;
      z-index: 210;
      background: var(--surface);
      border-top: 1px solid var(--border);
      border-radius: 16px 16px 0 0;
      max-height: 75vh;
      display: none;
      flex-direction: column;
      max-width: 720px;
      margin: 0 auto;
    }}
    .sheet.open {{ display: flex; }}
    .sheet-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 16px;
      border-bottom: 1px solid var(--border);
      font-weight: 700;
      font-size: 15px;
    }}
    .sheet-body {{
      padding: 12px;
      overflow-y: auto;
      -webkit-overflow-scrolling: touch;
    }}
    .scene-item {{
      width: 100%;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      text-align: left;
      padding: 11px 12px;
      margin-bottom: 6px;
      border-radius: 10px;
      background: var(--surface-2);
      border: 1px solid transparent;
    }}
    .scene-item.active {{
      border-color: var(--accent);
    }}
    .scene-item.empty-role {{
      opacity: 0.45;
    }}
    .badge {{
      font-size: 12px;
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
      background: var(--bg);
      color: var(--muted);
      flex-shrink: 0;
    }}
    .badge.has-lines {{
      background: var(--accent);
      color: #fff;
    }}
    .role-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(135px, 1fr));
      gap: 8px;
    }}
    .role-chip {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      padding: 10px 12px;
      border-radius: 10px;
      background: var(--surface-2);
      border: 1px solid transparent;
      font-weight: 600;
      text-align: left;
    }}
    .role-chip.active {{
      border-color: var(--accent);
      background: rgba(77, 163, 255, 0.14);
    }}
    .role-chip-left {{
      display: inline-flex;
      align-items: center;
      gap: 7px;
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    #revealAllBtn {{
      display: none;
    }}
    body.practice-mode #revealAllBtn {{
      display: inline-block;
    }}
    @media print {{
      header, footer, .float-nav, .update-banner, .backdrop, .sheet, #syncStatus {{
        display: none !important;
      }}
      body {{
        padding-top: 0 !important;
        background: #fff !important;
        color: #000 !important;
      }}
      main {{
        max-width: 100% !important;
        padding: 0 !important;
      }}
      .line.dimmed, .cue.dimmed {{
        opacity: 0.45 !important;
      }}
    }}
    @media (orientation: landscape) and (min-width: 700px) {{
      .top-row, .page-title, .page-sub, main {{
        max-width: 1040px;
      }}
      main {{
        padding: 10px 28px 80px;
      }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="top-row">
      <div class="controls">
        <button id="sceneBtn" class="picker-btn" type="button" aria-haspopup="dialog" aria-expanded="false">
          <span id="sceneBtnLabel" class="picker-label">Scenes</span><span>▾</span>
        </button>
        <button id="roleBtn" class="picker-btn" type="button" aria-haspopup="dialog" aria-expanded="false">
          <span class="picker-label"><span id="roleDot" class="dot"></span><span id="roleBtnLabel">All Roles</span></span><span>▾</span>
        </button>
        <button id="toggleMore" type="button" aria-label="More options" aria-pressed="false">⚙️</button>
      </div>
      <div id="extraControls" class="extra-controls">
        <button id="syncNow" type="button" aria-label="Sync script now">↻ Sync</button>
        <button id="toggleWake" type="button" aria-pressed="false">Awake: Off</button>
        <button id="toggleCues" type="button" aria-pressed="false">Hide Cues</button>
        <button id="toggleLock" type="button" aria-pressed="false">Lock Copy: Off</button>
        <button id="fontMinus" type="button" aria-label="Decrease font size">A-</button>
        <button id="fontPlus" type="button" aria-label="Increase font size">A+</button>
        <button id="toggleTheme" type="button" aria-label="Toggle theme" aria-pressed="false">☀️</button>
      </div>
    </div>
  </header>

  <div class="page-title">🎭 ဒေါက်တာရမ်းကုနဲ့ သူ၏တနေ့တာ</div>
  <div class="page-sub" id="syncStatus"></div>
  <div id="updateBanner" class="update-banner" role="status" aria-live="polite">
    <span>✨ Script updated</span>
    <span style="display:inline-flex;gap:2px;align-items:center;">
      <button id="applyUpdateBtn" type="button">Update</button>
      <button id="dismissUpdateBtn" class="dismiss" type="button" aria-label="Dismiss">✕</button>
    </span>
  </div>
  <main id="scriptRoot"></main>

  <div id="floatNav" class="float-nav" role="navigation" aria-label="My line navigation">
    <button id="toggleMyLines" type="button" aria-pressed="false">My Lines</button>
    <button id="togglePractice" type="button" aria-pressed="false">Practice</button>
    <button id="revealAllBtn" type="button">Reveal All</button>
    <button id="prevMatch" type="button" aria-label="Previous line">↑</button>
    <span id="matchCount" class="match-count"></span>
    <button id="nextMatch" type="button" aria-label="Next line">↓</button>
  </div>

  <div id="backdrop" class="backdrop"></div>

  <div id="sceneSheet" class="sheet" role="dialog" aria-modal="true" aria-label="Jump to scene">
    <div class="sheet-head"><span>Scenes</span><button type="button" data-close="1" aria-label="Close">✕</button></div>
    <div id="sceneSheetBody" class="sheet-body"></div>
  </div>

  <div id="roleSheet" class="sheet" role="dialog" aria-modal="true" aria-label="Choose your role">
    <div class="sheet-head"><span>Choose Your Role</span><button type="button" data-close="1" aria-label="Close">✕</button></div>
    <div id="roleSheetBody" class="sheet-body"></div>
  </div>

  <footer style="position:fixed;bottom:0;left:0;right:0;text-align:center;color:var(--muted);font-size:11px;padding:4px 10px;background:var(--bg);border-top:1px solid var(--border);z-index:90;">Made By Shin Myat Tun with Love</footer>

  <script>
    const DOC_HTML_URL = "https://docs.google.com/document/d/1DV61tLT2i-loFbooJxna9g7FcB9g991cFarrGblD16Q/export?format=html";
    const SCRIPT_JSON_URL = "./script.json";
    // __FALLBACK_DATA_START__
    const FALLBACK_DATA = {data_json};
    // __FALLBACK_DATA_END__
    const PATIENTS = ["မယရ", "Rapper", "Gay", "Girl 1", "Girl 2", "TT", "အမေ", "Miss", "ဘိုးတော်", "ဘိုးတော်မယား", "SRK", "ဇမသ"];

    const root = document.getElementById("scriptRoot");
    const sceneBtn = document.getElementById("sceneBtn");
    const sceneBtnLabel = document.getElementById("sceneBtnLabel");
    const roleBtn = document.getElementById("roleBtn");
    const roleBtnLabel = document.getElementById("roleBtnLabel");
    const roleDot = document.getElementById("roleDot");
    const syncStatus = document.getElementById("syncStatus");
    const floatNav = document.getElementById("floatNav");
    const matchCountEl = document.getElementById("matchCount");
    const backdrop = document.getElementById("backdrop");
    const sceneSheet = document.getElementById("sceneSheet");
    const roleSheet = document.getElementById("roleSheet");
    const sceneSheetBody = document.getElementById("sceneSheetBody");
    const roleSheetBody = document.getElementById("roleSheetBody");
    const themeMeta = document.querySelector('meta[name="theme-color"]');

    let currentData = FALLBACK_DATA;
    let currentSceneId = "";
    let currentSpeaker = "";
    let matchList = [];
    let sceneObserver = null;
    let ignoreObserverUntil = 0;
    let renderedBuildId = "";

    const headerEl = document.querySelector("header");
    function syncHeaderH() {{
      document.documentElement.style.setProperty("--header-h", headerEl.offsetHeight + "px");
    }}
    syncHeaderH();
    if ("ResizeObserver" in window) new ResizeObserver(syncHeaderH).observe(headerEl);
    window.addEventListener("resize", syncHeaderH);

    function escapeHtml(s) {{
      return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }}
    function formatInlineCues(text) {{
      return escapeHtml(text)
        .replace(/\\*?(\\[[^\\]]+\\]|\\([^)]+\\))\\*?/g, '<span class="inline-cue">$1</span>')
        .replace(/\\*+/g, "");
    }}
    function shortSceneLabel(title) {{
      const m = title.match(/တုံကင်နံပါတ်\\s*\\(([^)]+)\\)\\s*[—-]\\s*(.+)/);
      if (m) return m[1] + " · " + m[2].trim();
      if (title.startsWith("Surprise:")) return "★ Boss";
      if (title.startsWith("ဇာတ်သိမ်းခန်း")) return "ဇာတ်သိမ်း";
      return title;
    }}
    function lineMatchesSpeaker(speakerStr, chosen) {{
      if (!chosen) return false;
      const parts = speakerStr.split("+").map(s => s.trim());
      return parts.includes(chosen) ||
        ((chosen === "မယား ၁" || chosen === "မယား ၂") && speakerStr === "မယား ၁ + ၂") ||
        (PATIENTS.includes(chosen) && parts.includes("လူနာများ"));
    }}
    function getAbsTop(el) {{
      return el.getBoundingClientRect().top + window.scrollY;
    }}
    function scrollToEl(el, instant) {{
      if (!el) return;
      const headerH = headerEl.offsetHeight;
      window.scrollTo({{ top: Math.max(0, getAbsTop(el) - headerH - 12), behavior: instant ? "auto" : "smooth" }});
    }}

    let lastTrigger = null;
    function openSheet(which) {{
      closeSheets();
      lastTrigger = which === "scene" ? sceneBtn : roleBtn;
      document.body.style.overflow = "hidden";
      backdrop.classList.add("open");
      if (which === "scene") {{
        buildSceneSheet();
        sceneSheet.classList.add("open");
        sceneBtn.setAttribute("aria-expanded", "true");
        const c = sceneSheet.querySelector("[data-close]"); if (c) c.focus();
      }} else {{
        buildRoleSheet();
        roleSheet.classList.add("open");
        roleBtn.setAttribute("aria-expanded", "true");
        const c = roleSheet.querySelector("[data-close]"); if (c) c.focus();
      }}
    }}
    function closeSheets() {{
      document.body.style.overflow = "";
      backdrop.classList.remove("open");
      sceneSheet.classList.remove("open");
      roleSheet.classList.remove("open");
      sceneBtn.setAttribute("aria-expanded", "false");
      roleBtn.setAttribute("aria-expanded", "false");
      if (lastTrigger) {{ lastTrigger.focus(); lastTrigger = null; }}
    }}
    sceneBtn.addEventListener("click", () => openSheet("scene"));
    roleBtn.addEventListener("click", () => openSheet("role"));
    backdrop.addEventListener("click", closeSheets);
    document.querySelectorAll("[data-close]").forEach(b => b.addEventListener("click", closeSheets));
    document.addEventListener("keydown", (e) => {{ if (e.key === "Escape") closeSheets(); }});

    function buildSceneSheet() {{
      const frag = document.createDocumentFragment();
      currentData.scenes.forEach(scene => {{
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "scene-item" + (scene.id === currentSceneId ? " active" : "");
        let count = 0;
        if (currentSpeaker) {{
          count = scene.items.filter(it => it.type === "line" && lineMatchesSpeaker(it.speaker, currentSpeaker)).length;
          if (count === 0) btn.classList.add("empty-role");
        }}
        const titleSpan = document.createElement("span");
        titleSpan.textContent = scene.title;
        btn.appendChild(titleSpan);
        if (currentSpeaker) {{
          const badge = document.createElement("span");
          badge.className = "badge" + (count > 0 ? " has-lines" : "");
          badge.textContent = String(count);
          btn.appendChild(badge);
        }}
        btn.addEventListener("click", () => {{
          closeSheets();
          currentSceneId = scene.id;
          sceneBtnLabel.textContent = shortSceneLabel(scene.title);
          ignoreObserverUntil = Date.now() + 700;
          scrollToEl(document.getElementById(scene.id), true);
        }});
        frag.appendChild(btn);
      }});
      sceneSheetBody.replaceChildren(frag);
    }}

    function buildRoleSheet() {{
      const frag = document.createDocumentFragment();
      const allBtn = document.createElement("button");
      allBtn.type = "button";
      allBtn.className = "scene-item" + (!currentSpeaker ? " active" : "");
      allBtn.textContent = "All Roles (Full Script)";
      allBtn.addEventListener("click", () => {{
        closeSheets();
        applyHighlight("", false);
      }});
      frag.appendChild(allBtn);

      const grid = document.createElement("div");
      grid.className = "role-grid";
      const colors = currentData.speakerColors || {{}};
      currentData.speakers.forEach(sp => {{
        let total = 0;
        currentData.scenes.forEach(sc => {{
          total += sc.items.filter(it => it.type === "line" && lineMatchesSpeaker(it.speaker, sp)).length;
        }});
        const chip = document.createElement("button");
        chip.type = "button";
        chip.className = "role-chip" + (sp === currentSpeaker ? " active" : "");
        const left = document.createElement("span");
        left.className = "role-chip-left";
        const dot = document.createElement("span");
        dot.className = "dot";
        dot.style.background = colors[sp] || "#90caf9";
        const name = document.createElement("span");
        name.textContent = sp;
        left.append(dot, name);
        const badge = document.createElement("span");
        badge.className = "badge";
        badge.textContent = String(total);
        chip.append(left, badge);
        chip.addEventListener("click", () => {{
          closeSheets();
          applyHighlight(sp, true);
        }});
        grid.appendChild(chip);
      }});
      frag.appendChild(grid);
      roleSheetBody.replaceChildren(frag);
    }}

    function observeScenes() {{
      if (!("IntersectionObserver" in window)) return;
      if (sceneObserver) sceneObserver.disconnect();
      sceneObserver = new IntersectionObserver((entries) => {{
        if (Date.now() < ignoreObserverUntil) return;
        for (const entry of entries) {{
          if (entry.isIntersecting) {{
            currentSceneId = entry.target.id;
            const sc = currentData.scenes.find(x => x.id === currentSceneId);
            if (sc) sceneBtnLabel.textContent = shortSceneLabel(sc.title);
            break;
          }}
        }}
      }}, {{ rootMargin: "-15% 0px -75% 0px" }});
      document.querySelectorAll(".scene").forEach(sec => sceneObserver.observe(sec));
    }}

    function renderScript(DATA) {{
      currentData = DATA;
      renderedBuildId = DATA.buildId || "";
      const frag = document.createDocumentFragment();
      DATA.scenes.forEach(scene => {{
        const sec = document.createElement("section");
        sec.className = "scene";
        sec.id = scene.id;
        const h2 = document.createElement("h2");
        h2.textContent = scene.title;
        sec.appendChild(h2);
        scene.items.forEach((item, idx) => {{
          const div = document.createElement("div");
          div.dataset.scene = scene.id;
          div.dataset.idx = String(idx);
          if (item.type === "note") {{
            div.className = "note";
            div.textContent = item.text;
          }} else if (item.type === "cue") {{
            div.className = "cue";
            div.textContent = item.text;
          }} else {{
            const lineNumber = String(idx + 1).padStart(2, "0");
            div.className = "line";
            div.dataset.speaker = item.speaker;
            div.innerHTML = `<span class="line-num" aria-hidden="true">${{lineNumber}}</span><div class="line-content"><span class="speaker-pill" style="color:${{item.color}}"><span class="speaker-dot" aria-hidden="true"></span><span>${{escapeHtml(item.speaker)}}</span></span><span class="speaker-colon" aria-hidden="true">:</span><span class="line-body">${{formatInlineCues(item.text)}}</span></div><div class="line-meta" aria-hidden="true"><span class="my-line-badge">★ MY LINE</span><svg class="wave-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="4" y1="10" x2="4" y2="14"></line><line x1="8" y1="7" x2="8" y2="17"></line><line x1="12" y1="4" x2="12" y2="20"></line><line x1="16" y1="7" x2="16" y2="17"></line><line x1="20" y1="10" x2="20" y2="14"></line></svg></div>`;
            div.addEventListener("click", () => {{
              if (document.body.classList.contains("practice-mode") && div.classList.contains("highlighted")) {{
                div.classList.toggle("revealed");
              }}
            }});
          }}
          sec.appendChild(div);
        }});
        frag.appendChild(sec);
      }});
      root.replaceChildren(frag);
      if (DATA.scenes.length && !currentSceneId) {{
        currentSceneId = DATA.scenes[0].id;
        sceneBtnLabel.textContent = shortSceneLabel(DATA.scenes[0].title);
      }}
      observeScenes();
      if (currentSpeaker) applyHighlight(currentSpeaker, false);
    }}

    function updateMatchCounter() {{
      if (!matchList.length) {{
        matchCountEl.textContent = "";
        return;
      }}
      const headerH = headerEl.offsetHeight;
      const refY = window.scrollY + headerH + 36;
      let idx = 0;
      for (let i = 0; i < matchList.length; i++) {{
        if (getAbsTop(matchList[i]) <= refY) idx = i;
        else break;
      }}
      matchCountEl.textContent = (idx + 1) + " / " + matchList.length;
    }}

    function applyHighlight(chosen, shouldScroll) {{
      currentSpeaker = chosen;
      try {{ localStorage.setItem("pyazat_speaker", chosen); }} catch (e) {{}}
      const colors = currentData.speakerColors || {{}};
      const hlColor = chosen ? (colors[chosen] || "#4da3ff") : "#4da3ff";
      document.documentElement.style.setProperty("--hl-color", hlColor);
      roleBtnLabel.textContent = chosen || "All Roles";
      roleDot.style.background = chosen ? hlColor : "var(--muted)";

      document.querySelectorAll(".line").forEach(el => {{
        el.classList.remove("highlighted", "dimmed", "cue-before", "revealed");
        if (!chosen) return;
        if (lineMatchesSpeaker(el.dataset.speaker, chosen)) {{
          el.classList.add("highlighted");
        }} else {{
          el.classList.add("dimmed");
        }}
      }});
      document.querySelectorAll(".cue").forEach(el => {{
        el.classList.remove("highlighted", "dimmed", "cue-before");
        if (!chosen) return;
        const txt = el.textContent;
        const isCueMatch = txt.includes(chosen) ||
          (chosen === "Dr" && (txt.includes("Dr.") || txt.includes("နားကြပ်") || txt.includes("မိုးကြိုး") || (txt.includes("ဒေါက်") && !txt.includes("ဒေါက်... ဒေါက်... ဒေါက်")))) ||
          (chosen === "Real Dr" && txt.includes("ဒေါက်... ဒေါက်... ဒေါက်")) ||
          ((chosen === "Rapper" || chosen === "Nurse 1" || chosen === "Sexy Nurse 2") && txt.includes("မိုးကြိုး")) ||
          (chosen === "SRK" && (txt.includes("တက်တူး") || txt.includes("ကမယ်")));
        el.classList.add(isCueMatch ? "highlighted" : "dimmed");
      }});
      document.querySelectorAll(".line.highlighted").forEach(el => {{
        let prev = el.previousElementSibling;
        while (prev && !prev.classList.contains("line")) prev = prev.previousElementSibling;
        if (prev && prev.classList.contains("line") && !prev.classList.contains("highlighted")) {{
          prev.classList.add("cue-before");
        }}
      }});
      matchList = Array.from(document.querySelectorAll(".line.highlighted, .cue.highlighted"));
      floatNav.classList.toggle("visible", !!chosen && matchList.length > 0);
      if (shouldScroll && matchList.length) scrollToEl(matchList[0], true);
      updateMatchCounter();
    }}

    document.getElementById("nextMatch").addEventListener("click", () => {{
      if (!matchList.length) return;
      const curTop = window.scrollY + headerEl.offsetHeight + 24;
      scrollToEl(matchList.find(el => getAbsTop(el) > curTop) || matchList[0], true);
      setTimeout(updateMatchCounter, 30);
    }});
    document.getElementById("prevMatch").addEventListener("click", () => {{
      if (!matchList.length) return;
      const curTop = window.scrollY + headerEl.offsetHeight + 8;
      scrollToEl([...matchList].reverse().find(el => getAbsTop(el) < curTop) || matchList[matchList.length - 1], true);
      setTimeout(updateMatchCounter, 30);
    }});
    document.getElementById("toggleMyLines").addEventListener("click", (e) => {{
      const on = document.body.classList.toggle("my-lines-only");
      e.target.classList.toggle("active", on);
      e.target.setAttribute("aria-pressed", String(on));
      try {{ localStorage.setItem("pyazat_my_lines", on ? "1" : "0"); }} catch (e) {{}}
      updateMatchCounter();
    }});
    document.getElementById("togglePractice").addEventListener("click", (e) => {{
      const on = document.body.classList.toggle("practice-mode");
      e.target.classList.toggle("active", on);
      e.target.setAttribute("aria-pressed", String(on));
      const rb = document.getElementById("revealAllBtn");
      if (rb) rb.textContent = "Reveal All";
      if (!on) document.querySelectorAll(".revealed").forEach(el => el.classList.remove("revealed"));
    }});
    document.getElementById("revealAllBtn").addEventListener("click", (e) => {{
      const lines = Array.from(document.querySelectorAll(".line.highlighted"));
      const anyHidden = lines.some(el => !el.classList.contains("revealed"));
      lines.forEach(el => el.classList.toggle("revealed", anyHidden));
      e.target.textContent = anyHidden ? "Hide All" : "Reveal All";
    }});
    document.getElementById("toggleMore").addEventListener("click", (e) => {{
      const open = document.getElementById("extraControls").classList.toggle("open");
      e.target.classList.toggle("active", open);
      e.target.setAttribute("aria-pressed", String(open));
    }});

    let wakeLock = null, wakeEnabled = false;
    async function acquireWakeLock() {{
      if (!("wakeLock" in navigator)) return;
      try {{ wakeLock = await navigator.wakeLock.request("screen"); }} catch (e) {{}}
    }}
    document.getElementById("toggleWake").addEventListener("click", async (e) => {{
      if (!("wakeLock" in navigator)) {{ e.target.textContent = "Awake: N/A"; return; }}
      wakeEnabled = !wakeEnabled;
      if (wakeEnabled) {{
        await acquireWakeLock();
        e.target.textContent = "Awake: On"; e.target.classList.add("active"); e.target.setAttribute("aria-pressed", "true");
      }} else {{
        try {{ if (wakeLock) await wakeLock.release(); }} catch (e) {{}}
        wakeLock = null;
        e.target.textContent = "Awake: Off"; e.target.classList.remove("active"); e.target.setAttribute("aria-pressed", "false");
      }}
    }});
    document.addEventListener("visibilitychange", () => {{ if (document.visibilityState === "visible" && wakeEnabled) acquireWakeLock(); }});

    document.getElementById("toggleCues").addEventListener("click", (e) => {{
      const hidden = document.body.classList.toggle("hide-cues");
      e.target.classList.toggle("active", hidden);
      e.target.textContent = hidden ? "Show Cues" : "Hide Cues";
      e.target.setAttribute("aria-pressed", String(hidden));
      try {{ localStorage.setItem("pyazat_hide_cues", hidden ? "1" : "0"); }} catch (e) {{}}
    }});

    let lockCopy = false;
    document.getElementById("toggleLock").addEventListener("click", (e) => {{
      lockCopy = !lockCopy;
      e.target.classList.toggle("active", lockCopy);
      e.target.textContent = lockCopy ? "Lock Copy: On" : "Lock Copy: Off";
      e.target.setAttribute("aria-pressed", String(lockCopy));
      try {{ localStorage.setItem("pyazat_lock_copy", lockCopy ? "1" : "0"); }} catch (e) {{}}
    }});

    let fontSize = 17;
    try {{ fontSize = parseInt(localStorage.getItem("pyazat_font") || "17", 10); }} catch (e) {{}}
    document.documentElement.style.setProperty("--font-size", fontSize + "px");
    document.getElementById("fontPlus").addEventListener("click", () => {{
      fontSize = Math.min(26, fontSize + 2);
      document.documentElement.style.setProperty("--font-size", fontSize + "px");
      try {{ localStorage.setItem("pyazat_font", fontSize); }} catch (e) {{}}
    }});
    document.getElementById("fontMinus").addEventListener("click", () => {{
      fontSize = Math.max(13, fontSize - 2);
      document.documentElement.style.setProperty("--font-size", fontSize + "px");
      try {{ localStorage.setItem("pyazat_font", fontSize); }} catch (e) {{}}
    }});

    document.getElementById("toggleTheme").addEventListener("click", (e) => {{
      const isLight = document.body.classList.toggle("light");
      e.target.textContent = isLight ? "🌙" : "☀️";
      e.target.setAttribute("aria-pressed", String(isLight));
      if (themeMeta) themeMeta.setAttribute("content", isLight ? "#f8f9fa" : "#000000");
      try {{ localStorage.setItem("pyazat_theme", isLight ? "light" : "oled"); }} catch (e) {{}}
    }});

    let scrollTimer = null;
    window.addEventListener("scroll", () => {{
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(() => {{
        updateMatchCounter();
        const headerH = headerEl.offsetHeight;
        for (const el of document.querySelectorAll("#scriptRoot [data-idx]")) {{
          if (el.getBoundingClientRect().top >= headerH) {{
            try {{ localStorage.setItem("pyazat_pos", JSON.stringify({{ scene: el.dataset.scene, idx: el.dataset.idx }})); }} catch (e) {{}}
            break;
          }}
        }}
      }}, 200);
    }}, {{ passive: true }});

    // Render immediately from baked script data
    renderScript(FALLBACK_DATA);
    syncStatus.textContent = "Updated " + (FALLBACK_DATA.updatedAt || "");

    // Restore settings
    try {{
      if (localStorage.getItem("pyazat_theme") === "light") {{
        document.body.classList.add("light");
        document.getElementById("toggleTheme").textContent = "🌙";
        document.getElementById("toggleTheme").setAttribute("aria-pressed", "true");
        if (themeMeta) themeMeta.setAttribute("content", "#f8f9fa");
      }}
      if (localStorage.getItem("pyazat_hide_cues") === "1") {{
        document.body.classList.add("hide-cues");
        const tc = document.getElementById("toggleCues");
        tc.classList.add("active"); tc.textContent = "Show Cues"; tc.setAttribute("aria-pressed", "true");
      }}
      if (localStorage.getItem("pyazat_my_lines") === "1") {{
        document.body.classList.add("my-lines-only");
        const tm = document.getElementById("toggleMyLines");
        tm.classList.add("active"); tm.setAttribute("aria-pressed", "true");
      }}
      if (localStorage.getItem("pyazat_lock_copy") === "1") {{
        lockCopy = true;
        const tl = document.getElementById("toggleLock");
        tl.classList.add("active"); tl.textContent = "Lock Copy: On"; tl.setAttribute("aria-pressed", "true");
      }}
      const urlParams = new URLSearchParams(window.location.search);
      const urlRole = urlParams.get("role");
      const urlScene = urlParams.get("scene");
      const savedSpeaker = urlRole !== null ? urlRole : localStorage.getItem("pyazat_speaker");
      if (savedSpeaker) applyHighlight(savedSpeaker, false);
      if (urlScene) {{
        const targetScene = document.getElementById(urlScene);
        if (targetScene) scrollToEl(targetScene, true);
      }} else {{
        const savedPos = localStorage.getItem("pyazat_pos");
        if (savedPos) {{
          const pos = JSON.parse(savedPos);
          const target = document.querySelector(`[data-scene="${{pos.scene}}"][data-idx="${{pos.idx}}"]`);
          if (target) scrollToEl(target, true);
        }}
      }}
    }} catch (e) {{}}

    function parseGoogleDocHtml(html) {{
      const doc = new DOMParser().parseFromString(html, "text/html");
      const colors = currentData.speakerColors || {{}};
      const scenes = [];
      const speakers = [];
      let cur = null;

      doc.querySelectorAll("h2, p").forEach(el => {{
        if (el.closest("table")) return;
        const s = el.textContent.replace(/\\s+/g, " ").trim();
        if (!s) return;
        if (el.tagName === "H2") {{
          if (s.includes("ဇာတ်ကောင်")) return;
          cur = {{ id: "scene-" + scenes.length, title: s, items: [] }};
          scenes.push(cur);
          return;
        }}
        if (!cur) return;
        if (s.startsWith("Pacing Key:") || s.startsWith("ပြီးပါပြီ")) {{
          cur.items.push({{ type: "note", text: s }});
          return;
        }}
        if ((s.startsWith("[") && s.endsWith("]")) || (s.startsWith("(") && s.endsWith(")"))) {{
          cur.items.push({{ type: "cue", text: s }});
          return;
        }}
        const m = s.match(/^([^:\\n]+?):\\s*(.*)$/);
        if (m && m[1].trim().length <= 32) {{
          const sp = m[1].trim();
          const body = m[2].trim();
          if (!speakers.includes(sp) && sp !== "Pacing Key" && sp !== "လူနာများ" && !sp.includes("+") && !cur.title.startsWith("Draft")) speakers.push(sp);
          cur.items.push({{ type: "line", speaker: sp, color: colors[sp] || "#90caf9", text: body }});
        }} else {{
          const prevLine = [...cur.items].reverse().find(it => it.type === "line");
          if (prevLine) cur.items.push({{ type: "line", speaker: prevLine.speaker, color: prevLine.color, text: s }});
          else cur.items.push({{ type: "cue", text: s }});
        }}
      }});
      return scenes.length >= 3 ? {{ scenes, speakers, speakerColors: colors }} : null;
    }}

    const updateBanner = document.getElementById("updateBanner");
    let pendingData = null;

    document.getElementById("applyUpdateBtn").addEventListener("click", () => {{
      if (pendingData) {{
        const y = window.scrollY;
        renderScript(pendingData);
        window.scrollTo({{ top: y, behavior: "auto" }});
        syncStatus.textContent = "🟢 Updated (" + (pendingData.updatedAt || "now") + ")";
        pendingData = null;
      }}
      updateBanner.classList.remove("show");
    }});
    document.getElementById("dismissUpdateBtn").addEventListener("click", () => {{
      updateBanner.classList.remove("show");
    }});

    function syncScript(manual, background) {{
      if (lockCopy && !manual) return;
      if (manual) syncStatus.textContent = "Syncing...";
      fetch(DOC_HTML_URL + "&t=" + Date.now(), {{ cache: "no-store" }})
        .then(r => r.ok ? r.text() : Promise.reject(r.status))
        .then(html => {{
          const parsed = parseGoogleDocHtml(html);
          if (!parsed) return Promise.reject("parse");
          const oldKey = JSON.stringify(currentData.scenes);
          const newKey = JSON.stringify(parsed.scenes);
          const nowStr = new Date().toLocaleTimeString([], {{ hour: "2-digit", minute: "2-digit" }});
          parsed.buildId = "live-" + Date.now();
          parsed.updatedAt = "Live · " + nowStr;
          if (newKey !== oldKey) {{
            if (background) {{
              pendingData = parsed;
              updateBanner.classList.add("show");
              return;
            }}
            renderScript(parsed);
          }}
          syncStatus.textContent = "🟢 Live synced (" + nowStr + ")";
        }})
        .catch(() => {{
          if (background) return;
          fetch(SCRIPT_JSON_URL + "?t=" + Date.now(), {{ cache: "no-store" }})
            .then(r => r.ok ? r.json() : Promise.reject(r.status))
            .then(data => {{
              if (!data || !Array.isArray(data.scenes)) return;
              if (data.buildId !== renderedBuildId) renderScript(data);
              syncStatus.textContent = "🟡 Saved copy · " + (data.updatedAt || "");
            }})
            .catch(() => {{
              syncStatus.textContent = "⚪ Offline copy · " + (currentData.updatedAt || "");
            }});
        }});
    }}
    document.getElementById("syncNow").addEventListener("click", () => syncScript(true, false));
    if (!lockCopy) syncScript(false, false);
    setInterval(() => {{
      if (!lockCopy && document.visibilityState === "visible") syncScript(false, true);
    }}, 60000);

    if ("serviceWorker" in navigator) {{
      navigator.serviceWorker.register("./sw.js").catch(() => {{}});
    }}
  </script>
</body>
</html>
"""

HTML_PATH.write_text(html, encoding="utf-8")
print(f"Built {HTML_PATH} and {JSON_PATH} with {len(scenes)} scenes and {len(all_speakers)} speakers (buildId={build_id}).")
