import json
import re
import time
import urllib.request
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

DOC_HTML_URL = "https://docs.google.com/document/d/1DV61tLT2i-loFbooJxna9g7FcB9g991cFarrGblD16Q/export?format=html"
ROOT = Path(__file__).resolve().parent
SCRIPT_JSON = ROOT / "script.json"
HTML_PATH = ROOT / "index.html"
BUILD_PY = ROOT / "build_site.py"


class DocHTMLParser(HTMLParser):
    """Extract only real <h2> headings and <p> paragraphs, skipping <table> completely."""
    def __init__(self):
        super().__init__()
        self.in_table = 0
        self.cur_tag = None
        self.buf = []
        self.blocks = []

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.in_table += 1
        elif tag in ("h1", "h2", "h3", "p") and self.in_table == 0:
            self.cur_tag = tag
            self.buf = []

    def handle_endtag(self, tag):
        if tag == "table" and self.in_table > 0:
            self.in_table -= 1
        elif tag == self.cur_tag and self.in_table == 0:
            text = re.sub(r"\s+", " ", "".join(self.buf)).strip()
            if text:
                self.blocks.append((self.cur_tag, text))
            self.cur_tag = None
            self.buf = []

    def handle_data(self, data):
        if self.cur_tag and self.in_table == 0:
            self.buf.append(data)


def parse_blocks(blocks, speaker_colors):
    scenes = []
    current_scene = None
    all_speakers = []
    for tag, s in blocks:
        if tag == "h2":
            if "ဇာတ်ကောင်" in s:
                continue
            current_scene = {"id": f"scene-{len(scenes)}", "title": s, "items": []}
            scenes.append(current_scene)
            continue
        if current_scene is None:
            continue
        if s.startswith("Pacing Key:") or s.startswith("ပြီးပါပြီ"):
            current_scene["items"].append({"type": "note", "text": s})
            continue
        if (s.startswith("[") and s.endswith("]")) or (s.startswith("(") and s.endswith(")")):
            current_scene["items"].append({"type": "cue", "text": s})
            continue
        m = re.match(r"^([^:\n]+?):\s*(.*)$", s)
        if m and len(m.group(1).strip()) <= 32:
            speaker = m.group(1).strip()
            body = m.group(2).strip()
            if speaker not in all_speakers and speaker not in ("Pacing Key", "လူနာများ") and "+" not in speaker and not current_scene["title"].startswith("Draft"):
                all_speakers.append(speaker)
            current_scene["items"].append({
                "type": "line",
                "speaker": speaker,
                "color": speaker_colors.get(speaker, "#90caf9"),
                "text": body,
            })
        else:
            prev_line = next((it for it in reversed(current_scene["items"]) if it["type"] == "line"), None)
            if prev_line:
                current_scene["items"].append({
                    "type": "line",
                    "speaker": prev_line["speaker"],
                    "color": prev_line["color"],
                    "text": s,
                })
            else:
                current_scene["items"].append({"type": "cue", "text": s})
    return scenes, all_speakers


def main():
    old_data = json.loads(SCRIPT_JSON.read_text(encoding="utf-8")) if SCRIPT_JSON.exists() else {}
    speaker_colors = old_data.get("speakerColors", {})

    raw_html = urllib.request.urlopen(DOC_HTML_URL, timeout=30).read().decode("utf-8", errors="replace")
    parser = DocHTMLParser()
    parser.feed(raw_html)
    scenes, speakers = parse_blocks(parser.blocks, speaker_colors)

    if len(scenes) < 3:
        raise RuntimeError(f"Unexpectedly few scenes parsed ({len(scenes)}); aborting sync.")

    # Only write & rebuild if script content actually changed (avoid empty commits)
    if old_data.get("scenes") == scenes and old_data.get("speakers") == speakers:
        print("NO_CHANGES")
        return

    mmt = timezone(timedelta(hours=6, minutes=30))
    new_payload = {
        "buildId": str(int(time.time())),
        "updatedAt": datetime.now(mmt).strftime("%d %b · %I:%M %p"),
        "scenes": scenes,
        "speakers": speakers,
        "speakerColors": speaker_colors,
    }
    SCRIPT_JSON.write_text(json.dumps(new_payload, ensure_ascii=False), encoding="utf-8")

    # Update baked FALLBACK_DATA in index.html in place (marker-bounded so `;` in dialogue is safe)
    html = HTML_PATH.read_text(encoding="utf-8")
    replacement = f"// __FALLBACK_DATA_START__\n    const FALLBACK_DATA = {json.dumps(new_payload, ensure_ascii=False)};\n    // __FALLBACK_DATA_END__"
    new_html, n = re.subn(
        r"// __FALLBACK_DATA_START__.*?// __FALLBACK_DATA_END__",
        lambda _: replacement,
        html,
        count=1,
        flags=re.DOTALL,
    )
    if n == 1:
        HTML_PATH.write_text(new_html, encoding="utf-8")
    else:
        raise RuntimeError("Missing FALLBACK_DATA markers in index.html")
    print(f"SYNCED {len(scenes)} scenes, {len(speakers)} speakers")


if __name__ == "__main__":
    main()
