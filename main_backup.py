import sys
import csv
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QTableWidgetItem,
    QDialog,
    QVBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QCheckBox,
)
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QTimer, QObject, QEvent

from core.scanner import scan_photos
from core.filename_parser import extract_structure_id


UI_FILE = Path("VT Transfer Tool interface.ui")
LOG_DIR = Path("logs")
LOG_DIR.mkdir(exist_ok=True)

upload_state = {
    "running": False,
    "paused": False,
    "stopped": False,
    "row": 0,
    "uploaded": 0,
    "failed": 0,
    "total": 0,
}


def load_window():
    ui_file = QFile(str(UI_FILE))
    ui_file.open(QFile.ReadOnly)
    loader = QUiLoader()
    window = loader.load(ui_file)
    ui_file.close()
    return window


def log_message(window, message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    text = f"[{timestamp}] {message}"

    if hasattr(window, "logTextBox"):
        window.logTextBox.appendPlainText(text)
    elif hasattr(window, "tableWidget"):
        window.tableWidget.appendPlainText(text)

    log_file = LOG_DIR / f"{datetime.now().strftime('%Y-%m-%d')}.log"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(text + "\n")


def load_folder(window, folder):
    folder = str(folder)

    window.folderPathEdit.setText(folder)
    log_message(window, f"Selected folder: {folder}")

    photos = scan_photos(folder)

    window.photosFoundLabel.setText(f"Photos Found: {len(photos)}")
    window.structuresLabel.setText("Structures: 0")
    window.uploadedLabel.setText("Uploaded: 0")
    window.failedLabel.setText("Failed: 0")
    window.remainingLabel.setText(f"Remaining: {len(photos)}")
    window.progressBar.setValue(0)

    window.uploadTable.setRowCount(0)
    window.uploadTable.setColumnCount(5)
    window.uploadTable.setHorizontalHeaderLabels(
        ["Structure", "Photo", "Size KB", "Status", "Path"]
    )

    structures = set()

    for photo in photos:
        structure_id = extract_structure_id(photo.name)

        if structure_id:
            structures.add(structure_id)

        size_kb = round(photo.stat().st_size / 1024, 1)

        row = window.uploadTable.rowCount()
        window.uploadTable.insertRow(row)

        window.uploadTable.setItem(row, 0, QTableWidgetItem(structure_id or "Not Found"))
        window.uploadTable.setItem(row, 1, QTableWidgetItem(photo.name))
        window.uploadTable.setItem(row, 2, QTableWidgetItem(str(size_kb)))
        window.uploadTable.setItem(row, 3, QTableWidgetItem("Ready" if structure_id else "Missing ID"))
        window.uploadTable.setItem(row, 4, QTableWidgetItem(str(photo)))

    window.structuresLabel.setText(f"Structures: {len(structures)}")
    log_message(window, f"Found {len(photos)} photos.")
    log_message(window, f"Found {len(structures)} unique structure IDs.")


def browse_folder(window):
    folder = QFileDialog.getExistingDirectory(window, "Select OciusX Folder")
    if folder:
        load_folder(window, folder)


def start_mock_upload(window):
    total_rows = window.uploadTable.rowCount()

    if total_rows == 0:
        log_message(window, "No photos in queue. Choose a folder first.")
        return

    upload_state.update({
        "running": True,
        "paused": False,
        "stopped": False,
        "row": 0,
        "uploaded": 0,
        "failed": 0,
        "total": total_rows,
    })

    window.progressBar.setValue(0)
    window.uploadedLabel.setText("Uploaded: 0")
    window.failedLabel.setText("Failed: 0")
    window.remainingLabel.setText(f"Remaining: {total_rows}")

    log_message(window, "Starting test upload mode...")
    process_next_upload(window)


def process_next_upload(window):
    if upload_state["stopped"]:
        log_message(window, "Upload stopped.")
        upload_state["running"] = False
        return

    if upload_state["paused"]:
        QTimer.singleShot(300, lambda: process_next_upload(window))
        return

    row = upload_state["row"]
    total_rows = upload_state["total"]

    if row >= total_rows:
        log_message(window, "Test upload complete.")
        window.progressBar.setValue(100)
        upload_state["running"] = False
        return

    status_item = window.uploadTable.item(row, 3)
    structure_item = window.uploadTable.item(row, 0)
    photo_item = window.uploadTable.item(row, 1)

    structure = structure_item.text() if structure_item else "Unknown"
    photo = photo_item.text() if photo_item else "Unknown photo"

    if status_item and status_item.text() == "Missing ID":
        status_item.setText("Failed")
        upload_state["failed"] += 1
        log_message(window, f"Skipped {photo}: missing 6-digit ID.")
    else:
        status_item.setText("Uploaded")
        upload_state["uploaded"] += 1
        log_message(window, f"Uploaded {photo} to structure {structure}.")

    upload_state["row"] += 1

    remaining = total_rows - upload_state["row"]
    progress = int((upload_state["row"] / total_rows) * 100)

    window.uploadedLabel.setText(f"Uploaded: {upload_state['uploaded']}")
    window.failedLabel.setText(f"Failed: {upload_state['failed']}")
    window.remainingLabel.setText(f"Remaining: {remaining}")
    window.progressBar.setValue(progress)

    QTimer.singleShot(1500, lambda: process_next_upload(window))


def pause_upload(window):
    if not upload_state["running"]:
        log_message(window, "No upload currently running.")
        return

    upload_state["paused"] = not upload_state["paused"]
    log_message(window, "Upload paused." if upload_state["paused"] else "Upload resumed.")


def stop_upload(window):
    if not upload_state["running"]:
        log_message(window, "No upload currently running.")
        return

    upload_state["stopped"] = True


def export_csv(window):
    if window.uploadTable.rowCount() == 0:
        log_message(window, "Nothing to export.")
        return

    default_name = f"VT_Upload_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    path, _ = QFileDialog.getSaveFileName(
        window,
        "Save Upload Report",
        default_name,
        "CSV Files (*.csv)"
    )

    if not path:
        return

    headers = []
    for col in range(window.uploadTable.columnCount()):
        headers.append(window.uploadTable.horizontalHeaderItem(col).text())

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)

        for row in range(window.uploadTable.rowCount()):
            row_data = []
            for col in range(window.uploadTable.columnCount()):
                item = window.uploadTable.item(row, col)
                row_data.append(item.text() if item else "")
            writer.writerow(row_data)

    log_message(window, f"Exported report: {path}")


def open_settings(window):
    dialog = QDialog(window)
    dialog.setWindowTitle("Settings")
    dialog.resize(420, 300)

    layout = QVBoxLayout(dialog)

    layout.addWidget(QLabel("Vitruvi Base URL"))
    base_url = QLineEdit()
    base_url.setText("https://gigapower.api.vitruvi.cc")
    layout.addWidget(base_url)

    layout.addWidget(QLabel("JWT Token"))
    token = QLineEdit()
    token.setPlaceholderText("Paste token later...")
    token.setEchoMode(QLineEdit.Password)
    layout.addWidget(token)

    layout.addWidget(QLabel("Retry Count"))
    retries = QSpinBox()
    retries.setValue(3)
    retries.setMinimum(0)
    retries.setMaximum(10)
    layout.addWidget(retries)

    move_uploaded = QCheckBox("Move uploaded photos after success")
    move_uploaded.setChecked(False)
    layout.addWidget(move_uploaded)

    export_button = QPushButton("Export Current Queue to CSV")
    export_button.clicked.connect(lambda: export_csv(window))
    layout.addWidget(export_button)

    close_button = QPushButton("Close")
    close_button.clicked.connect(dialog.close)
    layout.addWidget(close_button)

    dialog.exec()


class DropHandler(QObject):
    def __init__(self, window):
        super().__init__()
        self.window = window

    def eventFilter(self, obj, event):
        if event.type() == QEvent.DragEnter:
            if event.mimeData().hasUrls():
                event.acceptProposedAction()
                log_message(self.window, "Folder drag detected. Drop to load.")
                return True

        if event.type() == QEvent.Drop:
            urls = event.mimeData().urls()

            if urls:
                dropped_path = Path(urls[0].toLocalFile())

                if dropped_path.is_dir():
                    load_folder(self.window, dropped_path)
                    event.acceptProposedAction()
                    return True

                log_message(self.window, "Dropped item is not a folder.")

            return True

        return False


def main():
    app = QApplication(sys.argv)

    style_path = Path("styles") / "dark.qss"
    if style_path.exists():
        app.setStyleSheet(style_path.read_text())

    window = load_window()

    drop_handler = DropHandler(window)
    window.setAcceptDrops(True)
    window.installEventFilter(drop_handler)
    window._drop_handler = drop_handler

    window.browseButton.clicked.connect(lambda: browse_folder(window))
    window.startUploadButton.clicked.connect(lambda: start_mock_upload(window))
    window.pauseButton.clicked.connect(lambda: pause_upload(window))
    window.stopButton.clicked.connect(lambda: stop_upload(window))
    window.settingsButton.clicked.connect(lambda: open_settings(window))

    log_message(window, "Ready. Browse for a folder or drag and drop one into the window.")

    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()