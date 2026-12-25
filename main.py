import json
import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QUrl, QUrlQuery, QSettings, QEvent
from PySide6.QtGui import QGuiApplication, QIcon
from PySide6.QtNetwork import (
    QNetworkAccessManager,
    QNetworkRequest,
    QNetworkReply,
)
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QPlainTextEdit,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)


# --------------------------------------------------
# UYGULAMA AYARLARI
# --------------------------------------------------

MAX_CHUNK_BYTES = 900

LANGUAGES = {
    "en": "İngilizce",
    "ru": "Rusça",
    "tr": "Türkçe",
    "de": "Almanca",
    "fr": "Fransızca",
    "es": "İspanyolca",
    "it": "İtalyanca",
    "pt": "Portekizce",
    "nl": "Felemenkçe",
    "pl": "Lehçe",
    "uk": "Ukraynaca",
    "ar": "Arapça",
    "ja": "Japonca",
    "ko": "Korece",
    "zh": "Çince",
    "hi": "Hintçe",
    "el": "Yunanca",
    "sv": "İsveççe",
    "fi": "Fince",
    "da": "Danca",
    "no": "Norveççe",
    "cs": "Çekçe",
    "ro": "Romence",
    "hu": "Macarca",
    "fa": "Farsça",
    "he": "İbranice",
    "th": "Tayca",
    "vi": "Vietnamca",
    "id": "Endonezce",
    "ms": "Malayca",
    "bn": "Bengalce",
    "ur": "Urduca",
}


DARK_THEME = """
QWidget {
    background-color: #151922;
    color: #e5eaf2;
    font-family: "Noto Sans";
    font-size: 10pt;
}
QMainWindow { background-color: #151922; }
QLabel { background: transparent; color: #e5eaf2; }
QLabel#title {
    font-size: 23px;
    font-weight: 700;
    color: #ffffff;
}
QLabel#sectionLabel {
    font-size: 11pt;
    font-weight: 600;
    color: #cbd5e1;
}
QLabel#languageInfo { color: #8fb8f5; font-size: 9pt; }
QLabel#statusLabel { color: #94a3b8; font-size: 9pt; }
QPlainTextEdit {
    background-color: #1d2430;
    color: #e5eaf2;
    border: 1px solid #354154;
    border-radius: 9px;
    padding: 10px;
    selection-background-color: #3b82f6;
    selection-color: #ffffff;
}
QPlainTextEdit:focus { border: 1px solid #608fe0; }
QPlainTextEdit:read-only { background-color: #1a202b; }
QPushButton {
    background-color: #293448;
    color: #e5eaf2;
    border: 1px solid #3a465c;
    border-radius: 8px;
    padding: 9px 15px;
    font-weight: 600;
}
QPushButton:hover { background-color: #35445d; border-color: #607da8; }
QPushButton:pressed { background-color: #202a3a; }
QPushButton:disabled {
    background-color: #252c38;
    color: #778294;
    border-color: #303a49;
}
QPushButton#translateButton {
    background-color: #356acb;
    color: #ffffff;
    border: 1px solid #477ee0;
}
QPushButton#translateButton:hover { background-color: #477ee0; }
QPushButton#directionButton {
    background-color: #273a50;
    color: #9fc5ff;
    border: 1px solid #3b5879;
}
QPushButton#cancelButton {
    background-color: #512b35;
    color: #ffb7c2;
    border: 1px solid #78404c;
}
QCheckBox {
    spacing: 7px;
    color: #cbd5e1;
    background: transparent;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 4px;
    border: 1px solid #59677c;
    background-color: #1d2430;
}
QCheckBox::indicator:checked {
    background-color: #477ee0;
    border-color: #6195ee;
}
QProgressBar {
    background-color: #252e3d;
    border: none;
    border-radius: 3px;
    max-height: 6px;
    text-align: center;
}
QProgressBar::chunk { background-color: #4c86e8; border-radius: 3px; }
QScrollBar:vertical {
    background-color: #1a202b;
    width: 9px;
    margin: 2px;
}
QScrollBar::handle:vertical {
    background-color: #46536a;
    border-radius: 4px;
    min-height: 25px;
}
QScrollBar::handle:vertical:hover { background-color: #61738e; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip {
    background-color: #293448;
    color: #ffffff;
    border: 1px solid #52617a;
    padding: 5px;
}
QWidget#customTitleBar {
    background-color: #1b2330;
    border-bottom: 1px solid #354154;
}
QLabel#customTitle {
    color: #f1f5f9;
    font-size: 10pt;
    font-weight: 700;
}
QPushButton#titleButton {
    background: transparent;
    border: none;
    border-radius: 5px;
    padding: 3px;
    min-width: 34px;
    max-width: 34px;
    min-height: 28px;
    max-height: 28px;
    font-size: 14pt;
}
QPushButton#titleButton:hover { background-color: #35445d; }
QPushButton#closeTitleButton:hover { background-color: #b83d50; color: white; }
"""


# --------------------------------------------------
# NIRI'YE ÖZEL BAŞLIK ÇUBUĞU
# --------------------------------------------------

class AppTitleBar(QWidget):
    """Niri'de sistem başlık çubuğunun yerine kullanılan basit başlık."""

    def __init__(self, main_window, show_minimize=False):
        super().__init__(main_window)
        self.main_window = main_window
        self.setObjectName("customTitleBar")
        self.setFixedHeight(42)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 5, 8, 5)
        layout.setSpacing(5)

        title = QLabel("Çeviri")
        title.setObjectName("customTitle")
        title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        layout.addWidget(title)
        layout.addStretch()

        self.minimize_button = QPushButton("−")
        self.minimize_button.setObjectName("titleButton")
        self.minimize_button.setToolTip("Küçült")
        self.minimize_button.clicked.connect(main_window.showMinimized)
        self.minimize_button.setVisible(show_minimize)
        layout.addWidget(self.minimize_button)

        self.maximize_button = QPushButton("□")
        self.maximize_button.setObjectName("titleButton")
        self.maximize_button.setToolTip("Büyüt / normale döndür")
        self.maximize_button.clicked.connect(main_window.toggle_maximize)
        layout.addWidget(self.maximize_button)

        self.close_button = QPushButton("×")
        self.close_button.setObjectName("closeTitleButton")
        self.close_button.setProperty("class", "titleButton")
        self.close_button.setToolTip("Kapat")
        self.close_button.clicked.connect(main_window.close)
        layout.addWidget(self.close_button)

        self.update_maximize_button()

    def update_maximize_button(self):
        if self.main_window.isMaximized():
            self.maximize_button.setText("❐")
            self.maximize_button.setToolTip("Normale döndür")
        else:
            self.maximize_button.setText("□")
            self.maximize_button.setToolTip("Büyüt")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            handle = self.main_window.windowHandle()
            if handle is not None:
                handle.startSystemMove()
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.main_window.toggle_maximize()
        super().mouseDoubleClickEvent(event)


# --------------------------------------------------
# UZUN METNİ PARÇALARA AYIRMA
# --------------------------------------------------

def split_text(text, max_bytes=MAX_CHUNK_BYTES):
    """Metni UTF-8 karakterlerini bozmadan parçalara ayırır."""
    chunks = []
    separators = []
    start = 0

    while start < len(text):
        end = start
        byte_count = 0

        while end < len(text):
            char_size = len(text[end].encode("utf-8"))
            if byte_count + char_size > max_bytes and end > start:
                break
            byte_count += char_size
            end += 1
            if byte_count >= max_bytes:
                break

        if end >= len(text):
            chunks.append(text[start:end])
            break

        min_break = start + max(1, (end - start) // 2)
        break_at = None

        for pos in range(end - 1, min_break - 1, -1):
            if text[pos] in "\r\n":
                break_at = pos
                break

        if break_at is None:
            for pos in range(end - 1, min_break - 1, -1):
                if text[pos].isspace():
                    break_at = pos
                    break

        if break_at is not None:
            separator_end = break_at
            while separator_end < len(text) and text[separator_end].isspace():
                separator_end += 1
            chunks.append(text[start:break_at])
            separators.append(text[break_at:separator_end])
            start = separator_end
        else:
            chunks.append(text[start:end])
            separators.append("")
            start = end

    return chunks, separators


# --------------------------------------------------
# ANA UYGULAMA PENCERESİ
# --------------------------------------------------

class TranslatorWindow(QMainWindow):
    def __init__(self, is_niri=False):
        super().__init__()

        self.is_niri = is_niri
        self.settings = QSettings()

        self.setWindowTitle("Çeviri")
        self.setMinimumSize(440, 580)
        self.resize(560, 760)
        self.setWindowModality(Qt.WindowModality.NonModal)

        if self.is_niri:
            self.setWindowFlags(
                Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint
            )

        self.network_manager = QNetworkAccessManager(self)
        self.current_reply = None

        self.target_language = "tr"
        self.detected_language = "bilinmiyor"
        self.is_translating = False

        self.chunks = []
        self.separators = []
        self.translated_parts = []

        self.create_ui()
        self.load_settings()

    # ----------------------------------------------
    # ARAYÜZ
    # ----------------------------------------------

    def create_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(20, 14, 20, 20)
        layout.setSpacing(12)

        # Yalnızca Niri'de uygulamanın kendi başlık çubuğunu göster.
        if self.is_niri:
            self.title_bar = AppTitleBar(self, show_minimize=False)
            layout.addWidget(self.title_bar)
        else:
            self.title_bar = None

        header = QHBoxLayout()
        title = QLabel("Çeviri")
        title.setObjectName("title")
        title.setVisible(not self.is_niri)
        header.addWidget(title)
        header.addStretch()

        self.direction_button = QPushButton("EN → TR")
        self.direction_button.setObjectName("directionButton")
        self.direction_button.setCheckable(True)
        self.direction_button.toggled.connect(self.change_direction)
        header.addWidget(self.direction_button)

        self.topmost_checkbox = QCheckBox("Üstte tut")
        self.topmost_checkbox.toggled.connect(self.set_always_on_top)
        header.addWidget(self.topmost_checkbox)
        layout.addLayout(header)

        source_label = QLabel("Çevrilecek metin")
        source_label.setObjectName("sectionLabel")
        layout.addWidget(source_label)

        self.source_input = QPlainTextEdit()
        self.source_input.setPlaceholderText(
            "Metin yazın veya başka bir yerden yapıştırın..."
        )
        layout.addWidget(self.source_input, 2)

        source_buttons = QHBoxLayout()
        source_buttons.setSpacing(8)

        self.paste_button = QPushButton("Panodan al")
        self.paste_button.clicked.connect(self.paste_text)

        self.clear_button = QPushButton("Temizle")
        self.clear_button.clicked.connect(self.clear_text)

        self.translate_button = QPushButton("Çevir")
        self.translate_button.setObjectName("translateButton")
        self.translate_button.clicked.connect(self.translate_text)

        self.cancel_button = QPushButton("İptal")
        self.cancel_button.setObjectName("cancelButton")
        self.cancel_button.clicked.connect(self.cancel_translation)
        self.cancel_button.hide()

        source_buttons.addWidget(self.paste_button)
        source_buttons.addWidget(self.clear_button)
        source_buttons.addWidget(self.translate_button)
        source_buttons.addWidget(self.cancel_button)
        layout.addLayout(source_buttons)

        result_header = QHBoxLayout()
        result_label = QLabel("Çeviri sonucu")
        result_label.setObjectName("sectionLabel")
        result_header.addWidget(result_label)
        result_header.addStretch()

        self.language_info_label = QLabel("Otomatik algılama → Türkçe")
        self.language_info_label.setObjectName("languageInfo")
        result_header.addWidget(self.language_info_label)
        layout.addLayout(result_header)

        self.result_output = QPlainTextEdit()
        self.result_output.setReadOnly(True)
        self.result_output.setPlaceholderText(
            "Çeviri sonucu burada görünecek..."
        )
        layout.addWidget(self.result_output, 3)

        self.copy_button = QPushButton("Sonucu kopyala")
        self.copy_button.setEnabled(False)
        self.copy_button.clicked.connect(self.copy_result)
        layout.addWidget(self.copy_button)

        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Hazır")
        self.status_label.setObjectName("statusLabel")
        layout.addWidget(self.status_label)

    # ----------------------------------------------
    # PENCERE KONTROLLERİ
    # ----------------------------------------------

    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

        if self.title_bar is not None:
            self.title_bar.update_maximize_button()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.WindowStateChange:
            if self.title_bar is not None:
                self.title_bar.update_maximize_button()

    # ----------------------------------------------
    # AYARLAR
    # ----------------------------------------------

    def load_settings(self):
        geometry = self.settings.value("window/geometry")
        if geometry:
            self.restoreGeometry(geometry)

        language = self.settings.value(
            "translation/target_language", "tr"
        )
        if language not in ("tr", "en"):
            language = "tr"

        self.target_language = language
        self.direction_button.blockSignals(True)
        self.direction_button.setChecked(language == "en")
        self.direction_button.setText(
            "TR → EN" if language == "en" else "EN → TR"
        )
        self.direction_button.blockSignals(False)

        always_on_top = self.settings.value(
            "window/always_on_top", False, type=bool
        )
        self.topmost_checkbox.blockSignals(True)
        self.topmost_checkbox.setChecked(always_on_top)
        self.topmost_checkbox.blockSignals(False)

        self.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint, always_on_top
        )
        self.update_language_info()

    def closeEvent(self, event):
        self.settings.setValue("window/geometry", self.saveGeometry())
        self.settings.setValue(
            "window/always_on_top",
            self.topmost_checkbox.isChecked()
        )
        self.settings.setValue(
            "translation/target_language", self.target_language
        )
        self.settings.sync()
        super().closeEvent(event)

    # ----------------------------------------------
    # ARAYÜZ YARDIMCILARI
    # ----------------------------------------------

    def update_language_info(self):
        target_name = LANGUAGES.get(
            self.target_language, self.target_language
        )
        if self.detected_language == "bilinmiyor":
            source_name = "Otomatik algılama"
        else:
            source_name = LANGUAGES.get(
                self.detected_language, self.detected_language
            )
        self.language_info_label.setText(
            f"{source_name} → {target_name}"
        )

    def update_controls(self):
        busy = self.is_translating
        self.translate_button.setEnabled(not busy)
        self.paste_button.setEnabled(not busy)
        self.clear_button.setEnabled(not busy)
        self.direction_button.setEnabled(not busy)
        self.source_input.setReadOnly(busy)
        self.cancel_button.setVisible(busy)
        self.copy_button.setEnabled(
            bool(self.result_output.toPlainText())
        )

    def change_direction(self, checked):
        self.target_language = "en" if checked else "tr"
        self.direction_button.setText(
            "TR → EN" if checked else "EN → TR"
        )
        self.detected_language = "bilinmiyor"
        self.result_output.clear()
        self.progress_bar.hide()
        self.update_language_info()
        self.status_label.setText("Çeviri yönü değiştirildi.")
        self.update_controls()

    def set_always_on_top(self, enabled):
        self.setWindowFlag(
            Qt.WindowType.WindowStaysOnTopHint, enabled
        )
        self.show()

    def paste_text(self):
        clipboard_text = QGuiApplication.clipboard().text()
        if clipboard_text:
            self.source_input.setPlainText(clipboard_text)
            self.status_label.setText("Metin panodan alındı.")
        else:
            self.status_label.setText("Pano boş.")

    def clear_text(self):
        if self.is_translating:
            return
        self.source_input.clear()
        self.result_output.clear()
        self.detected_language = "bilinmiyor"
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        self.update_language_info()
        self.update_controls()
        self.status_label.setText("Alanlar temizlendi.")

    def copy_result(self):
        text = self.result_output.toPlainText()
        if text:
            QGuiApplication.clipboard().setText(text)
            self.status_label.setText("Sonuç panoya kopyalandı.")

    # ----------------------------------------------
    # GOOGLE TRANSLATE
    # ----------------------------------------------

    def translate_text(self):
        if self.is_translating:
            return

        text = self.source_input.toPlainText().strip()
        if not text:
            self.status_label.setText("Lütfen önce metin girin.")
            return

        self.chunks, self.separators = split_text(text)
        self.translated_parts = []
        self.detected_language = "bilinmiyor"
        self.result_output.clear()

        total = len(self.chunks)
        self.progress_bar.setRange(0, total)
        self.progress_bar.setValue(0)
        self.progress_bar.show()

        self.is_translating = True
        self.update_language_info()
        self.update_controls()
        self.status_label.setText(
            f"Çeviri başlıyor. Toplam {total} parça."
        )
        self.translate_next_chunk()

    def translate_next_chunk(self):
        index = len(self.translated_parts)
        if index >= len(self.chunks):
            self.is_translating = False
            source_name = LANGUAGES.get(
                self.detected_language, self.detected_language
            )
            target_name = LANGUAGES.get(
                self.target_language, self.target_language
            )
            self.status_label.setText(
                f"Çeviri tamamlandı. {len(self.chunks)} parça işlendi. "
                f"{source_name} → {target_name}"
            )
            self.progress_bar.setValue(len(self.chunks))
            self.update_controls()
            return

        chunk = self.chunks[index]
        url = QUrl(
            "https://translate.googleapis.com/translate_a/single"
        )
        query = QUrlQuery()
        query.addQueryItem("client", "dict-chrome-ex")
        query.addQueryItem("sl", "auto")
        query.addQueryItem("tl", self.target_language)
        query.addQueryItem("dt", "t")
        query.addQueryItem("q", chunk)
        url.setQuery(query)

        request = QNetworkRequest(url)
        request.setRawHeader(b"User-Agent", b"Mozilla/5.0")
        request.setTransferTimeout(30000)

        reply = self.network_manager.get(request)
        self.current_reply = reply
        reply.finished.connect(
            lambda r=reply, i=index:
                self.handle_translation_reply(r, i)
        )

        percentage = int(
            len(self.translated_parts) / len(self.chunks) * 100
        )
        self.status_label.setText(
            f"Çevriliyor... {index + 1}/{len(self.chunks)} (%{percentage})"
        )

    def handle_translation_reply(self, reply, index):
        if self.current_reply is reply:
            self.current_reply = None

        if not self.is_translating:
            reply.deleteLater()
            return

        if reply.error() != QNetworkReply.NetworkError.NoError:
            error_message = reply.errorString()
            status_code = reply.attribute(
                QNetworkRequest.Attribute.HttpStatusCodeAttribute
            )
            reply.deleteLater()
            if status_code:
                message = f"HTTP {status_code}: {error_message}"
            else:
                message = f"Bağlantı hatası: {error_message}"
            self.translation_failed(message)
            return

        status_code = reply.attribute(
            QNetworkRequest.Attribute.HttpStatusCodeAttribute
        )
        if status_code != 200:
            reply.deleteLater()
            self.translation_failed(
                f"Google Translate HTTP hatası: {status_code}"
            )
            return

        try:
            response_body = bytes(reply.readAll()).decode("utf-8")
            data = json.loads(response_body)
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            reply.deleteLater()
            self.translation_failed(f"Yanıt okunamadı: {error}")
            return

        reply.deleteLater()

        try:
            segments = data[0]
            translated_text = "".join(
                segment[0]
                for segment in segments
                if isinstance(segment, list)
                and segment
                and isinstance(segment[0], str)
            )
            if index == 0 and len(data) > 2:
                self.detected_language = str(
                    data[2] or "bilinmiyor"
                )
        except (IndexError, TypeError, KeyError):
            self.translation_failed(
                "Google geçerli bir çeviri sonucu döndürmedi."
            )
            return

        if not translated_text:
            self.translation_failed("Çeviri sonucu boş döndü.")
            return

        self.translated_parts.append(translated_text)
        completed = len(self.translated_parts)
        total = len(self.chunks)
        self.progress_bar.setValue(completed)
        percentage = int(completed / total * 100)
        self.result_output.setPlainText(self.assemble_result())
        self.update_language_info()
        self.update_controls()
        self.status_label.setText(
            f"Çevriliyor... {completed}/{total} (%{percentage})"
        )
        self.translate_next_chunk()

    def assemble_result(self):
        output = []
        for index, part in enumerate(self.translated_parts):
            output.append(part)
            if index < len(self.separators):
                output.append(self.separators[index])
        return "".join(output)

    def translation_failed(self, message):
        self.is_translating = False
        self.status_label.setText(message)
        self.update_controls()

    def cancel_translation(self):
        if not self.is_translating:
            return

        self.is_translating = False
        reply = self.current_reply
        self.current_reply = None
        if reply is not None:
            reply.abort()

        completed = len(self.translated_parts)
        total = len(self.chunks)
        self.status_label.setText(
            f"Çeviri iptal edildi. {completed}/{total} parça tamamlandı. "
            "Kısmi sonuç korundu."
        )
        self.update_controls()


# --------------------------------------------------
# UYGULAMA BAŞLANGICI
# --------------------------------------------------

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setOrganizationName("Ozgur")
    app.setApplicationName("Ceviri")
    app.setApplicationDisplayName("Çeviri")
    app.setDesktopFileName("ceviri")
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_THEME)

    app_dir = Path(__file__).resolve().parent
    icon_path = app_dir / "assets" / "ceviri_logo.svg"
    if icon_path.is_file():
        app_icon = QIcon(str(icon_path))
        app.setWindowIcon(app_icon)
    else:
        app_icon = QIcon()

    desktop_name = os.environ.get("XDG_CURRENT_DESKTOP", "").lower()
    is_niri = bool(os.environ.get("NIRI_SOCKET")) or "niri" in desktop_name

    window = TranslatorWindow(is_niri=is_niri)
    if not app_icon.isNull():
        window.setWindowIcon(app_icon)
    window.show()

    sys.exit(app.exec())
