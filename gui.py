import sys
from pathlib import Path

from PyQt5 import QtCore, QtWidgets

from detectreplica.db import init_db, session_scope
from detectreplica.service import claim_benefit, generate_duplicate_report, load_citizens


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("DetectReplica")
        self.resize(520, 360)
        init_db()
        self._build_ui()

    def _build_ui(self):
        container = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(container)
        layout.setSpacing(12)

        layout.addWidget(self._build_load_group())
        layout.addWidget(self._build_claim_group())
        layout.addWidget(self._build_report_group())
        layout.addStretch()

        self.setCentralWidget(container)

    def _build_load_group(self):
        box = QtWidgets.QGroupBox("Load citizens")
        layout = QtWidgets.QHBoxLayout(box)
        self.load_path = QtWidgets.QLineEdit()
        self.load_path.setPlaceholderText("Choose voters.csv")
        browse = QtWidgets.QPushButton("Browse")
        browse.clicked.connect(self._choose_csv)
        load_btn = QtWidgets.QPushButton("Load")
        load_btn.clicked.connect(self._load_csv)
        layout.addWidget(self.load_path)
        layout.addWidget(browse)
        layout.addWidget(load_btn)
        return box

    def _build_claim_group(self):
        box = QtWidgets.QGroupBox("Issue claim")
        form = QtWidgets.QFormLayout(box)
        self.serial_input = QtWidgets.QLineEdit()
        self.serial_input.setPlaceholderText("Serial number")
        self.clerk_input = QtWidgets.QLineEdit()
        self.clerk_input.setPlaceholderText("Optional clerk ID")
        submit = QtWidgets.QPushButton("Submit claim")
        submit.clicked.connect(self._submit_claim)
        form.addRow("Serial:", self.serial_input)
        form.addRow("Clerk ID:", self.clerk_input)
        form.addRow(submit)
        return box

    def _build_report_group(self):
        box = QtWidgets.QGroupBox("Daily duplicate report")
        layout = QtWidgets.QHBoxLayout(box)
        self.date_edit = QtWidgets.QDateEdit(QtCore.QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        run_btn = QtWidgets.QPushButton("Generate CSV")
        run_btn.clicked.connect(self._generate_report)
        layout.addWidget(QtWidgets.QLabel("Date:"))
        layout.addWidget(self.date_edit)
        layout.addStretch()
        layout.addWidget(run_btn)
        return box

    def _choose_csv(self):
        path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Select CSV", "", "CSV files (*.csv);;All files (*.*)"
        )
        if path:
            self.load_path.setText(path)

    def _load_csv(self):
        path_text = self.load_path.text().strip()
        if not path_text:
            QtWidgets.QMessageBox.warning(self, "Missing file", "Please choose a CSV file.")
            return
        csv_path = Path(path_text)
        try:
            with session_scope() as session:
                count = load_citizens(csv_path, session)
            QtWidgets.QMessageBox.information(
                self, "Load complete", f"Loaded {count} citizens from {csv_path.name}."
            )
        except Exception as exc:
            QtWidgets.QMessageBox.critical(self, "Error", str(exc))

    def _submit_claim(self):
        serial = self.serial_input.text().strip()
        if not serial:
            QtWidgets.QMessageBox.warning(self, "Missing serial", "Enter a serial number.")
            return
        clerk_id = self.clerk_input.text().strip() or None
        try:
            with session_scope() as session:
                result = claim_benefit(serial, session, clerk_id=clerk_id)
            QtWidgets.QMessageBox.information(self, "Result", result)
        except Exception as exc:
            QtWidgets.QMessageBox.critical(self, "Error", str(exc))

    def _generate_report(self):
        date = self.date_edit.date().toString("yyyy-MM-dd")
        try:
            with session_scope() as session:
                out_path = generate_duplicate_report(date, session)
            QtWidgets.QMessageBox.information(
                self, "Report generated", f"Saved to {out_path}"
            )
        except Exception as exc:
            QtWidgets.QMessageBox.critical(self, "Error", str(exc))


def main():
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
