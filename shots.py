import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"
from pathlib import Path

from PySide6.QtGui import QFont, QFontDatabase

from test_app import UI, app

if __name__ == "__main__":
    for f in ["segoeui", "segoeuib", "seguisym"]:
        QFontDatabase.addApplicationFont("C:/Windows/Fonts/" + f + ".ttf")
    app.setFont(QFont("Segoe UI", 10))
    t = UI()
    t.setUp()
    h = t.h
    h.resize(820, 745)
    h.box.add(
        "Sketch a reading corner with warm light and a little shelf for postcards.",
        meta='{"tags":"Home"}',
    )
    h.box.add(
        "https://docs.python.org/3/library/sqlite3.html", meta='{"tags":"Learning"}'
    )
    h.box.add(
        "Send the internship application before Friday.", meta='{"tags":"Career"}'
    )
    h.box.text.setPlainText("Pick up fresh flowers on the way home")
    h.capture()
    app.processEvents()
    h.note.grab().save("docs/quick-note.png")
    h.note.settings()
    app.processEvents()
    h.note.grab().save("docs/pet-settings.png")
    h.workspace()
    app.processEvents()
    Path("site").mkdir(exist_ok=True)
    for i, n in enumerate(["inbox", "today", "opportunities", "settings"]):
        h.tabs.setCurrentIndex(i)
        app.processEvents()
        h.grab().save("site/" + n + ".png")
    for theme in range(5):
        h.appearance.theme.setCurrentIndex(theme)
        app.processEvents()
    t.tearDown()
