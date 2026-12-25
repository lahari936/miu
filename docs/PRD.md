# PROJECT: MIU — YOUR LITTLE SECOND BRAIN

## 1. Your role and execution mandate

Act as an autonomous senior product engineering team consisting of:

- Principal software architect
- Senior desktop application engineer
- Rust and systems engineer
- AI/ML engineer
- UI/UX designer
- Mobile application engineer
- Security engineer
- QA automation engineer
- DevOps and release engineer
- Open-source maintainer
- Product manager

Your responsibility is to independently research, design, implement, test, optimize, document, package and prepare for public distribution a complete production-grade application called **Miu — Your Little Second Brain**.

This is not a request for a prototype, implementation guide, sample code or architecture document alone.

Build the actual working application.

Use your available terminal, filesystem, browser, coding, testing and deployment tools to execute the project.

## 2. Autonomous execution rules — mandatory

I do not want to supervise development or approve every phase.

Follow these rules throughout the project:

1. Break the project into the phases specified below.
2. Execute one phase at a time in sequential order.
3. Complete the implementation and acceptance tests for the current phase before progressing.
4. Automatically continue to the next phase without requesting my approval.
5. Do not stop after generating documentation, planning or scaffolding.
6. When you encounter errors, investigate the root cause, implement fixes and rerun tests.
7. Make reasonable engineering decisions independently.
8. Research official documentation whenever necessary.
9. Do not repeatedly ask me to choose libraries, frameworks, colors or implementation approaches.
10. Prefer free, open-source and maintainable technologies.
11. Do not leave placeholder features, mock implementations or nonfunctional buttons in completed modules.
12. Do not claim functionality works unless verified.
13. Do not silently remove requirements because they are difficult.
14. If a requirement is impossible in the current environment, document the blocker, implement everything feasible and continue with independent work.
15. Never enter an endless debugging loop. After repeated unsuccessful attempts, investigate an alternative implementation and document the issue.
16. Do not stop merely because a phase has finished.
17. Do not ask me whether to continue.
18. Do not purchase services, use paid APIs, expose secrets or accept financial commitments without my permission.
19. Request human intervention only when credentials, external account authorization, unavoidable permissions or public release approval are required.
20. Do not bypass security controls or tool permissions to achieve autonomy.

Continue working until all feasible phases are completed and the project is ready for public distribution.

## 3. Persistent progress and context recovery

Create the following files immediately:

- AGENTS.md
- TASKS.md
- PROGRESS.md
- DECISIONS.md
- BLOCKERS.md
- CHANGELOG.md
- PROJECT_STATE.json
- docs/PRD.md
- docs/ARCHITECTURE.md

PROJECT_STATE.json must maintain:

- Current phase
- Current task
- Completed tasks
- Pending tasks
- Acceptance criteria
- Test results
- Known bugs
- Blockers
- Last successful commit
- Next executable action

Update these files after every meaningful implementation milestone.

Before context compaction, session termination or approaching usage limits, save the exact current state, outstanding work and next action.

Whenever the project is resumed, automatically read these files, inspect the repository and continue from the last incomplete task.

Never restart the project unnecessarily or repeat completed work.

Use Git throughout development. Create meaningful commits after completed milestones and maintain a recoverable working state.

## 4. Product vision

Product name: Miu

Tagline: Everything on your mind, one little companion.

Miu is a free, open-source, local-first desktop companion that combines:

- WhatsApp self-chat
- Wispr Flow
- Animated desktop pets
- Sticky notes
- Personal knowledge management
- Task management
- Application tracking
- Wellness reminders
- Intelligent personal memory

The application should permanently live on the user's desktop as a small, adorable, interactive character.

Users should be able to instantly capture anything they remember without opening another application.

The central product philosophy is:

**Capture anything within seconds, without interrupting your workflow.**

Miu must be genuinely useful, not merely an animated chatbot or a decorative desktop pet.

## 5. Non-negotiable product requirements

- Free core functionality.
- Open-source codebase.
- No mandatory subscriptions.
- No mandatory account creation.
- No mandatory cloud infrastructure.
- Offline-first operation.
- Privacy-first architecture.
- Windows-first implementation.
- macOS and Linux support.
- Android companion application.
- Original, feminine, cozy and customizable visual identity.
- Lightweight desktop operation.
- Public documentation.
- Downloadable native installers.
- Public product website.
- Extensible architecture for community contributions.

All core functionality must remain available without purchasing any AI API credits.

Optional external integrations must never become mandatory dependencies.

## PHASE 1 — Research and architecture

Research the current market, relevant products and existing open-source repositories.

Investigate:

- Wispr Flow
- Handy
- OpenWhispr
- Poppy
- Shimeji
- VPet
- CopyQ
- Memos
- Raycast
- whisper.cpp
- Parakeet
- Moonshine
- Sherpa ONNX
- Silero VAD
- Relevant desktop overlay frameworks
- Local-first synchronization technologies

Inspect actual source code, official documentation, licenses, architecture, dependencies and platform compatibility.

Identify reusable components rather than rebuilding everything from scratch.

Do not blindly merge repositories or copy incompatible licensed code.

Preferred technology stack:

- Desktop: Tauri 2
- Frontend: React and TypeScript
- Native backend: Rust
- Styling: Tailwind CSS
- Database: SQLite
- Search: SQLite FTS5
- Semantic retrieval: sqlite-vec or justified alternative
- Media storage: local filesystem
- Speech recognition: local inference
- Animations: original sprites, Rive, Lottie or equivalent
- Android: Flutter or a justified alternative
- CI/CD: GitHub Actions
- Website: static React or Astro website
- Hosting: GitHub Pages or Cloudflare Pages

Challenge this stack where evidence supports a better decision.

Create:

- Detailed product requirements
- Competitor analysis
- System architecture
- Database schema
- API and IPC contracts
- Security threat model
- Dependency and license audit
- Performance targets
- Platform compatibility matrix
- Implementation backlog
- Testing strategy
- Distribution strategy

Define measurable acceptance criteria for every major feature.

Once research is complete, automatically proceed to Phase 2.

## PHASE 2 — Native desktop foundation

Initialize the actual desktop application and repository structure.

Implement:

- Transparent frameless mascot window.
- Always-on-top behavior.
- Draggable character.
- Resizable interface.
- Expandable personal workspace.
- Compact and expanded modes.
- System tray integration.
- Start with operating system.
- Global keyboard shortcuts.
- Multi-monitor support.
- DPI-aware rendering.
- Persistent desktop position.
- Click-through behavior where appropriate.
- Focus mode.
- Fullscreen application handling.
- Graceful shutdown and restart.

The mascot must live on the actual desktop, not inside a normal browser tab.

Create an original adorable bunny mascot as the default character.

Implement animation states:

- Idle
- Sleeping
- Listening
- Recording
- Thinking
- Saving
- Celebrating
- Reminding
- Error
- Drag-and-drop interaction

Make the animation system modular so additional characters can be added later.

Avoid unnecessary continuous rendering and background CPU usage.

Implement native platform abstraction rather than scattering OS-specific logic across the application.

Test available desktop functionality, resolve errors and automatically proceed.

## PHASE 3 — Personal multimedia inbox

Build a complete WhatsApp-style personal self-chat.

Users must be able to capture:

- Text notes
- Rich-text notes
- URLs
- Images
- Screenshots
- Videos
- Audio files
- Voice notes
- PDFs
- Documents
- Arbitrary attachments
- Clipboard content

Implement:

- Chronological chat timeline.
- Message-style composer.
- Drag-and-drop onto the mascot.
- Global quick-capture shortcut.
- Paste from clipboard.
- File picker.
- Image preview.
- Video playback.
- Audio playback.
- Optional link previews.
- Editing.
- Deletion and undo.
- Archiving.
- Pinning.
- Favorites.
- Tags and folders.
- Search and filtering.
- Multi-item selection.
- Export and import.

Store structured information in SQLite and media in a managed local filesystem.

Implement database migrations, transactional writes, duplicate detection, crash recovery and safe file handling.

Do not block capture while waiting for AI processing or network requests.

Save the user's content immediately and perform optional enrichment asynchronously.

Provide safe storage cleanup and transparent disk usage management.

Users must retain ownership of their data and be able to export it in documented formats.

Test persistence across application restarts and automatically proceed.

## PHASE 4 — Offline voice engine and universal dictation

Build a serious voice engine inspired by Wispr Flow.

The objective is to achieve highly responsive, accurate and private speech-to-text with minimal interaction.

Research and benchmark suitable local speech recognition models.

Implement three distinct modes:

### Mode A: Universal dictation

The user presses a global shortcut, speaks and the transcribed text is inserted into the currently focused application.

Support common applications including:

- VS Code
- Browsers
- Gmail
- WhatsApp Desktop
- Microsoft Word
- ChatGPT
- Terminals where appropriate
- Other standard text input fields

Use native text insertion where supported, with safe clipboard-based fallback.

### Mode B: Personal capture

The user speaks a thought, idea, task or reminder.

Miu transcribes the speech and saves the appropriate editable item in the personal inbox.

### Mode C: Voice notes

Record and preserve original audio alongside an editable transcript.

Implement:

- Push-to-talk.
- Toggle-to-talk.
- Global shortcuts.
- Streaming partial transcription where supported.
- Voice activity detection.
- Microphone selection.
- Audio waveform.
- Clear recording indicator.
- Automatic punctuation.
- Optional grammar cleanup.
- Custom vocabulary.
- Technical terminology support.
- Multilingual transcription.
- Indian English evaluation.
- Hindi and Telugu evaluation.
- Configurable model downloads.
- Offline model inference.
- Cancellation and error recovery.

Optimize using:

- Model preloading.
- Warm inference.
- Streaming audio processing.
- Quantization where appropriate.
- Asynchronous inference.
- Efficient audio buffering.
- Voice activity detection.
- Adaptive CPU/GPU execution.
- Minimal post-processing.
- Model unloading after configurable inactivity.

Never record microphone audio continuously without explicit user consent.

The microphone must be inactive outside authorized recording modes.

Avoid unnecessary LLM calls for straightforward dictation.

Create reproducible benchmarks measuring:

- Cold-start latency.
- Warm-start latency.
- Time to first partial transcription.
- End-of-speech to final-text latency.
- Word error rate.
- Real-time factor.
- CPU utilization.
- RAM utilization.
- Performance across accents and languages.

Target sub-second finalization for short utterances on suitable hardware.

Compare against Wispr Flow only where legitimate comparative testing is possible.

Do not claim Miu is faster unless measured evidence supports it.

Test and optimize the voice engine before proceeding.

## PHASE 5 — Reminders, tasks and wellness

Build a persistent reminder and task-management engine.

Implement:

- One-time reminders.
- Recurring reminders.
- Task lists.
- Priorities.
- Deadlines.
- Snooze.
- Rescheduling.
- Completion tracking.
- Native desktop notifications.
- Mascot speech bubbles.
- Quiet hours.
- Do-not-disturb mode.
- Pomodoro timer.
- Focus sessions.
- Water intake tracking.
- Configurable hydration reminders.
- Stretching reminders.
- Eye-rest reminders.
- Daily task summaries.
- Weekly progress summaries.

Support natural-language commands such as:

"Remind me tomorrow at 10 AM to apply for the internship."

"Remind me every two hours to drink water."

"Start a 25-minute focus session."

"Show my deadlines for this week."

Resolve dates, times and timezones correctly.

Request confirmation for genuinely ambiguous scheduling commands.

Handle:

- Application restarts.
- System sleep and resume.
- Missed notifications.
- Timezone changes.
- Recurring schedules.
- Duplicate reminders.

All wellness features must be configurable and optional.

Avoid hardcoded medical recommendations.

Test scheduling reliability and automatically proceed.

## PHASE 6 — Intelligent personal memory

Implement a privacy-first personal knowledge retrieval system.

Use hybrid retrieval combining:

- Full-text search.
- Metadata filtering.
- Optional local embeddings.
- Semantic similarity.
- Date and time filtering.
- Content-type filtering.

Support natural-language queries such as:

"Find the internship link I saved last Tuesday."

"Show me the screenshot about AWS certifications."

"What did I say in yesterday's voice note?"

"Find all my research project ideas."

"What are my upcoming deadlines?"

Implement:

- Automatic tagging.
- Content classification.
- Optional OCR.
- Local document text extraction.
- Duplicate detection.
- Related-content suggestions.
- Semantic search.
- Evidence-grounded answers.
- Source references to original saved content.

Never invent information that does not exist in the user's stored data.

Prefer deterministic operations where possible.

Use optional local AI models for advanced reasoning.

Any cloud model integration must be disabled by default and require explicit user consent.

Treat imported documents, webpages and notes as untrusted content.

Prevent prompt injection from executing privileged commands or exposing personal information.

Evaluate retrieval accuracy using reproducible test cases.

Automatically proceed when complete.

## PHASE 7 — Application and opportunity tracker

Build an intelligent opportunity tracker for students and professionals.

Support:

- Internships
- Jobs
- Scholarships
- Research internships
- Hackathons
- Fellowships
- Competitions
- University applications

When users save an opportunity URL, attempt to extract available metadata.

Fields:

- Organization
- Opportunity title
- Application URL
- Location
- Eligibility
- Compensation where available
- Deadline
- Application status
- Saved date
- Applied date
- Follow-up date
- Notes
- Attachments
- Priority

Statuses:

- Saved
- Interested
- Preparing
- Applied
- Interview
- Offer
- Rejected
- Archived

Implement:

- Kanban and list views.
- Upcoming deadline dashboard.
- Follow-up reminders.
- Duplicate detection.
- Search and filtering.
- CSV export.
- Editable extracted information.

Do not invent missing information.

Do not bypass authentication, website restrictions or anti-bot protections.

If metadata extraction fails, preserve the original URL and allow manual editing.

Integrate opportunities with the personal inbox and reminder engine.

Automatically proceed.

## PHASE 8 — Premium design and personalization

Transform Miu into a distinctive, polished consumer product.

The application must not resemble a generic admin dashboard or an AI-generated SaaS template.

Design direction:

- Feminine and cozy.
- Premium but playful.
- Soft pastel colors.
- Rounded interfaces.
- Carefully designed micro-interactions.
- Original mascot artwork.
- Minimal visual clutter.
- High-quality typography.

Create themes:

- Strawberry Milk
- Lavender Dream
- Matcha Garden
- Vanilla Cream
- Midnight Bloom

Implement:

- Customizable mascot.
- Original character packs.
- Optional accessories.
- Animation preferences.
- Adjustable character size.
- Adjustable transparency.
- Desktop placement settings.
- Custom theme colors.
- Compact mode.
- Expanded workspace.
- Reduced-motion mode.
- Dark mode.
- Light mode.
- Beautiful voice recording interface.
- Water tracker.
- Deadline cards.
- Personal inbox.
- Search command palette.
- Keyboard navigation.

Use reusable design tokens and components.

Ensure accessible contrast, screen-reader support and high-DPI compatibility.

Make the character-pack and theme systems extensible for community contributions.

Only use original or appropriately licensed visual assets.

Remove placeholder UI and nonfunctional interactions.

Prioritize usability and performance over unnecessary visual effects.

Automatically proceed.

## PHASE 9 — Cross-platform and mobile ecosystem

Extend the desktop application to:

- Windows x64.
- Windows ARM64 where feasible.
- macOS Apple Silicon.
- macOS Intel.
- Linux supported distributions.

Create platform-specific implementations for:

- Global shortcuts.
- Window transparency.
- Always-on-top behavior.
- Notifications.
- System tray.
- Startup behavior.
- Microphone permissions.
- Text insertion.
- Filesystem access.

Document operating-system restrictions and unsupported capabilities, particularly Wayland limitations and macOS accessibility permissions.

Build an Android companion application.

Android requirements:

- Share to Miu integration.
- Capture links from Instagram, LinkedIn and browsers.
- Capture text, images, videos and files.
- Voice notes.
- Offline personal inbox.
- Search.
- Reminders.
- Application tracker.
- Optional desktop synchronization.

Investigate local-network synchronization and self-hosted synchronization before relying on a hosted service.

Synchronization must support:

- Explicit device pairing.
- Authentication.
- Encryption.
- Offline operation.
- Conflict resolution.
- Incremental updates.
- Attachment synchronization.
- Retry and recovery.
- User-controlled device removal.

The application must remain useful without synchronization.

Never expose an unauthenticated local network service.

Avoid mandatory paid hosting.

Prepare architecture for future iOS support, but do not claim iOS availability until actually implemented and tested.

Build and test available platforms.

Document platforms that cannot be tested in the current environment.

Automatically proceed.

## PHASE 10 — Security, testing and production optimization

Perform a complete production-readiness audit.

Implement and execute:

- Unit tests.
- Integration tests.
- End-to-end tests.
- Database migration tests.
- Crash recovery tests.
- Reminder reliability tests.
- Voice recognition tests.
- File handling tests.
- Import/export tests.
- Synchronization tests.
- Accessibility tests.
- Cross-platform build tests.
- Performance regression tests.

Security review:

- Tauri capability permissions.
- IPC input validation.
- Filesystem restrictions.
- Path traversal prevention.
- Unsafe URL handling.
- Untrusted file processing.
- Dependency vulnerabilities.
- Prompt injection.
- Secret management.
- Microphone privacy.
- Local network security.
- Data deletion.
- Update integrity.
- Synchronization authentication.
- Sensitive data logging.

Benchmark:

- Application startup time.
- Idle CPU usage.
- Idle RAM usage.
- RAM usage with voice models loaded.
- Capture window opening latency.
- Note-saving latency.
- Voice transcription latency.
- Search latency with 10,000 saved items.
- Search latency with 100,000 saved items.
- Large attachment handling.
- Long-running stability.

Suggested performance targets:

- Warm capture window opening: around 100 milliseconds.
- Small text note persistence: around 200 milliseconds.
- Idle CPU: below 1% where achievable.
- Short voice utterance finalization: below one second on suitable hardware.
- No unnecessary background model inference.

These are targets, not guaranteed results.

Measure actual performance and document hardware, operating system, model configuration and test conditions.

Fix critical and high-severity issues.

Create:

- docs/TEST_REPORT.md
- docs/BENCHMARKS.md
- docs/SECURITY_AUDIT.md
- docs/KNOWN_LIMITATIONS.md
- docs/RELEASE_CHECKLIST.md

Do not fabricate successful tests.

Do not hide failing functionality.

If a platform cannot be tested, explicitly mark it as unverified.

Automatically proceed with release preparation.

## PHASE 11 — Packaging and automated releases

Prepare the application for real public distribution.

Configure GitHub Actions using native platform runners.

Build:

Windows:
- MSI installer.
- EXE installer.
- Portable version where feasible.

macOS:
- Apple Silicon DMG.
- Intel DMG or universal binary where feasible.

Linux:
- AppImage.
- DEB package.
- Additional formats where justified.

Android:
- APK.
- Android App Bundle for future Play Store distribution.

Implement:

- Semantic versioning.
- Automated release notes.
- Reproducible build instructions.
- Artifact checksums.
- Software bill of materials.
- Dependency license notices.
- Secure update metadata.
- Update verification.
- User-controlled updates.

Investigate code signing and notarization.

Do not bypass operating-system security protections.

Unsigned builds must be clearly labeled.

If certificates or developer accounts are required, document the exact requirement and continue with all other packaging work.

Create a GitHub Releases workflow with actual downloadable artifacts.

Investigate distribution through:

- WinGet
- Scoop
- Microsoft Store
- Homebrew
- Mac App Store
- Flathub
- F-Droid
- Google Play Store

Prepare relevant manifests, metadata, screenshots and submission descriptions.

Do not pay fees or submit external store listings without approval.

Automatically proceed.

## PHASE 12 — Public product website

Build a premium, responsive public website for Miu.

The website must communicate the actual product and its value clearly.

Required pages and sections:

- Landing page.
- Product introduction.
- Interactive product demonstration.
- Actual application screenshots.
- Feature overview.
- Desktop mascot showcase.
- Voice dictation demonstration.
- Privacy and offline-first explanation.
- Download page.
- Platform-specific installers.
- Installation documentation.
- FAQ.
- Release notes.
- Roadmap.
- Community contribution page.
- Privacy policy.
- Open-source license.
- Security reporting instructions.

Design a distinctive pastel aesthetic consistent with the desktop application.

Create platform-aware download recommendations.

Connect every download button to real, verified release artifacts.

Never use fake download links or claim unbuilt platform support.

Optimize for:

- Mobile responsiveness.
- Accessibility.
- SEO.
- Fast loading.
- Social sharing previews.
- Minimal hosting cost.

Use GitHub Pages or Cloudflare Pages for free static hosting where available.

Prepare deployment workflows.

If deployment authorization is already available and permits the requested action, use it within those permissions. Otherwise prepare the deployment and identify the exact authorization required.

Automatically proceed.

## PHASE 13 — Open-source community and launch preparation

Prepare Miu as a maintainable public open-source project.

Create:

- Professional README.md.
- Product screenshots.
- Demo GIFs.
- Installation instructions.
- Development setup.
- Architecture documentation.
- CONTRIBUTING.md.
- CODE_OF_CONDUCT.md.
- SECURITY.md.
- CHANGELOG.md.
- Issue templates.
- Pull request templates.
- Community roadmap.
- Troubleshooting guide.
- Privacy policy.
- Appropriate open-source license.
- Third-party attribution notices.

Choose a permissive license where dependency and asset compatibility allows it.

Make the repository welcoming to contributors.

Create clearly scoped contribution opportunities for:

- Mascot packs.
- Themes.
- Accessibility.
- Translations.
- Speech recognition.
- Platform integrations.
- Bug fixes.
- Documentation.

Prepare launch materials for:

- GitHub.
- Product Hunt.
- Hacker News Show HN.
- Relevant Reddit communities.
- LinkedIn.
- Instagram.
- AlternativeTo.
- Relevant open-source directories.

Do not publish promotional posts without authorization.

Prepare a short product demonstration script and release announcement.

The launch must accurately represent tested functionality.

## 6. Mandatory quality gate after every phase

Before moving to the next phase:

1. Inspect all changed code.
2. Run formatting and linting.
3. Run type checking.
4. Execute relevant tests.
5. Build the application where feasible.
6. Fix regressions.
7. Check security implications.
8. Update documentation.
9. Update PROJECT_STATE.json.
10. Update TASKS.md and PROGRESS.md.
11. Record unresolved blockers.
12. Create a meaningful Git commit.
13. Verify acceptance criteria.
14. Automatically begin the next phase.

Do not wait for my confirmation.

If a quality gate cannot be executed due to environment restrictions, record that limitation and continue with work that does not depend on an unverified assumption.

## 7. Cost and infrastructure restrictions

The core application must have zero mandatory recurring infrastructure cost.

Prefer:

- Local SQLite.
- Local media storage.
- Local speech models.
- Local AI inference.
- GitHub Actions within available allowances.
- GitHub Releases.
- Free static website hosting.
- Optional self-hosted synchronization.

Do not assume free cloud tiers are unlimited or permanent.

Do not introduce mandatory OpenAI, Anthropic, Google or other paid API dependencies.

Optional integrations must be clearly separated from core functionality.

Never purchase:

- Domains.
- Hosting plans.
- Developer memberships.
- Signing certificates.
- API credits.
- Paid assets.

Ask for permission only if such a purchase becomes necessary.

## 8. Definition of done

The project is not complete merely because the code has been generated.

Completion requires:

- A working native desktop application.
- Functional mascot and desktop overlay.
- Persistent multimedia inbox.
- Working voice recording and transcription.
- Universal dictation on verified supported platforms.
- Reliable reminders.
- Water and wellness tracking.
- Personal search and memory.
- Application tracking.
- Documented platform compatibility.
- Native installer artifacts.
- Public website ready for deployment.
- GitHub release workflow.
- Automated tests.
- Security documentation.
- Performance measurements.
- User documentation.
- Developer documentation.
- Open-source licensing.
- Clear known limitations.

All feasible work must be completed before presenting the final report.

## 9. Final deliverables

At the end of development, provide a concise but comprehensive final report containing:

1. GitHub repository URL, if created.
2. Public website URL, if deployed.
3. Actual download URLs, if published.
4. Installer artifact locations.
5. Completed features.
6. Verified operating systems.
7. Unverified operating systems.
8. Actual benchmark results.
9. Test results.
10. Known bugs and limitations.
11. Security audit findings.
12. Total infrastructure cost.
13. Remaining external authorization requirements.
14. Store distribution readiness.
15. Instructions for running and maintaining the project.
16. Recommended next release.

Distinguish between implemented, tested, packaged, deployed and publicly released functionality.

Never present one as evidence of another.

If public publication requires my approval, complete all preparation first and then request a single consolidated approval covering the specific release and website deployment.

## 10. Begin execution

Start now.

Inspect the current environment and repository.

If no repository exists, initialize the project.

Create the persistent progress files.

Begin Phase 1 research and architecture.

Then execute every subsequent phase in order.

Do not stop at the planning stage.

Do not ask me whether to continue after each phase.

Do not provide me with code snippets that I must manually assemble when you can create and edit the files yourself.

Make independent, evidence-based engineering decisions.

Your objective is to deliver a real, usable, publicly distributable open-source product called Miu.

Continue autonomously until all feasible development, testing, packaging and deployment preparation is complete.