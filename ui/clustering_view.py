from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)
from core.modeling import run_clustering
from core.preprocessing import PrepState, validate_features_and_target
from ui.scroll_table import ScrollAreaWheelFilter
from ui.styles import add_scatter_glow, is_dark_theme, style_matplotlib_figure


class ClusteringView(QFrame):
    def __init__(self, prep_state: PrepState):
        super().__init__()
        self.setObjectName("Card")
        self.prep = prep_state
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title = QLabel("Step 06 — Clustering (Unsupervised Grouping)")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Group similar rows without a target label, inspect cluster sizes, and visualize groups.")
        subtitle.setObjectName("Muted")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        main_row = QHBoxLayout()
        main_row.setSpacing(12)

        cfg = QVBoxLayout()
        cfg.addWidget(QLabel("Features to Cluster:"))
        self.feat_list = QListWidget()
        self.feat_list.setSelectionMode(QListWidget.SelectionMode.MultiSelection)
        cfg.addWidget(self.feat_list)

        k_row = QHBoxLayout()
        k_row.addWidget(QLabel("Clusters (k):"))
        self.k_spin = QSpinBox()
        self.k_spin.setRange(2, 10)
        self.k_spin.setValue(3)
        k_row.addWidget(self.k_spin)

        k_row.addWidget(QLabel("Seed:"))
        self.seed_spin = QSpinBox()
        self.seed_spin.setRange(0, 999999)
        self.seed_spin.setValue(42)
        k_row.addWidget(self.seed_spin)
        cfg.addLayout(k_row)

        self.run_btn = QPushButton("Run Clustering")
        self.run_btn.setObjectName("PrimaryActionButton")
        self.run_btn.setProperty("active", "true")
        self.run_btn.clicked.connect(self.execute_model)
        cfg.addWidget(self.run_btn)
        main_row.addLayout(cfg, stretch=1)

        out = QVBoxLayout()
        self.metrics_lbl = QLabel("Clusters: —   |   Silhouette: —")
        self.metrics_lbl.setObjectName("MetricText")
        out.addWidget(self.metrics_lbl)

        self.figure = Figure(figsize=(6, 4), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self._canvas_wheel_filter = ScrollAreaWheelFilter(self.canvas)
        self.canvas.installEventFilter(self._canvas_wheel_filter)
        out.addWidget(self.canvas, stretch=1)

        self.summary_lbl = QLabel("Select features and number of clusters (k), then click 'Run Clustering'.")
        self.summary_lbl.setObjectName("Muted")
        self.summary_lbl.setWordWrap(True)
        out.addWidget(self.summary_lbl)
        main_row.addLayout(out, stretch=2)

        layout.addLayout(main_row, stretch=1)

    def refresh_columns(self) -> None:
        df = self.prep.working_df
        self.feat_list.clear()
        if df is None or df.empty:
            return
        for c in df.columns:
            self.feat_list.addItem(QListWidgetItem(str(c)))

    def execute_model(self) -> None:
        df = self.prep.working_df
        if df is None:
            self.summary_lbl.setText("Upload a CSV in Step 01 first.")
            return

        features = [i.text() for i in self.feat_list.selectedItems()]
        ok, errors, warns = validate_features_and_target(df, "clustering", features, None)
        if not ok:
            self.summary_lbl.setStyleSheet("color: #dc2626;")
            self.summary_lbl.setText("Cannot run clustering: " + " | ".join(errors))
            return

        try:
            res = run_clustering(
                df=df,
                features=features,
                n_clusters=int(self.k_spin.value()),
                random_seed=int(self.seed_spin.value()),
            )
        except Exception as exc:
            self.summary_lbl.setStyleSheet("color: #dc2626;")
            self.summary_lbl.setText(f"Clustering failed: {exc}")
            return

        sil_text = f"{res.silhouette:.3f}" if res.silhouette is not None else "N/A"
        counts_text = ", ".join(f"C{k}: {v}" for k, v in res.cluster_counts.items())
        self.metrics_lbl.setText(f"Silhouette: {sil_text}   |   Counts: {counts_text}")

        self.figure.clear()
        ax = self.figure.add_subplot(111)
        dark = is_dark_theme(self.canvas, self.palette())
        cluster_colors = (
            ["#38bdf8", "#fb923c", "#4ade80", "#c084fc", "#f472b6",
             "#facc15", "#22d3ee", "#a3e635", "#f87171", "#818cf8"]
            if dark
            else ["#0369a1", "#c2410c", "#15803d", "#7e22ce", "#be185d",
                  "#a16207", "#0e7490", "#4d7c0f", "#b91c1c", "#4338ca"]
        )
        glow_color = "#e0f2fe" if dark else "#7dd3fc"
        add_scatter_glow(
            ax,
            res.coords_2d[:, 0],
            res.coords_2d[:, 1],
            glow_color,
            size=46,
            alpha=0.22 if dark else 0.18,
        )
        for color_index, cid in enumerate(sorted(res.cluster_counts.keys())):
            mask = res.labels == cid
            ax.scatter(
                res.coords_2d[mask, 0],
                res.coords_2d[mask, 1],
                color=cluster_colors[color_index % len(cluster_colors)],
                edgecolors="#f8fafc" if dark else "#ffffff",
                linewidths=0.35,
                alpha=1.0,
                s=42,
                label=f"Cluster {cid} (n={res.cluster_counts[cid]})",
                zorder=3,
            )
        ax.set_title(f"K-Means Clusters (k={res.n_clusters})", fontsize=12)
        ax.set_xlabel("Component / Feature 1")
        ax.set_ylabel("Component / Feature 2")
        ax.legend()
        style_matplotlib_figure(
            self.figure,
            self.canvas,
            self.palette(),
            graph_background_alpha=0.95,
        )

        warn_txt = f" Warnings: {' | '.join(warns)}" if warns else ""
        self.summary_lbl.setStyleSheet("")
        self.summary_lbl.setObjectName("Muted")
        self.summary_lbl.setText(res.summary_text + warn_txt)