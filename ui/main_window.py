import sys
import csv
import os
import subprocess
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
    QMenu,
    QMessageBox,
    QAbstractItemView,
)
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QTimer, QObject, QEvent, Qt
from PySide6.QtGui import QColor, QBrush, QAction

from core.scanner import scan_photos
from core.filename_parser import extract_structure_id
from core.app_logger import info, warning, error
from core.app_settings import load_settings, save_settings


UI_FILE = Path("VT Transfer Tool interface.ui")


upload_state = {
    "running": False,
    "paused": False,
    "stopped": False,
    "row": 0,
    "uploaded": 0,
    "failed": 0,
    "total": 0,
    "retry_rows": [],
    "started_at": None,
}


def load_window():
    ui_file = QFile(str(UI_FILE))
    ui_file.open(QFile.ReadOnly)
    loader = QUiLoader()
    window = loader.load(ui_file)
    ui_file.close()
    return window


def log_message(window, message, level="INFO"):
    if level == "WARNING":
        text = warning(message)
    elif level == "ERROR":
        text = error(message)
    else:
        text = info(message)

    if hasattr(window, "logTextBox"):
        window.logTextBox.appendPlainText(text)
    elif hasattr(window, "tableWidget"):
        window.tableWidget.appendPlainText(text)


def set_status(window, row, status):
    colors = {
        "Ready": "#2563EB",
        "Uploading": "#F59E0B",
        "Uploaded": "#16A34A",
        "Failed": "#DC2626",
        "Missing ID": "#EA580C",
    }

    item = window.uploadTable.item(row, 3)
    if item is None:
        item = QTableWidgetItem()
        window.uploadTable.setItem(row, 3, item)

    item.setText(status)
    item.setForeground(QBrush(QColor("white")))
    item.setBackground(QBrush(QColor(colors.get(status, "#374151"))))


def get_row_path(window, row):
    item = window.uploadTable.item(row, 4)
    return item.text() if item else ""


def configure_table(window):
    table = window.uploadTable
    table.setSortingEnabled(True)
    table.setColumnHidden(4, True)
    table.resizeColumnsToContents()
    table.setSelectionBehavior(QAbstractItemView.SelectRows)
    table.setContextMenuPolicy(Qt.CustomContextMenu)
    table.customContextMenuRequested.connect(lambda pos: show_table_menu(window, pos))


def load_folder(window, folder):
    folder = str(folder)
    window.folderPathEdit.setText(folder)

    settings = load_settings()
    settings["last_folder"] = folder
    save_settings(settings)

    log_message(window, f"Selected folder: {folder}")

    photos = scan_photos(folder)

    window.photosFoundLabel.setText(f"Photos Found: {len(photos)}")
    window.structuresLabel.setText("Structures: 0")
    window.uploadedLabel.setText("Uploaded: 0")
    window.failedLabel.setText("Failed: 0")
    window.remainingLabel.setText(f"Remaining: {len(photos)}")
    window.progressBar.setValue(0)

    window.uploadTable.setSortingEnabled(False)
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
        window.uploadTable.setItem(row, 3, QTableWidgetItem())
        window.uploadTable.setItem(row, 4, QTableWidgetItem(str(photo)))

        set_status(window, row, "Ready" if structure_id else "Missing ID")

    window.structuresLabel.setText(f"Structures: {len(structures)}")
    configure_table(window)

    log_message(window, f"Found {len(photos)} photos.")
    log_message(window, f"Found {len(structures)} unique structure IDs.")


def browse_folder(window):
    settings = load_settings()
    start_folder = settings.get("last_folder") or ""

    folder = QFileDialog.getExistingDirectory(
        window,
        "Select OciusX Folder",
        start_folder
    )

    if folder:
        load_folder(window, folder)


def start_mock_upload(window):
    total_rows = window.uploadTable.rowCount()

    if total_rows == 0:
        log_message(window, "No photos in queue. Choose a folder first.", "WARNING")
        return

    rows = list(range(total_rows))

    upload_state.update({
        "running": True,
        "paused": False,
        "stopped": False,
        "row": 0,
        "uploaded": 0,
        "failed": 0,
        "total": len(rows),
        "retry_rows": rows,
        "started_at": datetime.now(),
    })

    window.progressBar.setValue(0)
    window.uploadedLabel.setText("Uploaded: 0")
    window.failedLabel.setText("Failed: 0")
    window.remainingLabel.setText(f"Remaining: {len(rows)}")

    log_message(window, "Starting test upload mode...")
    process_next_upload(window)


def retry_failed(window):
    failed_rows = []

    for row in range(window.uploadTable.rowCount()):
        status_item = window.uploadTable.item(row, 3)
        if status_item and status_item.text() == "Failed":
            failed_rows.append(row)

    if not failed_rows:
        log_message(window, "No failed rows to retry.", "WARNING")
        return

    upload_state.update({
        "running": True,
        "paused": False,
        "stopped": False,
        "row": 0,
        "uploaded": 0,
        "failed": 0,
        "total": len(failed_rows),
        "retry_rows": failed_rows,
        "started_at": datetime.now(),
    })

    window.progressBar.setValue(0)
    window.uploadedLabel.setText("Uploaded: 0")
    window.failedLabel.setText("Failed: 0")
    window.remainingLabel.setText(f"Remaining: {len(failed_rows)}")

    log_message(window, f"Retrying {len(failed_rows)} failed row(s)...")
    process_next_upload(window)


def process_next_upload(window):
    if upload_state["stopped"]:
        log_message(window, "Upload stopped.")
        upload_state["running"] = False
        show_session_summary(window)
        return

    if upload_state["paused"]:
        QTimer.singleShot(300, lambda: process_next_upload(window))
        return

    current_index = upload_state["row"]
    total_rows = upload_state["total"]

    if current_index >= total_rows:
        log_message(window, "Upload complete.")
        window.progressBar.setValue(100)
        upload_state["running"] = False
        show_session_summary(window)
        return

    row = upload_state["retry_rows"][current_index]

    status_item = window.uploadTable.item(row, 3)
    structure_item = window.uploadTable.item(row, 0)
    photo_item = window.uploadTable.item(row, 1)

    set_status(window, row, "Uploading")

    structure = structure_item.text() if structure_item else "Unknown"
    photo = photo_item.text() if photo_item else "Unknown photo"

    if structure == "Not Found" or (status_item and status_item.text() == "Missing ID"):
        set_status(window, row, "Failed")
        upload_state["failed"] += 1
        log_message(window, f"Skipped {photo}: missing 6-digit ID.", "WARNING")
    else:
        set_status(window, row, "Uploaded")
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
        log_message(window, "No upload currently running.", "WARNING")
        return

    upload_state["paused"] = not upload_state["paused"]
    log_message(window, "Upload paused." if upload_state["paused"] else "Upload resumed.")


def stop_upload(window):
    if not upload_state["running"]:
        log_message(window, "No upload currently running.", "WARNING")
        return

    upload_state["stopped"] = True


def show_session_summary(window):
    if not upload_state["started_at"]:
        return

    elapsed = datetime.now() - upload_state["started_at"]
    seconds = max(elapsed.total_seconds(), 1)
    processed = upload_state["uploaded"] + upload_state["failed"]
    speed = round(processed / seconds, 2)

    QMessageBox.information(
        window,
        "Session Summary",
        f"Processed: {processed}\n"
        f"Uploaded: {upload_state['uploaded']}\n"
        f"Failed: {upload_state['failed']}\n"
        f"Elapsed: {str(elapsed).split('.')[0]}\n"
        f"Speed: {speed} photos/sec"
    )


def export_csv(window):
    if window.uploadTable.rowCount() == 0:
        log_message(window, "Nothing to export.", "WARNING")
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


def open_photo(window):
    row = window.uploadTable.currentRow()
    if row < 0:
        return

    path = get_row_path(window, row)
    if path and Path(path).exists():
        os.startfile(path)


def open_containing_folder(window):
    row = window.uploadTable.currentRow()
    if row < 0:
        return

    path = get_row_path(window, row)
    if path and Path(path).exists():
        subprocess.Popen(f'explorer /select,"{path}"')


def copy_path(window):
    row = window.uploadTable.currentRow()
    if row < 0:
        return

    path = get_row_path(window, row)
    QApplication.clipboard().setText(path)
    log_message(window, f"Copied path: {path}")


def remove_selected_row(window):
    row = window.uploadTable.currentRow()
    if row < 0:
        return

    photo_item = window.uploadTable.item(row, 1)
    photo = photo_item.text() if photo_item else "selected row"
    window.uploadTable.removeRow(row)
    log_message(window, f"Removed from queue: {photo}")


def show_table_menu(window, pos):
    menu = QMenu(window)

    open_action = QAction("Open Photo", window)
    folder_action = QAction("Open Containing Folder", window)
    copy_action = QAction("Copy Path", window)
    retry_action = QAction("Retry Failed", window)
    remove_action = QAction("Remove Selected Row", window)
    export_action = QAction("Export CSV", window)

    open_action.triggered.connect(lambda: open_photo(window))
    folder_action.triggered.connect(lambda: open_containing_folder(window))
    copy_action.triggered.connect(lambda: copy_path(window))
    retry_action.triggered.connect(lambda: retry_failed(window))
    remove_action.triggered.connect(lambda: remove_selected_row(window))
    export_action.triggered.connect(lambda: export_csv(window))

    menu.addAction(open_action)
    menu.addAction(folder_action)
    menu.addAction(copy_action)
    menu.addSeparator()
    menu.addAction(retry_action)
    menu.addAction(remove_action)
    menu.addSeparator()
    menu.addAction(export_action)

    menu.exec(window.uploadTable.viewport().mapToGlobal(pos))


def open_settings(window):
    settings = load_settings()

    dialog = QDialog(window)
    dialog.setWindowTitle("Settings")
    dialog.resize(420, 360)

    layout = QVBoxLayout(dialog)

    layout.addWidget(QLabel("Vitruvi Base URL"))
    base_url = QLineEdit()
    base_url.setText(settings.get("base_url", ""))
    layout.addWidget(base_url)

    layout.addWidget(QLabel("JWT Token"))
    token = QLineEdit()
    token.setText(settings.get("token", ""))
    token.setPlaceholderText("Paste token later...")
    token.setEchoMode(QLineEdit.Password)
    layout.addWidget(token)

    layout.addWidget(QLabel("Retry Count"))
    retries = QSpinBox()
    retries.setValue(int(settings.get("retry_count", 3)))
    retries.setMinimum(0)
    retries.setMaximum(10)
    layout.addWidget(retries)

    move_uploaded = QCheckBox("Move uploaded photos after success")
    move_uploaded.setChecked(bool(settings.get("move_uploaded", False)))
    layout.addWidget(move_uploaded)

    def save_and_close():
        settings["base_url"] = base_url.text().strip()
        settings["token"] = token.text().strip()
        settings["retry_count"] = retries.value()
        settings["move_uploaded"] = move_uploaded.isChecked()
        save_settings(settings)
        log_message(window, "Settings saved.")
        dialog.close()

    save_button = QPushButton("Save Settings")
    save_button.clicked.connect(save_and_close)
    layout.addWidget(save_button)

    retry_button = QPushButton("Retry Failed Rows")
    retry_button.clicked.connect(lambda: retry_failed(window))
    layout.addWidget(retry_button)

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

                log_message(self.window, "Dropped item is not a folder.", "WARNING")

            return True

        return False


def run_app():
    app = QApplication(sys.argv)

    style_path = Path("styles") / "dark.qss"
    if style_path.exists():
        app.setStyleSheet(style_path.read_text())

    window = load_window()
    configure_table(window)

    drop_handler = DropHandler(window)
    window.setAcceptDrops(True)
    window.installEventFilter(drop_handler)
    window._drop_handler = drop_handler

    window.browseButton.clicked.connect(lambda: browse_folder(window))
    window.startUploadButton.clicked.connect(lambda: start_mock_upload(window))
    window.pauseButton.clicked.connect(lambda: pause_upload(window))
    window.stopButton.clicked.connect(lambda: stop_upload(window))
    window.settingsButton.clicked.connect(lambda: open_settings(window))

    settings = load_settings()
    if settings.get("last_folder"):
        window.folderPathEdit.setText(settings["last_folder"])

    log_message(window, "Ready. Browse for a folder or drag and drop one into the window.")

    window.show()
    sys.exit(app.exec())