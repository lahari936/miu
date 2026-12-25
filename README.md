# Miu · Your little second brain

Everything on your mind, one little companion.

Miu is a local desktop inbox with a draggable bunny. Save a thought, keep an attachment, schedule a reminder or track an application. No account or subscription. The repository is named **miu**. The app is named **Miu**.

**0.1.0 developer preview.** Windows 11 x64 source and packaged offscreen tests passed. This is a development build. No public downloads, signed installers or verified live dictation yet. Android source is experimental. See [test report](docs/TEST_REPORT.md) and [open gaps](BLOCKERS.md).

![The quick note](docs/quick-note.png) ![Resize the bunny in Settings](docs/pet-settings.png)

**Click the desktop bunny to write.** The cursor is ready immediately. Save with Ctrl+Enter, or tuck a new draft away with Esc. Choose the sliders icon for Pet size and Theme. Ctrl+scroll over the bunny also resizes it. [Interaction guide](docs/STICKY.md)

## Run locally

Use 64-bit Python 3.14 on Windows. In PowerShell from this directory run

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

For the local portable build extract the whole ZIP and launch Miu.exe alongside its _internal folder. Verify the original preview against [the recorded hashes](docs/windows-preview-checksums.txt). New builds produce different hashes. Respect Windows security warnings. The MSI and Setup EXE have not undergone clean-machine installation testing.

## Local website demo

From the repository root run `python -m http.server 8765 --bind 127.0.0.1 --directory site` and open [localhost](http://localhost:8765/). The demo is separate from the desktop inbox and clears on refresh.

## First five minutes

1. Click Miu or press Ctrl + Alt + M. Drag the bunny to move it. Right-click for Workspace, focus mode or Quit. Use the tray to restore a hidden bunny.
2. Type a thought and press Ctrl + Enter. Paste images or links, use Attach, or drop a file onto the bunny. Double-click an entry to preview Markdown or supported media. Save file exports an attachment to a location you choose.
3. Press Ctrl + K to open Recent and search. Choose Open workspace for the full inbox. Try “Find the internship link I saved today”. Index trusted PDFs, text files or images explicitly with Index file. OCR needs Tesseract on PATH. Restore in Trash reverses deletion. Storage permanently purges trash and orphaned files.
4. Today schedules a task for a local date. Repeat uses elapsed minutes. Try “Remind me every two hours to drink water” in the composer. Keep Miu running for alerts. Quiet hours defer notifications. Log water manually. Complete ends recurring tasks.
5. Select a link in Inbox and use Opportunities → Add. Use local YYYY-MM-DD HH:MM dates. Double-click to change status. Export CSV respects filters.

### Optional speech

Install FFmpeg and openai-whisper in a trusted separate Python environment. In Settings enter its absolute python.exe path. Select base and choose Download / warm once with network access. The worker uses the local cache thereafter. Voice note stores the audio before transcription. Spoken thought keeps the transcript only. Use voice notes for important recordings. Ctrl + Alt + D toggles experimental Windows dictation. Test in a blank editor. Keep focus stable and avoid sensitive fields. See [voice results](docs/VOICE.md).

### Turn a recording into a checklist

Tap the mic on the sticky note, name a few tasks and tap again to stop. After local transcription, check off tasks directly on the note. They also appear in Today. The original draft stays in place. English task recognition uses common phrases and action verbs. See the [voice guide](docs/VOICE.md).

![Miu checklist created from a synthetic voice note](docs/voice-tasks.png)

### Expanded workspace

![Expanded workspace demo](docs/demo.gif)

### Maintenance

Back up with Settings → Export ZIP. See [privacy](PRIVACY.md) and [troubleshooting](docs/TROUBLESHOOTING.md). Run these checks from an activated development environment

```powershell
$env:QT_QPA_PLATFORM='offscreen'
python -m unittest -v
python main.py --smoke
ruff check .
python benchmark.py
Remove-Item Env:QT_QPA_PLATFORM
```

Use [distribution instructions](docs/DISTRIBUTION.md) to rebuild. Open [site/index.html](site/index.html) locally. No deployment runs on push. See [architecture](docs/ARCHITECTURE.md), [platforms](docs/PLATFORMS.md), [roadmap](ROADMAP.md), [contributing](CONTRIBUTING.md), [security](SECURITY.md), [MIT license](LICENSE) and [notices](NOTICE.md).
