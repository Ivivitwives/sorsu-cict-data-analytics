import pandas as pd
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)
from core.data_manager import DatasetState
from ui.scroll_table import PageScrollTable


class ImportView(QFrame):
    def __init__(self, dataset: DatasetState, on_dataset_loaded):
        super().__init__()
        self.setObjectName("Card")
        self.dataset = dataset
        self.on_dataset_loaded = on_dataset_loaded
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        top = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("Step 01 — Data Import & Inspection")
        title.setObjectName("PageTitle")
        hint = QLabel("Upload a .csv dataset via the file picker to inspect columns, types, missing values, and rows.")
        hint.setObjectName("Muted")
        title_box.addWidget(title)
        title_box.addWidget(hint)
        top.addLayout(title_box)
        top.addStretch()

        self.upload_btn = QPushButton("Upload CSV File...")
        self.upload_btn.setObjectName("PrimaryActionButton")
        self.upload_btn.setProperty("active", "true")
        self.upload_btn.clicked.connect(self.choose_csv)
        top.addWidget(self.upload_btn)
        layout.addLayout(top)

        self.status_lbl = QLabel("No file uploaded yet. Click 'Upload CSV File...' to begin.")
        self.status_lbl.setObjectName("Muted")
        layout.addWidget(self.status_lbl)

        stats_row = QHBoxLayout()
        stats_row.setSpacing(10)
        self.rows_card, self.rows_value = self._build_stat_card("TOTAL ROWS", "—", "StatValue")
        self.cols_card, self.cols_value = self._build_stat_card("COLUMNS", "—", "StatValuePrimary")
        self.missing_card, self.missing_value = self._build_stat_card("MISSING CELLS", "—", "StatValueWarning")
        self.dupes_card, self.dupes_value = self._build_stat_card("DUPLICATE ROWS", "—", "StatValueTeal")
        stats_row.addWidget(self.rows_card)
        stats_row.addWidget(self.cols_card)
        stats_row.addWidget(self.missing_card)
        stats_row.addWidget(self.dupes_card)
        layout.addLayout(stats_row)

        self.summary_table = PageScrollTable(0, 5)
        self.summary_table.setObjectName("ImportSummaryTable")
        self.summary_table.setHorizontalHeaderLabels(
            ["Column", "Inferred Type", "Missing", "Missing %", "Unique Values"]
        )
        self.summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self._configure_page_table(self.summary_table)
        self._make_table_transparent(self.summary_table)
        layout.addWidget(self.summary_table)

        preview_lbl = QLabel("Data Preview (First 50 Rows)")
        preview_lbl.setStyleSheet("font-weight: 600;")
        layout.addWidget(preview_lbl)

        self.preview_table = PageScrollTable(0, 0)
        self.preview_table.setObjectName("ImportPreviewTable")
        self._configure_page_table(self.preview_table)
        self.preview_table.horizontalHeader().setStretchLastSection(True)
        self._make_table_transparent(self.preview_table)
        layout.addWidget(self.preview_table, stretch=1)

    @staticmethod
    def _configure_page_table(table: QTableWidget) -> None:
        table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        table.verticalHeader().setDefaultSectionSize(32)

    @staticmethod
    def _make_table_transparent(table: QTableWidget) -> None:
        table.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        table.viewport().setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        table.setAutoFillBackground(False)
        table.viewport().setAutoFillBackground(False)

    def apply_table_theme(self, dark: bool) -> None:
        if dark:
            surface = "rgba(15, 23, 42, 204)"
            header_surface = "rgba(30, 41, 59, 204)"
            text = "#f1f5f9"
            header_text = "#f1f5f9"
            grid = "rgba(148, 163, 184, 75)"
            selection = "rgba(56, 189, 248, 204)"
            selection_text = "#ffffff"
        else:
            surface = "rgba(255, 255, 255, 204)"
            header_surface = "rgba(226, 232, 240, 204)"
            text = "#0f172a"
            header_text = "#334155"
            grid = "rgba(148, 163, 184, 90)"
            selection = "rgba(2, 132, 199, 204)"
            selection_text = "#0f172a"

        table_style = (
            "QTableWidget {"
            "background: transparent; alternate-background-color: transparent;"
            f"color: {text}; selection-background-color: {selection};"
            f"selection-color: {selection_text}; gridline-color: {grid};"
            "border: 1px solid rgba(148, 163, 184, 150); border-radius: 8px;"
            "}"
            "QTableWidget::item { "
            f"background: {surface}; "
            f"color: {text}; padding: 5px; }}"
            "QTableWidget::item:selected {"
            f"background: {selection}; color: {selection_text};"
            "}"
            "QHeaderView::section {"
            f"background: {header_surface}; color: {header_text};"
            f"gridline-color: {grid}; border: none; padding: 7px; font-weight: 700;"
            "}"
        )
        for table in (self.summary_table, self.preview_table):
            table.setStyleSheet(table_style)
            table.viewport().setStyleSheet("background: transparent;")

    def _build_stat_card(self, label_text: str, value_text: str, value_object: str) -> tuple[QFrame, QLabel]:
        card = QFrame()
        card.setObjectName("StatCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(14, 10, 14, 10)
        card_layout.setSpacing(3)
        label = QLabel(label_text)
        label.setObjectName("StatLabel")
        value = QLabel(value_text)
        value.setObjectName(value_object)
        card_layout.addWidget(label)
        card_layout.addWidget(value)
        return card, value

    def choose_csv(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select CSV Dataset",
            "",
            "CSV Files (*.csv);;All Files (*)",
        )
        if not file_path:
            return

        if not self.dataset.load_csv(file_path):
            self.status_lbl.setStyleSheet("color: #dc2626; font-weight: 600;")
            self.status_lbl.setText(f"Import failed: {self.dataset.error}")
            return

        self.refresh_from_state()
        self.on_dataset_loaded()

    def refresh_from_state(self) -> None:
        df = self.dataset.df
        if df is None:
            return
        total_missing = int(df.isna().sum().sum())
        self.status_lbl.setStyleSheet("color: #0284c7; font-weight: 600;")
        self.status_lbl.setText(f"Loaded: {self.dataset.file_path.name}")
        duplicate_count = int(df.duplicated().sum())
        self.rows_value.setText(f"{len(df):,}")
        self.cols_value.setText(f"{len(df.columns):,}")
        self.missing_value.setText(f"{total_missing:,}")
        self.dupes_value.setText(f"{duplicate_count:,}")

        rows = self.dataset.summary_rows
        self.summary_table.setRowCount(len(rows))
        for r_idx, info in enumerate(rows):
            vals = [
                info["column"],
                info["inferred"],
                str(info["missing"]),
                info["missing_pct"],
                str(info["unique"]),
            ]
            for c_idx, val in enumerate(vals):
                self.summary_table.setItem(r_idx, c_idx, QTableWidgetItem(val))
        self._resize_table_to_rows(self.summary_table)

        preview_df = df.head(50)
        self.preview_table.clear()
        self.preview_table.setRowCount(len(preview_df))
        self.preview_table.setColumnCount(len(preview_df.columns))
        self.preview_table.setHorizontalHeaderLabels([str(c) for c in preview_df.columns])

        for r_idx in range(len(preview_df)):
            for c_idx, col in enumerate(preview_df.columns):
                val = preview_df.iloc[r_idx, c_idx]
                text = "" if pd.isna(val) else str(val)
                self.preview_table.setItem(r_idx, c_idx, QTableWidgetItem(text))
        self._resize_table_to_rows(self.preview_table)

    @staticmethod
    def _resize_table_to_rows(table: QTableWidget) -> None:
        row_height = table.verticalHeader().defaultSectionSize()
        header_height = table.horizontalHeader().height()
        table.setFixedHeight(header_height + row_height * table.rowCount() + 2 * table.frameWidth())