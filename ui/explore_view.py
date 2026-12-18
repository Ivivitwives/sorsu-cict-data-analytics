from matplotlib import colormaps
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
import pandas as pd
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
)
from core.preprocessing import PrepState
from ui.scroll_table import ScrollAreaWheelFilter
from ui.styles import add_scatter_glow, is_dark_theme, style_matplotlib_figure


class ExploreView(QFrame):
    def __init__(self, prep_state: PrepState):
        super().__init__()
        self.setObjectName("Card")
        self.prep = prep_state
        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        title = QLabel("Step 03 — Exploratory Visualization")
        title.setObjectName("PageTitle")
        subtitle = QLabel("Explore distributions, category counts, and relationships for the active dataset.")
        subtitle.setObjectName("Muted")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        controls = QHBoxLayout()
        self.chart_type_combo = QComboBox()
        self.chart_type_combo.addItems([
            "Histogram (Numeric)",
            "Bar Chart (Category Counts)",
            "Scatter Plot (Numeric X vs Y)",
        ])
        self.chart_type_combo.currentTextChanged.connect(self._sync_selectors)

        self.col_a_combo = QComboBox()
        self.col_b_combo = QComboBox()
        self.col_group_combo = QComboBox()

        self.plot_btn = QPushButton("Update Chart")
        self.plot_btn.setObjectName("PrimaryActionButton")
        self.plot_btn.setProperty("active", "true")
        self.plot_btn.clicked.connect(self.render_chart)

        controls.addWidget(QLabel("Chart:"))
        controls.addWidget(self.chart_type_combo)
        controls.addWidget(QLabel("Primary:"))
        controls.addWidget(self.col_a_combo)
        controls.addWidget(QLabel("Second / Y:"))
        controls.addWidget(self.col_b_combo)
        controls.addWidget(QLabel("Legend / Group:"))
        controls.addWidget(self.col_group_combo)
        controls.addWidget(self.plot_btn)
        layout.addLayout(controls)

        self.figure = Figure(figsize=(7, 4), tight_layout=True)
        self.canvas = FigureCanvasQTAgg(self.figure)
        self._canvas_wheel_filter = ScrollAreaWheelFilter(self.canvas)
        self.canvas.installEventFilter(self._canvas_wheel_filter)

        chart_row = QHBoxLayout()
        chart_row.setSpacing(10)
        chart_row.addWidget(self.canvas, stretch=1)

        self.group_legend_panel = QFrame()
        self.group_legend_panel.setObjectName("GroupLegendPanel")
        self.group_legend_panel.setFixedWidth(210)
        legend_layout = QVBoxLayout(self.group_legend_panel)
        legend_layout.setContentsMargins(8, 8, 8, 8)
        legend_layout.setSpacing(5)
        self.group_legend_title = QLabel("Groups")
        self.group_legend_title.setObjectName("Muted")
        legend_layout.addWidget(self.group_legend_title)
        self.group_legend_list = QListWidget()
        self.group_legend_list.setObjectName("GroupLegendList")
        self.group_legend_list.setToolTip("Scroll this list to see every group and its point count.")
        legend_layout.addWidget(self.group_legend_list, stretch=1)
        self.group_legend_panel.hide()
        chart_row.addWidget(self.group_legend_panel)
        layout.addLayout(chart_row, stretch=1)

        self.insight_lbl = QLabel("Upload a CSV in Step 01 to view exploratory charts.")
        self.insight_lbl.setObjectName("Muted")
        self.insight_lbl.setWordWrap(True)
        layout.addWidget(self.insight_lbl)

    def refresh_columns(self) -> None:
        df = self.prep.working_df
        self.col_a_combo.clear()
        self.col_b_combo.clear()
        self.col_group_combo.clear()
        if df is None or df.empty:
            return
        cols = [str(c) for c in df.columns]
        self.col_a_combo.addItems(cols)
        self.col_b_combo.addItems(cols)
        self.col_group_combo.addItem("None")
        self.col_group_combo.addItems(cols)
        self._sync_selectors(self.chart_type_combo.currentText())
        self.render_chart()

    def _sync_selectors(self, mode: str) -> None:
        is_scatter = mode == "Scatter Plot (Numeric X vs Y)"
        self.col_b_combo.setEnabled(is_scatter)
        self.col_group_combo.setEnabled(is_scatter)

    @staticmethod
    def _color_icon(color) -> QIcon:
        pixmap = QPixmap(14, 14)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QColor(15, 23, 42, 100))
        painter.setBrush(QColor.fromRgbF(color[0], color[1], color[2]))
        painter.drawEllipse(2, 2, 10, 10)
        painter.end()
        return QIcon(pixmap)

    def render_chart(self) -> None:
        df = self.prep.working_df
        self.figure.clear()
        self.group_legend_list.clear()
        self.group_legend_panel.hide()
        ax = self.figure.add_subplot(111)
        dark = is_dark_theme(self.canvas, self.palette())
        plot_color = "#38bdf8" if dark else "#0284c7"
        glow_color = "#e0f2fe" if dark else "#7dd3fc"

        if df is None or df.empty:
            ax.set_title("No Dataset Loaded")
            style_matplotlib_figure(self.figure, self.canvas, self.palette())
            return

        mode = self.chart_type_combo.currentText()
        col_a = self.col_a_combo.currentText()
        if not col_a or col_a not in df.columns:
            return

        if mode == "Histogram (Numeric)":
            s = pd.to_numeric(df[col_a], errors="coerce").dropna()
            if s.empty:
                ax.set_title(f"'{col_a}' has no numeric values for a histogram")
                self.insight_lbl.setText("Select a numeric column to view a histogram.")
            else:
                ax.hist(s, bins=20, color=plot_color, edgecolor="#f8fafc" if dark else "white")
                ax.set_title(f"Distribution of {col_a}")
                ax.set_xlabel(col_a)
                ax.set_ylabel("Row Count")
                self.insight_lbl.setText(
                    f"'{col_a}' has {len(s):,} numeric values (mean = {s.mean():.2f}, median = {s.median():.2f})."
                )

        elif mode == "Bar Chart (Category Counts)":
            counts = df[col_a].fillna("Missing").astype(str).value_counts().head(12)
            ax.bar(counts.index, counts.values, color=plot_color)
            ax.set_title(f"Category Counts for {col_a}")
            ax.set_xlabel(col_a)
            ax.set_ylabel("Row Count")
            ax.tick_params(axis="x", rotation=25)
            self.insight_lbl.setText(
                f"Top category in '{col_a}' is '{counts.index[0]}' with {counts.iloc[0]:,} rows (showing up to 12 categories)."
            )

        else:
            col_b = self.col_b_combo.currentText()
            grp = self.col_group_combo.currentText()
            if not col_b or col_b not in df.columns:
                return
            x = pd.to_numeric(df[col_a], errors="coerce")
            y = pd.to_numeric(df[col_b], errors="coerce")
            valid = x.notna() & y.notna()
            if valid.sum() == 0:
                ax.set_title("No overlapping numeric pairs for selected columns")
                self.insight_lbl.setText("Pick two numeric columns to plot a scatter chart.")
            elif grp != "None" and grp in df.columns:
                groups = df.loc[valid, grp].fillna("Missing").astype(str)
                group_counts = groups.value_counts()
                group_indices = groups.groupby(groups, sort=False).groups
                palette = colormaps["turbo"].resampled(max(len(group_counts), 2))
                add_scatter_glow(
                    ax,
                    x.loc[valid],
                    y.loc[valid],
                    glow_color,
                    size=30,
                    alpha=0.24 if dark else 0.18,
                )
                for group_index, (group_name, count) in enumerate(group_counts.items()):
                    color = palette(group_index / max(len(group_counts) - 1, 1))
                    indices = group_indices[group_name]
                    ax.scatter(
                        x.loc[indices],
                        y.loc[indices],
                        edgecolors="#f8fafc" if dark else "#ffffff",
                        linewidths=0.35,
                        color=color,
                        alpha=1.0,
                        s=30,
                        zorder=3,
                    )
                    item = QListWidgetItem(self._color_icon(color), str(group_name))
                    item.setToolTip(f"{group_name}: {count:,} row(s)")
                    self.group_legend_list.addItem(item)
                self.group_legend_title.setText(
                    f"All {len(group_counts):,} groups · scroll to view"
                )
                self.group_legend_panel.show()
                ax.set_title(f"{col_b} vs. {col_a} (by {grp})")
                ax.set_xlabel(col_a)
                ax.set_ylabel(col_b)
                self.insight_lbl.setText(
                    f"Plotted {valid.sum():,} numeric pairs of '{col_a}' vs. '{col_b}'. "
                    f"All {len(group_counts):,} groups are shown in the scrollable legend."
                )
            else:
                add_scatter_glow(
                    ax,
                    x[valid],
                    y[valid],
                    glow_color,
                    size=36,
                    alpha=0.26 if dark else 0.2,
                )
                ax.scatter(
                    x[valid],
                    y[valid],
                    color=plot_color,
                    edgecolors="#f8fafc" if dark else "#075985",
                    linewidths=0.45,
                    alpha=1.0,
                    s=36,
                    zorder=3,
                )
                ax.set_title(f"{col_b} vs. {col_a}")
                ax.set_xlabel(col_a)
                ax.set_ylabel(col_b)
                corr = x[valid].corr(y[valid])
                self.insight_lbl.setText(
                    f"Plotted {valid.sum():,} numeric pairs of '{col_a}' vs. '{col_b}' (Pearson r = {corr:.2f})."
                )

        style_matplotlib_figure(
            self.figure,
            self.canvas,
            self.palette(),
            graph_background_alpha=0.95 if mode == "Scatter Plot (Numeric X vs Y)" else None,
        )