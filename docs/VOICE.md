Run bench_voice.ps1 from PowerShell with system Python, openai-whisper, FFmpeg and base.pt. Synthetic English 8 words correctly returned twice. Model ready 29.532 s including imports, first inference 8.717 s and second 4.111 s (17.094 and 15.078 CPU seconds). No partial output. Does not establish human accuracy. Keep worker warm for three minutes. No comparative claims.
Second run with explicit cached SHA-256 validation under concurrent builds returned the same eight words twice. Import plus model ready 47.663 s, first 13.839 s, warm 6.927 s.

## Voice to tasks
Tap the mic, say “I need to buy milk, call Maya and send the report tomorrow”, then tap stop. When the local worker returns, Miu saves the transcript and shows open tasks below the draft. The list scrolls. Check a task to complete it in Today. Use Recent to edit the task title. An untimed task has no alarm. Try “Remind me tomorrow at 10 AM to apply” to set one.

Voice notes retain the recording, spoken thoughts retain text, and external dictation bypasses task creation. English extraction uses action verbs, first-person intent and reminder patterns. It may miss unusual phrasing or turn an ambiguous phrase into a task. It does not execute actions. Retry keeps previously extracted tasks, including completed ones. Tasks and recordings are separate inbox entries and must be deleted separately.

For an optional integration check, run python main.py --smoke --voice-test from the repository root with local Whisper base and FFmpeg installed. This uses site/sample.wav in an isolated library and never activates the microphone.
