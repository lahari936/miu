from pathlib import Path

from PySide6 import QtCore as C
from PySide6 import QtGui as G
from PySide6 import QtWidgets as W

themes = {
    "Strawberry Milk": ("#fff6f5", "#f9dce2", "#963451"),
    "Lavender Dream": ("#f9f6ff", "#e8dffc", "#6547a1"),
    "Matcha Garden": ("#f5faf2", "#daeeda", "#30654b"),
    "Vanilla Cream": ("#fffaf0", "#fbe7bf", "#8b4b25"),
    "Midnight Bloom": ("#241f30", "#543755", "#ffc2d9"),
}


class Style:
    def __init__(self, h, button, row):
        self.h = h
        head = W.QWidget()
        header = W.QHBoxLayout(head)
        header.setContentsMargins(10, 0, 10, 4)
        logo = W.QLabel()
        logo.setPixmap(G.QIcon(str(Path(__file__).with_name("bunny.svg"))).pixmap(46))
        header.addWidget(logo)
        title = W.QLabel("Miu")
        title.setObjectName("brand")
        header.addWidget(title)
        header.addSpacing(8)
        header.addWidget(W.QLabel("Your little second brain"))
        header.addStretch()
        header.addWidget(button("Compact", h.hide))
        header.addWidget(button("Quit", W.QApplication.quit))
        h.layout().insertWidget(0, head)
        h.tabs.tabBar().moveTab(1, h.tabs.count() - 1)
        self.theme = W.QComboBox()
        self.theme.addItems(list(themes))
        self.theme.setCurrentText(str(h.cfg.value("theme", "Strawberry Milk")))
        self.size = W.QSpinBox()
        self.size.setRange(52, 256)
        self.size.setAccessibleName("Pet size in pixels")
        self.size.setValue(int(str(h.cfg.value("size", 128))))
        self.size.setSuffix(" px")
        self.opacity = W.QSpinBox()
        self.opacity.setRange(35, 100)
        self.opacity.setValue(int(str(h.cfg.value("opacity", 100))))
        self.opacity.setSuffix("% opacity")
        row(
            h.settings,
            self.theme,
            W.QLabel("Pet size"),
            self.size,
            self.opacity,
            button("Accent", self.accent),
            button("Reset color", self.reset),
        )
        h.toggle("Reduce motion", "still", lambda _: None)
        h.toggle("Cocoa bunny", "cocoa", lambda _: C.QTimer.singleShot(0, self.apply))
        h.toggle(
            "Flower accessory", "flower", lambda _: C.QTimer.singleShot(0, self.apply)
        )
        self.theme.currentTextChanged.connect(self.apply)
        self.size.valueChanged.connect(self.apply)
        self.opacity.valueChanged.connect(self.apply)
        for w in h.findChildren(W.QLineEdit):
            if w.placeholderText():
                w.setAccessibleName(w.placeholderText())
        h.box.text.setAccessibleName("New memory")
        h.box.list.setAccessibleName("Saved memories")
        self.apply()

    def reset(self):
        self.h.cfg.remove("accent")
        self.apply()

    def accent(self):
        color = W.QColorDialog.getColor(parent=self.h)
        if color.isValid():
            self.h.cfg.setValue("accent", color.name())
            self.apply()

    def apply(self):
        h = self.h
        name = self.theme.currentText()
        n = self.size.value()
        h.cfg.setValue("theme", name)
        h.cfg.setValue("size", n)
        h.cfg.setValue("opacity", self.opacity.value())
        from sticky import fit

        was = h.pet.size()
        center = h.pet.geometry().center()
        h.pet.anim.stop()
        h.pet.setFixedSize(n, n + 30)
        if was != h.pet.size():
            h.pet.move(
                fit(
                    center - C.QPoint(n // 2, (n + 30) // 2),
                    h.pet.size(),
                    h.pet.screen().availableGeometry(),
                )
            )
            h.cfg.setValue("position", h.pet.pos())
        h.pet.setWindowOpacity(self.opacity.value() / 100)
        h.pet.pose(h.pet.state)
        if (
            hasattr(h, "note")
            and h.note.isVisible()
            and h.note.geometry().intersects(h.pet.geometry())
        ):
            h.note.anchor()
        if hasattr(h, "note"):
            h.note.theme()
        bg, soft, accent = themes[name]
        dark = name == "Midnight Bloom"
        accent = str(h.cfg.value("accent", accent))
        ink = "#fdf0ff" if dark else "#392e3b"
        card = "#332c42" if dark else "#ffffff"
        edge = "#64536c" if dark else "#e9dfe3"
        h.setStyleSheet(f"""
  QWidget {{color:{ink};font:14px 'Segoe UI';background:{bg}}}
  QTabWidget::pane {{border:0}}
  QTabBar::tab {{padding:9px 20px;border-radius:12px;margin:3px;font-weight:600}}
  QTabBar::tab:selected,QPushButton:hover {{background:{soft};color:{accent}}}
  QLineEdit,QPlainTextEdit,QListWidget,QTableWidget,QComboBox,QDateTimeEdit,QTimeEdit,QSpinBox,QPushButton,QProgressBar {{background:{card};border:1px solid {edge};padding:7px;border-radius:10px}}
  QLineEdit:focus,QPlainTextEdit:focus,QPushButton:focus {{border:1px solid {accent}}}
  QPushButton#primary {{background:{accent};color:{card};font-weight:bold;padding:8px 20px}}
  QListWidget {{background:{bg};border:0;padding:0}}
  QListWidget::item {{background:{card};border:1px solid {edge};border-radius:14px;margin:3px;padding:12px}}
  QListWidget::item:selected {{background:{soft};color:{ink};border:1px solid {accent}}}
  QLabel#brand {{font:bold 28px 'Segoe UI';color:{accent}}}
  QProgressBar {{text-align:center}} QProgressBar::chunk {{background:{soft}}}
  """)


def draw(painter, pet, art):
    from PySide6.QtSvg import QSvgRenderer

    data = art.read_bytes()
    if pet.host.cfg.value("cocoa", False, bool):
        data = data.replace(b"#fff9ef", b"#eac39a")
    svg = QSvgRenderer(C.QByteArray(data))
    svg.render(painter, C.QRectF(0, 23, pet.width(), pet.height() - 25))
    if pet.host.cfg.value("flower", False, bool):
        painter.setPen(G.QColor("#b73955"))
        painter.setFont(G.QFont("Segoe UI Symbol", 20))
        painter.drawText(int(pet.width() * 0.67), int(pet.height() * 0.47), "✿")
