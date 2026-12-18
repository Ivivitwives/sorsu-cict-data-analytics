from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)
from core.preprocessing import PrepState


class PrepareView(QFrame):
    def __init__(self, prep_state: PrepState, on_prep_updated):
        super().__init__()
        self.setObjectName("PrepareViewCard")
        self.prep = prep_state
        self.on_prep_updated = on_prep_updated
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title = QLabel("Step 02 — Data Preparation & Feature Engineering")
        title.setObjectName("PageTitle")
        subtitle = QLabel(
            "Clean and engineer features transparently. For supervised tasks, train/test splitting and scaling/encoding "
            "are fitted inside the pipeline after splitting so test data never leaks into training."
        )
        subtitle.setObjectName("Muted")
        subtitle.setWordWrap(True)
        layout.addWidget(title)
        layout.addWidget(subtitle)

        body = QHBoxLayout()
        body.setSpacing(12)

        # Left column selector
        left = QVBoxLayout()
        left.addWidget(QLabel("Target Columns for Cleaning:"))
        self.col_list = QListWidget()
        self.col_list.setObjectName("TargetColumnList")
        self.col_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        left.addWidget(self.col_list)

        reset_btn = QPushButton("Reset to Raw Uploaded CSV")
        reset_btn.clicked.connect(self.reset_data)
        left.addWidget(reset_btn)
        body.addLayout(left, stretch=1)

        # Right actions + audit log
        right = QVBoxLayout()
        right.setSpacing(8)

        dup_row = QHBoxLayout()
        self.dup_btn = QPushButton("Remove Duplicate Rows")
        self.dup_btn.clicked.connect(self.do_remove_duplicates)
        dup_row.addWidget(self.dup_btn)
        dup_row.addStretch()
        right.addLayout(dup_row)

        miss_row = QHBoxLayout()
        self.miss_combo = QComboBox()
        self.miss_combo.addItems([
            "Drop rows with missing in selected columns",
            "Leave missing values for supervised training pipeline",
        ])
        self.miss_btn = QPushButton("Apply Missing-Value Step")
        self.miss_btn.clicked.connect(self.do_missing)
        miss_row.addWidget(self.miss_combo, stretch=1)
        miss_row.addWidget(self.miss_btn)
        right.addLayout(miss_row)

        fe_box = QFrame()
        fe_box.setObjectName("FeatureEngineeringCard")
        fe_layout = QVBoxLayout(fe_box)
        fe_layout.addWidget(QLabel("Feature Engineering (Documented)"))

        self.fe_method = QComboBox()
        self.fe_method.addItems([
            "Extract Date Component (Year / Month / DayOfWeek)",
            "Derived Numeric Ratio (A / B, safe zero)",
            "Log1p Transform (Non-negative Numeric)",
        ])
        self.fe_method.currentTextChanged.connect(self._sync_fe_inputs)
        fe_layout.addWidget(self.fe_method)

        fe_cols = QHBoxLayout()
        self.fe_col_a = QComboBox()
        self.fe_col_b = QComboBox()
        self.fe_name = QLineEdit()
        self.fe_name.setPlaceholderText("Optional new feature name...")
        self.fe_btn = QPushButton("Create Feature")
        self.fe_btn.setObjectName("PrimaryActionButton")
        self.fe_btn.setProperty("active", "true")
        self.fe_btn.clicked.connect(self.do_feature_engineering)
        fe_cols.addWidget(QLabel("Col A:"))
        fe_cols.addWidget(self.fe_col_a)
        fe_cols.addWidget(QLabel("Col B:"))
        fe_cols.addWidget(self.fe_col_b)
        fe_cols.addWidget(self.fe_name)
        fe_cols.addWidget(self.fe_btn)
        fe_layout.addLayout(fe_cols)
        right.addWidget(fe_box)

        right.addWidget(QLabel("Preprocessing & Feature Audit Log:"))
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        right.addWidget(self.log_box, stretch=1)

        body.addLayout(right, stretch=2)
        layout.addLayout(body, stretch=1)
        self._sync_fe_inputs(self.fe_method.currentText())

    def apply_theme(self, dark: bool) -> None:
        if dark:
            page_surface = "rgba(15, 23, 42, 242)"
            feature_surface = "rgba(17, 24, 39, 204)"
            control_surface = "#0f172a"
            button_surface = "#1e293b"
            button_hover = "#29384b"
            button_pressed = "#334155"
            text = "#f1f5f9"
            muted = "#cbd5e1"
            border = "#3a4a60"
            selection = "#1e5a78"
            selection_text = "#ffffff"
        else:
            page_surface = "rgba(255, 255, 255, 242)"
            feature_surface = "rgba(255, 255, 255, 204)"
            control_surface = "#ffffff"
            button_surface = "#f1f5f9"
            button_hover = "#e8f0f6"
            button_pressed = "#dbe8f0"
            text = "#0f172a"
            muted = "#475569"
            border = "#cbd5e1"
            selection = "#dff2fc"
            selection_text = "#0f172a"

        self.setStyleSheet(
            "QFrame#PrepareViewCard {"
            f"background-color: {page_surface}; color: {text};"
            f"border: 1px solid {border}; border-radius: 14px;"
            "}"
            "QFrame#FeatureEngineeringCard {"
            f"background-color: {feature_surface};"
            f"border: 1px solid {border}; border-radius: 14px;"
            "}"
            "QListWidget, QTextEdit, QComboBox, QLineEdit {"
            f"background-color: {control_surface}; color: {text};"
            f"selection-background-color: {selection};"
            f"selection-color: {selection_text};"
            f"border: 1px solid {border}; border-radius: 8px; padding: 5px 7px;"
            "}"
            "QListWidget#TargetColumnList { background-color: transparent; }"
            "QListWidget#TargetColumnList::item { background-color: transparent; }"
            "QListWidget#TargetColumnList::item:selected {"
            f"background-color: {selection}; color: {selection_text};"
            "}"
            "QListWidget::item { padding: 4px 2px; }"
            "QPushButton {"
            f"background-color: {button_surface}; color: {text};"
            f"border: 1px solid {border}; border-radius: 8px;"
            "padding: 7px 12px; font-weight: 600;"
            "}"
            f"QPushButton:hover {{ background-color: {button_hover}; }}"
            f"QPushButton:pressed {{ background-color: {button_pressed}; }}"
            f"QLabel {{ color: {text}; }}"
            f"QLabel#Muted {{ color: {muted}; }}"
        )

    def _sync_fe_inputs(self, method: str) -> None:
        self.fe_col_b.setEnabled(method == "Derived Numeric Ratio (A / B, safe zero)")

    def refresh_columns(self) -> None:
        df = self.prep.working_df
        self.col_list.clear()
        self.fe_col_a.clear()
        self.fe_col_b.clear()
        if df is None:
            self.log_box.setPlainText("Upload a CSV in Step 01 first.")
            return
        cols = [str(c) for c in df.columns]
        for c in cols:
            item = QListWidgetItem(c)
            self.col_list.addItem(item)
        self.fe_col_a.addItems(cols)
        self.fe_col_b.addItems(cols)
        self._render_log()

    def _selected_cols(self) -> list[str]:
        return [item.text() for item in self.col_list.selectedItems()]

    def do_remove_duplicates(self) -> None:
        self.prep.remove_duplicates()
        self._render_log()
        self.on_prep_updated()

    def do_missing(self) -> None:
        cols = self._selected_cols()
        msg = self.prep.handle_missing_values(self.miss_combo.currentText(), cols)
        if self.prep.working_df is not None and not cols:
            self.prep.audit_log.append(msg)
        self._render_log()
        self.on_prep_updated()

    def do_feature_engineering(self) -> None:
        ok, msg = self.prep.add_engineered_feature(
            method=self.fe_method.currentText(),
            col_a=self.fe_col_a.currentText(),
            col_b=self.fe_col_b.currentText(),
            new_name=self.fe_name.text(),
        )
        if not ok:
            self.prep.audit_log.append(f"[Skipped] {msg}")
        self._render_log()
        if ok:
            self.fe_name.clear()
            self.refresh_columns()
            self.on_prep_updated()

    def reset_data(self) -> None:
        self.on_prep_updated(reset_raw=True)

    def _render_log(self) -> None:
        self.log_box.setPlainText("\n".join(f"• {entry}" for entry in self.prep.audit_log))