from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QHeaderView,
    QScrollArea,
    QSpinBox,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
from core.modeling import run_regression
from core.preprocessing import PrepState, suitable_target_columns, validate_features_and_target
from ui.scroll_table import ScrollAreaWheelFilter
from ui.styles import add_scatter_glow, is_dark_theme, style_matplotlib_figure


class RegressionFigureCanvas(FigureCanvasQTAgg):
    def sizeHint(self) -> QSize:
        return QSize(0, 320)

    def minimumSizeHint(self) -> QSize:
        return QSize(0, 280)


class RegressionView(QFrame):
    def __init__(self, prep_state: PrepState):
        super().__init__()
        self.setObjectName("Card")
        self.prep = prep_state
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title = QLabel("Step 04 — Regression (Numeric Target)")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Predict a numeric target using a train/test split fitted without data leakage.")
        subtitle.setObjectName("Muted")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        main_row = QHBoxLayout()
        main_row.setSpacing(12)

        cfg = QVBoxLayout()
        cfg.addWidget(QLabel("Numeric Target:"))
        self.target_combo = QComboBox()
        cfg.addWidget(self.target_combo)
        self.target_hint = QLabel("Choose a numeric target with at least two distinct values.")
        self.target_hint.setObjectName("Muted")
        self.target_hint.setWordWrap(True)
        cfg.addWidget(self.target_hint)

        cfg.addWidget(QLabel("Predictor Columns:"))
        self.pred_list = QListWidget()
        self.pred_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        cfg.addWidget(self.pred_list)

        cfg.addWidget(QLabel("Algorithm:"))
        self.algo_combo = QComboBox()
        self.algo_combo.addItems(["Ridge Regression", "Random Forest Regressor"])
        cfg.addWidget(self.algo_combo)

        split_row = QHBoxLayout()
        split_row.addWidget(QLabel("Test Size:"))
        self.test_spin = QDoubleSpinBox()
        self.test_spin.setRange(0.10, 0.50)
        self.test_spin.setSingleStep(0.05)
        self.test_spin.setValue(0.20)
        split_row.addWidget(self.test_spin)

        split_row.addWidget(QLabel("Seed:"))
        self.seed_spin = QSpinBox()
        self.seed_spin.setRange(0, 999999)
        self.seed_spin.setValue(42)
        split_row.addWidget(self.seed_spin)
        cfg.addLayout(split_row)

        self.scale_chk = QCheckBox("Standardize numeric features (fit on train)")
        self.scale_chk.setChecked(True)
        self.encode_chk = QCheckBox("One-hot encode categorical features (fit on train)")
        self.encode_chk.setChecked(True)
        cfg.addWidget(self.scale_chk)
        cfg.addWidget(self.encode_chk)

        self.run_btn = QPushButton("Run Regression")
        self.run_btn.setObjectName("PrimaryActionButton")
        self.run_btn.setProperty("active", "true")
        self.run_btn.clicked.connect(self.execute_model)
        cfg.addWidget(self.run_btn)
        main_row.addLayout(cfg, stretch=1)

        self.results_scroll = QScrollArea()
        self.results_scroll.setObjectName("ResultsScrollArea")
        self.results_scroll.setWidgetResizable(True)
        self.results_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.results_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.results_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.results_scroll.verticalScrollBar().setSingleStep(24)
        self.results_scroll.verticalScrollBar().setPageStep(240)
        self.results_scroll.setMinimumWidth(0)

        results_content = QWidget()
        results_content.setMinimumWidth(0)
        out = QVBoxLayout(results_content)
        out.setContentsMargins(2, 2, 8, 2)
        out.setSpacing(10)
        self.metrics_lbl = QLabel("MAE: —   |   R²: —   |   Split: —")
        self.metrics_lbl.setObjectName("MetricText")
        self.metrics_lbl.setWordWrap(True)
        out.addWidget(self.metrics_lbl)

        self.figure = Figure(figsize=(6, 4), tight_layout=True)
        self.canvas = RegressionFigureCanvas(self.figure)
        self.canvas.setMinimumSize(0, 280)
        self.canvas.setMaximumHeight(320)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self._canvas_wheel_filter = ScrollAreaWheelFilter(self.canvas)
        self.canvas.installEventFilter(self._canvas_wheel_filter)
        out.addWidget(self.canvas, stretch=1)

        self.actual_table_title = QLabel("Held-out test rows — actual vs. predicted")
        self.actual_table_title.setObjectName("ActualPredictedTitle")
        self.actual_table_title.setWordWrap(True)
        out.addWidget(self.actual_table_title)
        self.actual_table_hint = QLabel(
            "Actual is the observed target value; predicted is the model estimate; residual = actual − predicted."
        )
        self.actual_table_hint.setObjectName("ActualPredictedHint")
        self.actual_table_hint.setWordWrap(True)
        out.addWidget(self.actual_table_hint)
        self.actual_table = QTableWidget(0, 4)
        self.actual_table.setObjectName("ActualPredictedTable")
        self.actual_table.setHorizontalHeaderLabels(["Test Row", "Actual", "Predicted", "Residual"])
        self.actual_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.actual_table.verticalHeader().setVisible(False)
        self.actual_table.verticalHeader().setDefaultSectionSize(30)
        self.actual_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.actual_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.actual_table.setFixedHeight(260)
        out.addWidget(self.actual_table)

        self.summary_lbl = QLabel("Select a numeric target and predictors, then click 'Run Regression'.")
        self.summary_lbl.setObjectName("Muted")
        self.summary_lbl.setWordWrap(True)
        out.addWidget(self.summary_lbl)
        self.results_scroll.setWidget(results_content)
        main_row.addWidget(self.results_scroll, stretch=2)

        layout.addLayout(main_row, stretch=1)

    def apply_table_theme(self, dark: bool) -> None:
        if dark:
            cell_surface = "rgba(15, 23, 42, 204)"
            header_surface = "rgba(30, 41, 59, 204)"
            label_surface = "rgba(15, 23, 42, 242)"
            text = "#f1f5f9"
            hint_text = "#cbd5e1"
            selection = "rgba(56, 189, 248, 204)"
            selection_text = "#ffffff"
            grid = "rgba(148, 163, 184, 75)"
        else:
            cell_surface = "rgba(255, 255, 255, 204)"
            header_surface = "rgba(226, 232, 240, 204)"
            label_surface = "rgba(255, 255, 255, 242)"
            text = "#0f172a"
            hint_text = "#334155"
            selection = "rgba(2, 132, 199, 204)"
            selection_text = "#0f172a"
            grid = "rgba(148, 163, 184, 90)"

        self.actual_table.setStyleSheet(
            "QTableWidget::item {"
            f"background: {cell_surface}; color: {text}; padding: 5px;"
            "}"
            "QTableWidget::item:selected {"
            f"background: {selection}; color: {selection_text};"
            "}"
            "QHeaderView::section {"
            f"background: {header_surface}; color: {text};"
            f"gridline-color: {grid}; border: none; padding: 7px; font-weight: 700;"
            "}"
        )
        self.actual_table.viewport().setStyleSheet("background: transparent;")
        self.actual_table_title.setStyleSheet(
            "QLabel {"
            f"background-color: {label_surface}; color: {text};"
            "border-radius: 6px; padding: 5px 8px; font-weight: 700;"
            "}"
        )
        self.actual_table_hint.setStyleSheet(
            "QLabel {"
            f"background-color: {label_surface}; color: {hint_text};"
            "border-radius: 6px; padding: 5px 8px;"
            "}"
        )

    def refresh_columns(self) -> None:
        df = self.prep.working_df
        self.target_combo.clear()
        self.pred_list.clear()
        if df is None or df.empty:
            return
        cols = [str(c) for c in df.columns]
        self.target_combo.addItems(suitable_target_columns(df, "regression"))
        if self.target_combo.count() == 0:
            self.target_hint.setText("No suitable numeric target found. Choose another dataset or check its columns.")
        else:
            self.target_hint.setText("Choose a numeric target with at least two distinct values.")
        for c in cols:
            self.pred_list.addItem(QListWidgetItem(c))

    def execute_model(self) -> None:
        df = self.prep.working_df
        if df is None:
            self.summary_lbl.setText("Upload a CSV in Step 01 first.")
            return

        target = self.target_combo.currentText()
        predictors = [i.text() for i in self.pred_list.selectedItems()]
        ok, errors, warns = validate_features_and_target(df, "regression", predictors, target)
        if not ok:
            self.summary_lbl.setStyleSheet("color: #dc2626;")
            self.summary_lbl.setText("Cannot run regression: " + " | ".join(errors))
            return

        try:
            res = run_regression(
                df=df,
                predictors=predictors,
                target=target,
                algorithm=self.algo_combo.currentText(),
                test_size=float(self.test_spin.value()),
                random_seed=int(self.seed_spin.value()),
                scale_numeric=self.scale_chk.isChecked(),
                encode_categorical=self.encode_chk.isChecked(),
            )
        except Exception as exc:
            self.summary_lbl.setStyleSheet("color: #dc2626;")
            self.summary_lbl.setText(f"Regression failed: {exc}")
            return

        self.metrics_lbl.setText(
            f"MAE: {res.mae:.4f}   |   R²: {res.r2:.4f}   |   Train/Test: {res.train_rows}/{res.test_rows}"
        )
        self.actual_table.setRowCount(len(res.y_test))
        self.actual_table.verticalScrollBar().setValue(0)
        for row, (actual, predicted) in enumerate(zip(res.y_test, res.y_pred)):
            values = (
                str(row + 1),
                f"{actual:.4f}",
                f"{predicted:.4f}",
                f"{actual - predicted:.4f}",
            )
            for column, value in enumerate(values):
                self.actual_table.setItem(row, column, QTableWidgetItem(value))
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        dark = is_dark_theme(self.canvas, self.palette())
        predicted_color = "#38bdf8" if dark else "#0284c7"
        predicted_glow = "#bae6fd" if dark else "#7dd3fc"
        actual_color = "#2dd4bf" if dark else "#0f766e"
        actual_glow = "#99f6e4" if dark else "#5eead4"
        add_scatter_glow(ax, res.y_test, res.y_pred, predicted_glow, size=48)
        ax.scatter(
            res.y_test,
            res.y_pred,
            color=predicted_color,
            edgecolors="#e0f2fe" if dark else "#075985",
            linewidths=0.7,
            alpha=1.0,
            s=48,
            label="Predicted (filled dot)",
            zorder=3,
        )
        add_scatter_glow(ax, res.y_test, res.y_test, actual_glow, size=80, alpha=0.3)
        ax.scatter(
            res.y_test,
            res.y_test,
            facecolors="none",
            edgecolors=actual_color,
            linewidths=1.7,
            s=80,
            label="Actual (open dot)",
            zorder=4,
        )
        low = min(float(res.y_test.min()), float(res.y_pred.min()))
        high = max(float(res.y_test.max()), float(res.y_pred.max()))
        ax.plot(
            [low, high],
            [low, high],
            linestyle="--",
            color="#f97316",
            label="Perfect prediction line",
            zorder=2,
        )
        ax.set_title(f"Actual vs. Predicted — {res.target}", fontsize=11)
        ax.set_xlabel(f"Actual {res.target}")
        ax.set_ylabel(f"Predicted {res.target}")
        ax.legend(loc="best", framealpha=0.7)
        style_matplotlib_figure(
            self.figure,
            self.canvas,
            self.palette(),
            graph_background_alpha=0.95,
        )

        extra = f" Warnings: {' | '.join(warns)}" if warns else ""
        self.summary_lbl.setStyleSheet("")
        self.summary_lbl.setObjectName("Muted")
        self.summary_lbl.setText(res.summary_text + extra)
        self.results_scroll.verticalScrollBar().setValue(0)