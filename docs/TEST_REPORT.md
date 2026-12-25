# Windows 11 x64
Sticky update passed 13 cases. Native Windows Qt test clicked Miu, verified editor focus and 342 × 310 geometry, resized the pet to 168 px and saved to a temporary SQLite inbox via Ctrl+Enter. Both hotkeys registered.

Run python -m unittest -v in the environment with QT_QPA_PLATFORM=offscreen. Coverage includes window construction, theme changes, composer interaction, source search, SQLite initial schema and uncommitted transaction rollback, restarts, replayed timer ticks, CSV formulas, media ZIP round trip and invalid names/hashes. bench_voice.ps1 separately exercised the model. See recorded gate outcomes in PROJECT_STATE.json.
No verified physical mic, external app insertion, live tray, screen reader, pairing, Android or non-Windows sessions. Reopening after uncommitted close does not simulate power loss.
Phase 10 local run passed 10 tests plus the source smoke test. The first frozen build failed at QtCore import due to an incompatible ICU from the ambient PATH. Moving that library out of the generated bundle allowed the same smoke test to pass. Windows build script now limits DLL discovery.
Clean Windows package and extracted ZIP passed offscreen --smoke. release/check.py verified SHA256 sums, ZIP integrity and 259 MSI file sizes. No actual installer execution.
Headless Chrome passed release/web_test.py at 375 and 1366 pixels. Verified plain-text note rendering, screenshot switch and availability navigation. Inspected both hero renders.
Sticky update passed staging and fresh ZIP extraction smoke tests. The older 0.1.0 MSI and setup remain the previous interface. The new portable build digest is in sticky-sha256.txt.

Voice checklist update passed 16 tests including draft preservation, repeated transcription, completion, negation, task separation, timing and non-task input. Synthetic English audio was processed through local Whisper and the UI. No live microphone test.
Packaged Windows --smoke --voice-test passed with site/sample.wav, cached Whisper base and FFmpeg. The app detected a task containing report. The three-task example used a separate synthetic sentence.
