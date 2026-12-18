from pathlib import Path
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)


FALLBACK_MANUAL = """# SorSU - CICT Desktop Data Analytics Manual

## 1. Installation & Launch
1. Create and activate a Python virtual environment, then install dependencies:
   `pip install -r requirements.txt`
2. Place approved logo files in `assets/`. `.png`, `.jfif`, `.jpg`, and `.jpeg` formats are supported.
3. Run `python app.py`. Toggle **Light** (default) or **Dark** mode from the top-right button.

## 2. Dataset Format & Upload (Step 01)
- Upload `.csv` files using **Upload CSV File...**.
- Inspect row/column counts, inferred types (`Numeric`, `Datetime`, `Categorical / Text`), missing-value counts/percentages, unique counts, and a 50-row preview.
- Empty, non-CSV, or malformed files display an error message instead of crashing.

## 3. Data Preparation & Feature Engineering (Step 02)
- Remove duplicate rows, handle missing values on selected columns, or engineer features (date components, safe ratios, or `log1p` transforms) with an audit log of affected counts.
- Supervised workflows split into train and test sets **before** fitting imputers, scalers, or encoders so test data never leaks into training.

## 4. Exploration & Modeling (Steps 03–06)
- **Step 03 Explore:** View histograms, category bar charts, and scatter plots with titles, axis labels, legends, and plain-language summaries.
- **Step 04 Regression:** Predict a numeric target; inspect MAE, R², and the Actual vs. Predicted plot.
- **Step 05 Classification:** Predict a categorical target; inspect accuracy, confusion matrix, and small-class or split warnings.
- **Step 06 Clustering:** Group rows without a target label using K-Means; inspect cluster counts, silhouette score (when defined), and 2D/PCA cluster plots.

## 5. Limitations & Common Errors
- Identifier/ID columns and target columns are blocked from inappropriate predictor roles.
- Results reflect patterns in the uploaded dataset and do not prove causation; use caution with small sample sizes or class imbalance.
"""


class ManualView(QFrame):
    def __init__(self, manual_path: Path):
        super().__init__()
        self.setObjectName("Card")
        self.manual_path = manual_path
        self._raw_markdown = ""
        self._build_ui()
        self.load_manual()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        top = QHBoxLayout()
        title_box = QVBoxLayout()
        title = QLabel("In-App Help & User Manual")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Installation/launch, CSV format, workflows, output interpretation, and common errors.")
        subtitle.setObjectName("Muted")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        top.addLayout(title_box)
        top.addStretch()

        self.reload_btn = QPushButton("Reload Manual")
        self.reload_btn.clicked.connect(self.load_manual)
        top.addWidget(self.reload_btn)
        layout.addLayout(top)

        search_row = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filter manual sections by keyword (e.g., leakage, CSV, confusion matrix, seed)...")
        self.search_input.textChanged.connect(self._apply_filter)

        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.search_input.clear)

        search_row.addWidget(self.search_input, stretch=1)
        search_row.addWidget(clear_btn)
        layout.addLayout(search_row)

        self.viewer = QTextEdit()
        self.viewer.setObjectName("ManualViewer")
        self.viewer.setReadOnly(True)
        layout.addWidget(self.viewer, stretch=1)

    def apply_theme(self, dark: bool) -> None:
        if dark:
            text = "#f1f5f9"
            surface = "rgba(15, 23, 42, 204)"
            border = "#3a4a60"
            selection = "#1e5a78"
            link = "#7dd3fc"
        else:
            text = "#0f172a"
            surface = "rgba(255, 255, 255, 204)"
            border = "#cbd5e1"
            selection = "#dff2fc"
            link = "#0369a1"
        self.viewer.setStyleSheet(
            "QTextEdit {"
            f"background-color: {surface}; color: {text};"
            f"selection-background-color: {selection};"
            "selection-color: #ffffff;"
            f"border: 1px solid {border}; border-radius: 8px; padding: 5px 7px;"
            "}"
        )
        self.viewer.document().setDefaultStyleSheet(
            f"body, p, li, blockquote, h1, h2, h3, h4, th, td {{ color: {text}; }}"
            f"a {{ color: {link}; }}"
        )
        self._apply_filter(self.search_input.text())

    def load_manual(self) -> None:
        if self.manual_path.exists():
            try:
                self._raw_markdown = self.manual_path.read_text(encoding="utf-8")
            except Exception as exc:
                self._raw_markdown = f"{FALLBACK_MANUAL}\n\n*(Note: Could not read {self.manual_path.name}: {exc})*"
        else:
            self._raw_markdown = FALLBACK_MANUAL
        self._apply_filter(self.search_input.text())

    def _apply_filter(self, query: str) -> None:
        text = query.strip().lower()
        if not text:
            self.viewer.setMarkdown(self._raw_markdown)
            return

        sections = self._raw_markdown.split("\n## ")
        matched: list[str] = []
        for idx, sec in enumerate(sections):
            full_sec = sec if idx == 0 else f"## {sec}"
            if text in full_sec.lower():
                matched.append(full_sec)

        if matched:
            self.viewer.setMarkdown("\n\n".join(matched))
        else:
            self.viewer.setMarkdown(f"### No matching manual sections for `{query.strip()}`\n\nClick **Clear** to view the full guide.")