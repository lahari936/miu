import json
import shutil
import sys
import tempfile
from pathlib import Path

from PySide6 import QtCore as C
from PySide6 import QtMultimedia as M
from PySide6 import QtWidgets as W

import native
from spoken_tasks import save_transcript


class Voice:
    def __init__(self, h, button, row):
        self.h = h
        self.busy = False
        self.recording = False
        self.target = 0
        self.loaded = ""
        self.job = None
        self.mode = W.QComboBox()
        self.mode.addItems(["Voice note", "Spoken thought", "Dictate"])
        self.rec = button("● Record", self.toggle)
        self.cancel = button("Cancel", self.abort)
        self.level = W.QProgressBar()
        self.level.setRange(0, 100)
        self.level.setFormat("Mic off")
        row(h.inbox, self.mode, self.rec, self.level, self.cancel)
        self.lang = W.QComboBox()
        self.lang.addItems(["Auto", "English", "Hindi", "Telugu"])
        self.model = W.QComboBox()
        self.model.addItems(["base", "tiny", "small", "medium"])
        self.mic = W.QComboBox()
        self.mic.addItem("Default microphone")
        self.devices = M.QMediaDevices.audioInputs()
        for dev in self.devices:
            self.mic.addItem(dev.description())
        self.prompt = W.QLineEdit()
        self.prompt.setPlaceholderText("Vocabulary, names and acronyms")
        self.runtime = W.QLineEdit()
        self.runtime.setPlaceholderText(
            "Absolute Python executable with openai-whisper"
        )
        for k, w in [("python", self.runtime), ("prompt", self.prompt)]:
            w.setText(str(h.cfg.value(k, "")))
            w.textChanged.connect(lambda v, key=k: h.cfg.setValue(key, v))
        for k, b in [("model", self.model), ("lang", self.lang)]:
            b.setCurrentIndex(int(str(h.cfg.value(k, 0))))
            b.currentIndexChanged.connect(lambda i, key=k: h.cfg.setValue(key, i))
        h.settings.addWidget(
            W.QLabel("Offline speech    •    Ctrl + Alt + D toggles dictation")
        )
        h.settings.addWidget(self.runtime)
        h.settings.addWidget(self.mic)
        h.settings.addWidget(self.prompt)
        row(
            h.settings,
            self.lang,
            self.model,
            button("Download / warm", lambda: self.launch(True)),
            button("Transcribe selected", self.retry),
        )
        self.proc = C.QProcess(h)
        self.proc.readyReadStandardOutput.connect(self.read)
        self.proc.finished.connect(self.ended)
        self.proc.errorOccurred.connect(self.failed)
        self.idle = C.QTimer(h)
        self.idle.setSingleShot(True)
        self.idle.timeout.connect(self.proc.closeWriteChannel)
        self.clock = C.QTimer(h)
        self.clock.timeout.connect(self.meter)
        self.session = M.QMediaCaptureSession(h)
        self.recorder = M.QMediaRecorder(h)
        self.session.setRecorder(self.recorder)
        self.recorder.recorderStateChanged.connect(self.changed)
        self.recorder.errorOccurred.connect(self.failure)
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "Voice.wav"
        app = C.QCoreApplication.instance()
        if app:
            app.aboutToQuit.connect(self.abort)

    def notice(self, s):
        self.h.box.info.setText(s)
        self.h.tray.setToolTip(s)
        if hasattr(self.h, "note"):
            self.h.note.voice_state(s)
        if not self.h.isVisible() and not self.h.note.isVisible():
            self.h.tray.showMessage("Miu", s)

    def meter(self):
        self.level.setValue(int(self.recorder.duration() / 3000))
        self.level.setFormat(f"REC  {self.recorder.duration() / 1000:.1f} s")
        if self.recorder.duration() >= 300000:
            self.toggle()

    def toggle(self, dikt=False):
        if self.recording:
            self.recorder.stop()
            return
        if self.busy:
            return
        self.action = 2 if dikt else self.mode.currentIndex()
        if self.action == 2 and not dikt:
            self.notice("Use Ctrl + Alt + D in the destination window")
            return
        self.target = native.foreground() if self.action == 2 else 0
        dev = (
            self.devices[self.mic.currentIndex() - 1]
            if self.mic.currentIndex() > 0
            else M.QMediaDevices.defaultAudioInput()
        )
        if dev.isNull():
            self.notice("No microphone available")
            return
        self.path.unlink(missing_ok=True)
        self.input = M.QAudioInput(dev)
        self.session.setAudioInput(self.input)
        self.recorder.setMediaFormat(M.QMediaFormat(M.QMediaFormat.FileFormat.Wave))
        self.recorder.setOutputLocation(C.QUrl.fromLocalFile(str(self.path)))
        self.recording = True
        self.rec.setText("■ Stop")
        self.h.pet.pose("recording")
        self.notice("Recording • Ctrl + Alt + D stops")
        self.clock.start(100)
        self.recorder.record()

    def failure(self, *args):
        self.abort()
        self.notice("Recording failed. Check microphone permission.")

    def changed(self, state):
        if state != M.QMediaRecorder.RecorderState.StoppedState:
            return
        self.session.setAudioInput(None)  # type: ignore[arg-type]  # Qt accepts null to detach
        self.clock.stop()
        self.level.setFormat("Mic off")
        self.level.reset()
        self.rec.setText("● Record")
        if not self.recording:
            return
        self.recording = False
        if not self.path.exists():
            self.failure()
            return
        self.source = self.path
        self.item = None
        if self.action == 0:
            self.item = self.h.box.add("", self.path, "Voice")
        self.launch()

    def retry(self):
        it = self.h.box.list.currentItem()
        if (
            it
            and it.data(256)["kind"] == "Voice"
            and it.data(256)["digest"]
            and not self.busy
            and not self.recording
        ):
            r = it.data(256)
            self.item = r["id"]
            self.source = self.h.box.store.media / r["digest"]
            self.action = 0
            self.launch()
        else:
            self.notice("Select a voice note in Inbox first")

    def launch(self, download=False):
        if self.busy or self.recording:
            return
        self.idle.stop()
        self.busy = True
        self.h.pet.pose("thinking")
        self.job = (
            None
            if download
            else dict(
                path=str(self.source),
                language=["", "en", "hi", "te"][self.lang.currentIndex()],
                prompt=self.prompt.text(),
            )
        )
        model = self.model.currentText()
        if self.proc.state() == C.QProcess.ProcessState.Running:
            if model == self.loaded:
                self.submit()
                return
            self.busy = False
            self.proc.kill()
            self.proc.waitForFinished(2000)
            self.busy = True
        self.loaded = model
        self.notice("Loading " + model + " …")
        exe = self.runtime.text() or (
            str(Path(sys.base_prefix) / "python.exe")
            if sys.platform == "win32" and not getattr(sys, "frozen", False)
            else shutil.which("python3" if sys.platform != "win32" else "python") or ""
        )
        if not Path(exe).is_absolute():
            self.failed()
            return
        self.proc.start(
            exe,
            [
                "-E",
                "-P",
                str(Path(__file__).with_name("speech.py")),
                model,
                "download" if download else "offline",
            ],
        )

    def submit(self):
        if self.job:
            self.notice("Transcribing locally …")
            self.proc.write((json.dumps(self.job) + "\n").encode())
        else:
            self.done("Model ready")

    def read(self):
        while self.proc.canReadLine():
            data = json.loads(bytes(self.proc.readLine().data()))
            if "ready" in data:
                self.submit()
                continue
            text = data.get("text", "")
            if not text:
                self.done("No transcript. Check FFmpeg and audio.")
                continue
            if self.action in (0, 1):
                self.accept_transcript(text)
                continue
            elif self.action == 2:
                if not native.insert(self.target, text):
                    self.h.capture()
                    self.h.note.editor.insertPlainText(text)
                    self.done("Focus changed. Review transcript in composer.")
                    continue
            self.done("Transcribed locally")

    def accept_transcript(self, text):
        if self.action == 1:
            self.item = self.h.box.add(text, kind="Note")
        count = save_transcript(self.h.box.store, self.item, text)
        self.h.box.refresh()
        self.h.planner.refresh()
        self.h.note.refresh_tasks()
        if self.h.note.pages.currentIndex() == 1:
            self.h.note.reload()
        self.done(
            f"Added {count} task" + ("s" if count != 1 else "")
            if count
            else "Transcript saved in Recent"
        )

    def done(self, text):
        self.busy = False
        self.h.pet.pose("idle")
        self.notice(text)
        self.idle.start(180000)
        self.path.unlink(missing_ok=True)

    def ended(self, *args):
        if self.busy:
            self.failed()

    def failed(self, *args):
        self.done("Set Python with Whisper and download model in Settings")
        self.h.pet.pose("error")

    def abort(self):
        self.recording = False
        self.busy = False
        self.recorder.stop()
        self.session.setAudioInput(None)  # type: ignore[arg-type]  # Qt accepts null to detach
        self.proc.kill()
        self.proc.waitForFinished(1500)
        self.done("Stopped")
