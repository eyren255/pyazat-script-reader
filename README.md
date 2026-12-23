# Pyazat Script Reader

Zero-dependency, offline-ready rehearsal script reader synced with Google Docs.

## Editing the Script (Google Doc)
- **Scenes**: Use `Heading 2` (`##`) for scene titles (e.g., `အဖွင့်ခန်း`, `တုံကင်နံပါတ် (၁) — မယရ`, `Surprise: Boss (Not a Patient)`).
- **Dialogue**: `Speaker: Line text` (e.g., `Dr: ဟုတ်ကဲ့။`). Dual speakers use `+` (e.g., `Real Dr + လူနာများ:`).
- **Stage Cues**: Wrap standalone or inline directions in `[...]` or `(...)`.
- **Tables**: Tables at the top of the doc are automatically skipped when parsing.

## Syncing Updates
- **Automatic**: GitHub Actions runs `.github/workflows/sync-doc.yml` every 30 minutes to update `script.json` and `index.html`.
- **Manual**: Go to **Actions → Sync Google Doc → Run workflow** on GitHub for an immediate rebuild.
- **Local**: Run `python build_site.py` (from `latest.md`) or `python sync_from_html.py` (from the live Google Doc).

## Adding Characters or Colors
Add the speaker name and hex color to `SPEAKER_COLORS` in `build_site.py` and rebuild.

## Shareable Links
Append `?role=<Speaker>&scene=<scene-id>` to the URL to open directly to a character and scene.
