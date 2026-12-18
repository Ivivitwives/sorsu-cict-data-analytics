from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import numpy as np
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
    QSpinBox,
    QVBoxLayout,
)
from core.modeling import run_classification
from core.preprocessing import PrepState, suitable_target_columns, validate_features_and_target
from ui.scroll_table import ScrollAreaWheelFilter
from ui.styles import style_matplotlib_figure


class ClassificationView(QFrame):
    def __init__(self, prep_state: PrepState):
        super().__init__()
        self.setObjectName("Card")
        self.prep = prep_state
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title = QLabel("Step 05 — Classification (Categorical Target)")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Classify a categorical target using a train/test split, accuracy, and confusion matrix.")
        subtitle.setObjectName("Muted")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        main_row = QHBoxLayout()
        main_row.setSpacing(12)

        cfg = QVBoxLayout()
        cfg.addWidget(QLabel("Categorical Target:"))
        self.target_combo = QComboBox()
        cfg.addWidget(self.target_combo)
        self.target_hint = QLabel(
            "Choose a categorical target with 2–15 classes. Continuous numeric columns are not suitable."
        )
        self.target_hint.setObjectName("Muted")
        self.target_hint.setWordWrap(True)
        cfg.addWidget(self.target_hint)

        cfg.addWidget(QLabel("Predictor Columns:"))
        self.pred_list = QListWidget()
        self.pred_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        cfg.addWidget(self.pred_list)

        cfg.addWidget(QLabel("Algorithm:"))
        self.algo_combo = QComboBox()
        self.algo_combo.addItems(["Logistic Regression", "Random Forest Classifier"])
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

        self.run_btn = QPushButton("Run Classification")
        self.run_btn.setObjectName("PrimaryActionButton")
        self.run_btn.setProperty("active", "true")
        self.run_btn.clicked.connect(self.execute_model)
        cfg.addWidget(self.run_btn)
        main_row.addLayout(cfg, stretch=1)

        out = QVBoxLayout()
        self.metrics_lbl = QLabel("Accuracy: —   |   Split: —")
        self.metrics_lbl.setObjectName("MetricText")
        out.addWidget(self.metrics_lbl)

        self.figure = Figure(figsize=(6, 4), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self._canvas_wheel_filter = ScrollAreaWheelFilter(self.canvas)
        self.canvas.installEventFilter(self._canvas_wheel_filter)
        out.addWidget(self.canvas, stretch=1)

        self.summary_lbl = QLabel("Select a categorical target and predictors, then click 'Run Classification'.")
        self.summary_lbl.setObjectName("Muted")
        self.summary_lbl.setWordWrap(True)
        out.addWidget(self.summary_lbl)
        main_row.addLayout(out, stretch=2)

        layout.addLayout(main_row, stretch=1)

    def refresh_columns(self) -> None:
        df = self.prep.working_df
        self.target_combo.clear()
        self.pred_list.clear()
        if df is None or df.empty:
            return
        cols = [str(c) for c in df.columns]
        self.target_combo.addItems(suitable_target_columns(df, "classification"))
        if self.target_combo.count() == 0:
            self.target_hint.setText(
                "No suitable classification target found. Choose a categorical column with 2–15 classes."
            )
        else:
            self.target_hint.setText(
                f"{self.target_combo.count()} suitable target(s) found. Targets are limited to 15 classes "
                "for a readable confusion matrix."
            )
        for c in cols:
            self.pred_list.addItem(QListWidgetItem(c))

    def execute_model(self) -> None:
        df = self.prep.working_df
        if df is None:
            self.summary_lbl.setText("Upload a CSV in Step 01 first.")
            return

        target = self.target_combo.currentText()
        predictors = [i.text() for i in self.pred_list.selectedItems()]
        ok, errors, pre_warns = validate_features_and_target(df, "classification", predictors, target)
        if not ok:
            self.summary_lbl.setStyleSheet("color: #dc2626;")
            self.summary_lbl.setText("Cannot run classification: " + " | ".join(errors))
            return

        try:
            res = run_classification(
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
            self.summary_lbl.setText(f"Classification failed: {exc}")
            return

        self.metrics_lbl.setText(
            f"Accuracy: {res.accuracy * 100:.2f}%   |   Train/Test: {res.train_rows}/{res.test_rows}"
        )
        self.figure.clear()
        n_classes = len(res.labels)
        self.figure.set_size_inches(
            max(6.5, min(9.5, 0.48 * n_classes)),
            max(4.5, min(8.0, 0.38 * n_classes)),
            forward=True,
        )
        ax = self.figure.add_subplot(111)
        im = ax.imshow(res.cm, cmap="Blues")
        self.figure.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        ax.set_xticks(np.arange(len(res.labels)))
        ax.set_yticks(np.arange(len(res.labels)))
        ax.set_xticklabels(res.labels, rotation=40, ha="right", rotation_mode="anchor")
        ax.set_yticklabels(res.labels)
        ax.tick_params(axis="both", labelsize=8 if n_classes > 10 else 9)
        ax.set_aspect("auto")
        ax.set_xlabel("Predicted Class")
        ax.set_ylabel("Actual Class")
        ax.set_title(f"Confusion Matrix ({res.target}) — {res.algorithm}")

        if n_classes <= 12:
            for r in range(res.cm.shape[0]):
                for c in range(res.cm.shape[1]):
                    val = int(res.cm[r, c])
                    color = "white" if val > res.cm.max() / 2 else "#0f172a"
                    ax.text(
                        c, r, str(val), ha="center", va="center",
                        color=color, fontweight="bold", fontsize=8,
                    )
        else:
            ax.text(
                0.5, -0.24, "Cell counts omitted for readability; use color intensity to compare counts.",
                transform=ax.transAxes, ha="center", va="top", fontsize=8,
            )
        style_matplotlib_figure(self.figure, self.canvas, self.palette())

        all_warns = pre_warns + res.warnings
        warn_txt = f" Warning: {' | '.join(all_warns)}" if all_warns else ""
        self.summary_lbl.setStyleSheet("")
        self.summary_lbl.setObjectName("Muted")
        self.summary_lbl.setText(res.summary_text + warn_txt)