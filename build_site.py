import json
import re
import time
from pathlib import Path

ROOT = Path(r"C:\Users\Eyren\.gemini\antigravity\scratch\pyazat-script-reader")
MD_PATH = ROOT / "latest.md"
HTML_PATH = ROOT / "index.html"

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

    # Pure stage direction (supports [...], (...), *[...]*, *(...)*)
    s_nostar = s.strip("*").strip()
    if (s_nostar.startswith("[") and s_nostar.endswith("]")) or (s_nostar.startswith("(") and s_nostar.endswith(")")):
        current_scene["items"].append({"type": "cue", "text": s_nostar})
        continue

    # Speaker line: **Speaker:** text  OR  Speaker: text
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

data_json = json.dumps({"scenes": scenes, "speakers": all_speakers}, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="my">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="theme-color" content="#000000" />
  <title>ဒေါက်တာရမ်းကုနဲ့ သူ၏တနေ့တာ — Rehearsal Reader</title>
  <style>
    :root {{
      --bg: #000000;
      --surface: #0a0a0a;
      --border: #1c1c1e;
      --text: #e8eaed;
      --muted: #9aa0a6;
      --dim: 0.42;
      --font-size: 17px;
    }}
    body.light {{
      --bg: #f8f9fa;
      --surface: #ffffff;
      --border: #dadce0;
      --text: #202124;
      --muted: #5f6368;
      --dim: 0.42;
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
      justify-content: center;
      width: 100%;
    }}
    .controls select {{
      flex: 1 1 0;
      min-width: 0;
      text-overflow: ellipsis;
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
    select, button {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font-size: 16px;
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
      margin: 16px auto 4px;
      padding: 0 14px;
      font-size: 1.3em;
      font-weight: 700;
    }}
    .page-sub {{
      max-width: 720px;
      margin: 0 auto 12px;
      padding: 0 14px;
      font-size: 12px;
      color: var(--muted);
    }}
    main {{
      max-width: 720px;
      margin: 0 auto;
      padding: 8px 14px 56px;
      font-size: var(--font-size);
    }}
    .scene {{
      margin-bottom: 30px;
      padding-top: 8px;
      border-top: 1px solid var(--border);
      scroll-margin-top: 72px;
    }}
    .scene:first-child {{ border-top: none; }}
    .scene h2 {{
      color: #4da3ff;
      font-size: 1.2em;
      margin: 0 0 14px;
    }}
    .line {{
      padding: 8px 12px;
      margin: 8px 0;
      border-radius: 8px;
      border-left: 3px solid transparent;
      transition: opacity 0.15s ease, background 0.15s ease;
    }}
    .line.highlighted, .cue.highlighted {{
      background: rgba(255, 255, 255, 0.06);
      border-left-color: #4da3ff;
    }}
    body.light .line.highlighted, body.light .cue.highlighted {{
      background: rgba(26, 115, 232, 0.08);
    }}
    .line.dimmed, .cue.dimmed {{
      opacity: var(--dim);
    }}
    .line.cue-before {{
      opacity: 1;
    }}
    .speaker {{
      font-weight: 700;
      margin-right: 6px;
    }}
    .cue {{
      color: var(--muted);
      font-size: 0.9em;
      margin: 8px 0;
      padding: 5px 12px;
      border-left: 3px solid transparent;
      border-radius: 8px;
      background: rgba(255, 255, 255, 0.03);
    }}
    body.light .cue {{
      background: rgba(0, 0, 0, 0.03);
    }}
    .inline-cue {{
      color: var(--muted);
      font-size: 0.9em;
    }}
    body.hide-cues .cue, body.hide-cues .inline-cue {{
      display: none;
    }}
    body.my-lines-only .line.dimmed, body.my-lines-only .cue.dimmed {{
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
      bottom: 32px;
      z-index: 95;
      display: none;
      align-items: center;
      gap: 6px;
      padding: 4px 6px;
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 999px;
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.5);
      white-space: nowrap;
    }}
    .float-nav.visible {{
      display: flex;
    }}
    .float-nav button {{
      min-width: 40px;
      min-height: 40px;
      border-radius: 999px;
      padding: 6px 12px;
      font-size: 14px;
    }}
    .match-count {{
      font-size: 13px;
      font-weight: 600;
      color: var(--text);
      padding: 0 4px;
      min-width: 48px;
      text-align: center;
      font-variant-numeric: tabular-nums;
    }}
    @media (orientation: landscape) and (min-width: 700px) {{
      .top-row, .page-title, .page-sub, main {{
        max-width: 1040px;
      }}
      main {{
        padding: 10px 28px 24px;
      }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="top-row">
      <div class="controls">
        <select id="sceneSelect" aria-label="Jump to scene">
          <option value="">Scene...</option>
        </select>
        <select id="speakerSelect" aria-label="Highlight character">
          <option value="">All Characters</option>
        </select>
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
  <main id="scriptRoot"></main>
  <div id="floatNav" class="float-nav" role="navigation" aria-label="My line navigation">
    <button id="toggleMyLines" type="button" aria-pressed="false">My Lines</button>
    <button id="prevMatch" type="button" aria-label="Previous line">↑</button>
    <span id="matchCount" class="match-count"></span>
    <button id="nextMatch" type="button" aria-label="Next line">↓</button>
  </div>
  <footer style="position:fixed;bottom:0;left:0;right:0;text-align:center;color:var(--muted);font-size:11px;padding:4px 10px;background:var(--bg);border-top:1px solid var(--border);z-index:90;">Made By Shin Myat Tun with Love</footer>

  <script>
    const DOC_TXT_URL = "https://docs.google.com/document/d/1DV61tLT2i-loFbooJxna9g7FcB9g991cFarrGblD16Q/export?format=txt";
    const BUILD_ID = "{int(time.time())}";
    const SPEAKER_COLORS = {json.dumps(SPEAKER_COLORS, ensure_ascii=False)};
    const FALLBACK_DATA = {data_json};
    const root = document.getElementById("scriptRoot");
    const sceneSelect = document.getElementById("sceneSelect");
    const speakerSelect = document.getElementById("speakerSelect");
    const syncStatus = document.getElementById("syncStatus");
    const floatNav = document.getElementById("floatNav");
    const matchCountEl = document.getElementById("matchCount");
    const themeMeta = document.querySelector('meta[name="theme-color"]');
    let sceneObserver = null;
    let renderedJSON = "";

    const headerEl = document.querySelector("header");
    function syncHeaderH() {{
      document.documentElement.style.setProperty("--header-h", headerEl.offsetHeight + "px");
    }}
    syncHeaderH();
    if ("ResizeObserver" in window) new ResizeObserver(syncHeaderH).observe(headerEl);
    window.addEventListener("resize", syncHeaderH);

    // Safety net for iOS Safari: if focusing a dropdown makes the browser scroll, put it back
    (function guardSelectScrollJump() {{
      let savedY = 0, guardUntil = 0;
      [sceneSelect, speakerSelect].forEach(sel => {{
        sel.addEventListener("focus", () => {{ savedY = window.scrollY; guardUntil = performance.now() + 1500; }});
        sel.addEventListener("change", () => {{ guardUntil = 0; }});
        sel.addEventListener("blur", () => {{ guardUntil = 0; }});
      }});
      window.addEventListener("scroll", () => {{
        if (guardUntil && performance.now() < guardUntil && Math.abs(window.scrollY - savedY) > 2) {{
          window.scrollTo(0, savedY);
        }}
      }}, {{ passive: true }});
    }})();

    function captureAnchor() {{
      if (window.scrollY < 10) return null;
      const headerH = document.querySelector("header").offsetHeight;
      for (const el of document.querySelectorAll("#scriptRoot [data-idx]")) {{
        const top = el.getBoundingClientRect().top;
        if (top >= headerH) return {{ scene: el.dataset.scene, idx: el.dataset.idx, offset: top - headerH }};
      }}
      return null;
    }}
    function restoreAnchor(a) {{
      if (!a) return;
      const el = document.querySelector(`#scriptRoot [data-scene="${{a.scene}}"][data-idx="${{a.idx}}"]`);
      if (!el) return;
      const headerH = document.querySelector("header").offsetHeight;
      window.scrollTo({{ top: el.offsetTop - headerH - a.offset, behavior: "auto" }});
    }}

    function escapeHtml(s) {{
      return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }}

    function formatInlineCues(text) {{
      return escapeHtml(text)
        .replace(/\\*?(\\[[^\\]]+\\]|\\([^)]+\\))\\*?/g, '<span class="inline-cue">$1</span>')
        .replace(/\\*+/g, "");
    }}

    function parseGoogleDocTxt(txt) {{
      const lines = txt.split(/\\r?\\n/);
      const scenes = [];
      const speakers = [];
      let cur = null;
      const sceneTitleRe = /^(အဖွင့်ခန်း|တုံကင်နံပါတ်|Surprise:|ဇာတ်သိမ်းခန်း|Draft:)/;

      for (const raw of lines) {{
        const s = raw.trim();
        if (!s || s === "ဒေါက်တာရမ်းကုနဲ့ သူ၏တနေ့တာ" || s === "##") continue;
        if (sceneTitleRe.test(s) && (!s.includes(":") || s.startsWith("Draft:") || s.startsWith("Surprise:"))) {{
          cur = {{ id: "scene-" + scenes.length, title: s, items: [] }};
          scenes.push(cur);
          continue;
        }}
        if (!cur) continue;
        if (s.startsWith("Pacing Key:") || s.startsWith("ပြီးပါပြီ")) {{
          cur.items.push({{ type: "note", text: s.replace(/\\*+/g, "") }});
          continue;
        }}
        const sNoStar = s.replace(/^\\*+|\\*+$/g, "").trim();
        if ((sNoStar.startsWith("[") && sNoStar.endsWith("]")) || (sNoStar.startsWith("(") && sNoStar.endsWith(")"))) {{
          cur.items.push({{ type: "cue", text: sNoStar }});
          continue;
        }}
        const m = s.match(/^([^\\n:]+?):\\s*(.*)$/);
        if (m && m[1].trim().length <= 32) {{
          const sp = m[1].trim();
          const body = m[2].trim();
          if (!speakers.includes(sp) && sp !== "Pacing Key" && sp !== "လူနာများ" && !sp.includes("+") && !cur.title.startsWith("Draft")) speakers.push(sp);
          cur.items.push({{ type: "line", speaker: sp, color: SPEAKER_COLORS[sp] || "#90caf9", text: body }});
        }} else {{
          const prevLine = [...cur.items].reverse().find(it => it.type === "line");
          if (prevLine) {{
            cur.items.push({{ type: "line", speaker: prevLine.speaker, color: prevLine.color, text: s }});
          }} else {{
            cur.items.push({{ type: "cue", text: sNoStar }});
          }}
        }}
      }}
      return scenes.length >= 3 ? {{ scenes, speakers }} : null;
    }}

    let lastUserScroll = 0;
    let ignoreObserverUntil = 0;

    function observeScenes() {{
      if (!("IntersectionObserver" in window)) return;
      if (sceneObserver) sceneObserver.disconnect();
      sceneObserver = new IntersectionObserver((entries) => {{
        if (document.activeElement === sceneSelect || Date.now() < ignoreObserverUntil) return;
        for (const entry of entries) {{
          if (entry.isIntersecting) {{
            sceneSelect.value = entry.target.id;
            break;
          }}
        }}
      }}, {{ rootMargin: "-15% 0px -75% 0px" }});
      document.querySelectorAll(".scene").forEach(sec => sceneObserver.observe(sec));
    }}

    function shortSceneLabel(title) {{
      const m = title.match(/တုံကင်နံပါတ်\s*\(([^)]+)\)\s*[—-]\s*(.+)/);
      if (m) return m[1] + " · " + m[2].trim();
      if (title.startsWith("Surprise:")) return "★ Boss";
      if (title.startsWith("ဇာတ်သိမ်းခန်း")) return "ဇာတ်သိမ်း";
      return title;
    }}

    function renderScript(DATA) {{
      const prevScene = sceneSelect.value;
      const prevSpeaker = speakerSelect.value;
      const anchor = captureAnchor();
      renderedJSON = JSON.stringify(DATA);

      const frag = document.createDocumentFragment();
      const newSceneOpts = [Object.assign(document.createElement("option"), {{ value: "", textContent: "Scene..." }})];
      const newSpeakerOpts = [Object.assign(document.createElement("option"), {{ value: "", textContent: "All Characters" }})];

      DATA.speakers.forEach(sp => {{
        const opt = document.createElement("option");
        opt.value = sp;
        opt.textContent = sp;
        newSpeakerOpts.push(opt);
      }});

      DATA.scenes.forEach(scene => {{
        const opt = document.createElement("option");
        opt.value = scene.id;
        opt.textContent = shortSceneLabel(scene.title);
        newSceneOpts.push(opt);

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
            div.className = "line";
            div.dataset.speaker = item.speaker;
            div.innerHTML = `<span class="speaker" style="color:${{item.color}}">${{escapeHtml(item.speaker)}}:</span>` + formatInlineCues(item.text);
          }}
          sec.appendChild(div);
        }});
        frag.appendChild(sec);
      }});

      // Atomic swap so page height never collapses to 0 on iPad Safari
      root.replaceChildren(frag);
      sceneSelect.replaceChildren(...newSceneOpts);
      speakerSelect.replaceChildren(...newSpeakerOpts);

      observeScenes();
      if (prevScene) sceneSelect.value = prevScene;
      if (prevSpeaker) {{
        speakerSelect.value = prevSpeaker;
        applyHighlight(prevSpeaker, false);
      }}
      restoreAnchor(anchor);
    }}

    sceneSelect.addEventListener("change", () => {{
      if (sceneSelect.value) {{
        ignoreObserverUntil = Date.now() + 900;
        const target = document.getElementById(sceneSelect.value);
        if (target) scrollToEl(target, true);
      }}
    }});

    let matchList = [];

    function getAbsTop(el) {{
      return el.getBoundingClientRect().top + window.scrollY;
    }}

    function scrollToEl(el, instant) {{
      if (!el) return;
      const headerH = document.querySelector("header").offsetHeight;
      window.scrollTo({{ top: Math.max(0, getAbsTop(el) - headerH - 14), behavior: instant ? "auto" : "smooth" }});
    }}

    function updateMatchCounter() {{
      if (!matchList.length) {{
        matchCountEl.textContent = "";
        return;
      }}
      const headerH = document.querySelector("header").offsetHeight;
      const refY = window.scrollY + headerH + 36;
      let idx = 0;
      for (let i = 0; i < matchList.length; i++) {{
        if (getAbsTop(matchList[i]) <= refY) idx = i;
        else break;
      }}
      matchCountEl.textContent = (idx + 1) + " / " + matchList.length;
    }}

    function applyHighlight(chosen, shouldScroll) {{
      try {{ localStorage.setItem("pyazat_speaker", chosen); }} catch (e) {{}}
      const PATIENTS = ["မယရ", "Rapper", "Gay", "Girl 1", "Girl 2", "TT", "အမေ", "Miss", "ဘိုးတော်", "ဘိုးတော်မယား", "SRK", "ဇမသ"];
      document.querySelectorAll(".line").forEach(el => {{
        el.classList.remove("highlighted", "dimmed", "cue-before");
        if (!chosen) return;
        const parts = el.dataset.speaker.split("+").map(s => s.trim());
        const isMatch = parts.includes(chosen) ||
          ((chosen === "မယား ၁" || chosen === "မယား ၂") && el.dataset.speaker === "မယား ၁ + ၂") ||
          (PATIENTS.includes(chosen) && parts.includes("လူနာများ"));
        if (isMatch) {{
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
          (chosen === "SRK" && (txt.includes("တက်တူး") || txt.includes("ကမယ်"))) ||
          ((chosen === "မယား ၁" || chosen === "မယား ၂") && txt.includes("လင်ဒရူး"));
        if (isCueMatch) {{
          el.classList.add("highlighted");
        }} else {{
          el.classList.add("dimmed");
        }}
      }});
      // Keep 1 dialogue line right before each highlighted line at full opacity (skipping stage cues)
      document.querySelectorAll(".line.highlighted").forEach(el => {{
        let prev = el.previousElementSibling;
        while (prev && !prev.classList.contains("line")) {{
          prev = prev.previousElementSibling;
        }}
        if (prev && prev.classList.contains("line") && !prev.classList.contains("highlighted")) {{
          prev.classList.add("cue-before");
        }}
      }});
      matchList = Array.from(document.querySelectorAll(".line.highlighted, .cue.highlighted"));
      floatNav.classList.toggle("visible", !!chosen && matchList.length > 0);
      if (shouldScroll && matchList.length) {{
        scrollToEl(matchList[0], true);
      }}
      updateMatchCounter();
    }}

    document.getElementById("nextMatch").addEventListener("click", () => {{
      if (!matchList.length) return;
      const headerH = document.querySelector("header").offsetHeight;
      const curTop = window.scrollY + headerH + 24;
      const next = matchList.find(el => getAbsTop(el) > curTop) || matchList[0];
      scrollToEl(next, true);
      setTimeout(updateMatchCounter, 30);
    }});

    document.getElementById("prevMatch").addEventListener("click", () => {{
      if (!matchList.length) return;
      const headerH = document.querySelector("header").offsetHeight;
      const curTop = window.scrollY + headerH + 8;
      const prev = [...matchList].reverse().find(el => getAbsTop(el) < curTop) || matchList[matchList.length - 1];
      scrollToEl(prev, true);
      setTimeout(updateMatchCounter, 30);
    }});

    document.getElementById("toggleMyLines").addEventListener("click", (e) => {{
      const on = document.body.classList.toggle("my-lines-only");
      e.target.classList.toggle("active", on);
      e.target.setAttribute("aria-pressed", String(on));
      try {{ localStorage.setItem("pyazat_my_lines", on ? "1" : "0"); }} catch (e) {{}}
      updateMatchCounter();
    }});

    speakerSelect.addEventListener("change", (e) => {{
      applyHighlight(speakerSelect.value, e.isTrusted);
    }});

    document.getElementById("toggleMore").addEventListener("click", (e) => {{
      const open = document.getElementById("extraControls").classList.toggle("open");
      e.target.classList.toggle("active", open);
      e.target.setAttribute("aria-pressed", String(open));
    }});

    let wakeLock = null;
    let wakeEnabled = false;
    async function acquireWakeLock() {{
      if (!("wakeLock" in navigator)) return;
      try {{ wakeLock = await navigator.wakeLock.request("screen"); }} catch (e) {{}}
    }}
    document.getElementById("toggleWake").addEventListener("click", async (e) => {{
      if (!("wakeLock" in navigator)) {{
        e.target.textContent = "Awake: N/A";
        return;
      }}
      wakeEnabled = !wakeEnabled;
      if (wakeEnabled) {{
        await acquireWakeLock();
        e.target.textContent = "Awake: On";
        e.target.classList.add("active");
        e.target.setAttribute("aria-pressed", "true");
      }} else {{
        try {{ if (wakeLock) await wakeLock.release(); }} catch (e) {{}}
        wakeLock = null;
        e.target.textContent = "Awake: Off";
        e.target.classList.remove("active");
        e.target.setAttribute("aria-pressed", "false");
      }}
    }});
    document.addEventListener("visibilitychange", () => {{
      if (document.visibilityState === "visible" && wakeEnabled) acquireWakeLock();
    }});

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

    // Save scroll position by scene + item index instead of pixels
    let scrollTimer = null;
    window.addEventListener("scroll", () => {{
      lastUserScroll = Date.now();
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(() => {{
        updateMatchCounter();
        const headerH = document.querySelector("header").offsetHeight;
        const items = document.querySelectorAll("#scriptRoot [data-idx]");
        for (const el of items) {{
          if (el.getBoundingClientRect().top >= headerH) {{
            try {{
              localStorage.setItem("pyazat_pos", JSON.stringify({{ scene: el.dataset.scene, idx: el.dataset.idx }}));
            }} catch (e) {{}}
            break;
          }}
        }}
      }}, 200);
    }}, {{ passive: true }});

    // Initial render: prefer cached live parse ONLY if it matches this deployed BUILD_ID
    let initialData = FALLBACK_DATA;
    let statusText = "· ⚪ Latest copy";
    try {{
      const cached = localStorage.getItem("pyazat_cached_script");
      const cachedBuild = localStorage.getItem("pyazat_cached_build");
      const cachedTime = localStorage.getItem("pyazat_cached_time");
      if (cached && cachedBuild === BUILD_ID) {{
        initialData = JSON.parse(cached);
        statusText = "· 📦 Cached (" + (cachedTime || "recent") + ")";
      }} else if (cached && cachedBuild !== BUILD_ID) {{
        localStorage.removeItem("pyazat_cached_script");
        localStorage.removeItem("pyazat_cached_build");
        localStorage.removeItem("pyazat_cached_time");
      }}
    }} catch (e) {{}}

    renderScript(initialData);
    syncStatus.textContent = statusText;

    // Restore saved settings on load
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
        tc.classList.add("active");
        tc.textContent = "Show Cues";
        tc.setAttribute("aria-pressed", "true");
      }}
      if (localStorage.getItem("pyazat_my_lines") === "1") {{
        document.body.classList.add("my-lines-only");
        const tm = document.getElementById("toggleMyLines");
        tm.classList.add("active");
        tm.setAttribute("aria-pressed", "true");
      }}
      if (localStorage.getItem("pyazat_lock_copy") === "1") {{
        lockCopy = true;
        const tl = document.getElementById("toggleLock");
        tl.classList.add("active");
        tl.textContent = "Lock Copy: On";
        tl.setAttribute("aria-pressed", "true");
      }}
      const savedSpeaker = localStorage.getItem("pyazat_speaker");
      if (savedSpeaker) {{
        speakerSelect.value = savedSpeaker;
        applyHighlight(savedSpeaker, false);
      }}
      const savedPos = localStorage.getItem("pyazat_pos");
      if (savedPos) {{
        const pos = JSON.parse(savedPos);
        const target = document.querySelector(`[data-scene="${{pos.scene}}"][data-idx="${{pos.idx}}"]`);
        if (target) scrollToEl(target, true);
      }}
    }} catch (e) {{}}

    function syncLive(manual) {{
      if (lockCopy && !manual) return;
      if (manual) syncStatus.textContent = "· 🔄 Syncing...";
      fetch(DOC_TXT_URL + "&t=" + Date.now(), {{ cache: "no-store" }})
        .then(r => r.ok ? r.text() : Promise.reject(r.status))
        .then(txt => {{
          if (lockCopy && !manual) return;
          const parsed = parseGoogleDocTxt(txt);
          if (!parsed) {{
            if (manual) syncStatus.textContent = "· ⚠️ Doc format error";
            return;
          }}
          const json = JSON.stringify(parsed);
          const apply = () => {{
            if (lockCopy && !manual) return;
            if (json !== renderedJSON) renderScript(parsed);
            const nowStr = new Date().toLocaleTimeString([], {{ hour: "2-digit", minute: "2-digit" }});
            syncStatus.textContent = "· 🟢 Live synced (" + nowStr + ")";
            try {{
              localStorage.setItem("pyazat_cached_script", json);
              localStorage.setItem("pyazat_cached_build", BUILD_ID);
              localStorage.setItem("pyazat_cached_time", nowStr);
            }} catch (e) {{}}
          }};
          const whenIdle = () => {{
            const a = document.activeElement;
            if (!manual && (a === sceneSelect || a === speakerSelect || Date.now() - lastUserScroll < 900)) {{
              setTimeout(whenIdle, 400);
            }} else {{
              apply();
            }}
          }};
          whenIdle();
        }})
        .catch(() => {{
          syncStatus.textContent = "· ⚠️ Offline / sync failed (using saved copy)";
        }});
    }}

    document.getElementById("syncNow").addEventListener("click", () => syncLive(true));
    if (!lockCopy) syncLive(false);
  </script>
</body>
</html>
"""

HTML_PATH.write_text(html, encoding="utf-8")
print(f"Built {HTML_PATH} with {len(scenes)} scenes and {len(all_speakers)} speakers.")
