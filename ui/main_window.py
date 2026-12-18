from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QPainter, QPalette, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QMainWindow,
    QPushButton,
    QProgressBar,
    QScrollArea,
    QStackedWidget,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)
from core.data_manager import DatasetState
from core.preprocessing import PrepState
from ui.classification_view import ClassificationView
from ui.clustering_view import ClusteringView
from ui.explore_view import ExploreView
from ui.import_view import ImportView
from ui.manual_view import ManualView
from ui.prepare_view import PrepareView
from ui.regression_view import RegressionView
from ui.styles import DARK_THEME, LIGHT_THEME, style_matplotlib_figure


class BackgroundCanvas(QWidget):
    def __init__(self):
        super().__init__()
        self._background = QPixmap()
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)

    def set_background(self, image_path: Path) -> None:
        self._background = QPixmap(str(image_path))
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        if self._background.isNull():
            painter.fillRect(self.rect(), self.palette().window())
            return
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.drawPixmap(self.rect(), self._background)


class MainWindow(QMainWindow):
    STEPS = [
        ("01", "Import & Inspect"),
        ("02", "Prepare & Engineer"),
        ("03", "Explore"),
        ("04", "Regression"),
        ("05", "Classification"),
        ("06", "Clustering"),
        ("?", "Manual"),
    ]

    def __init__(self, base_dir: Path):
        super().__init__()
        self.base_dir = base_dir
        self.is_dark = False
        self.nav_buttons: dict[str, QPushButton] = {}

        self.dataset = DatasetState()
        self.prep_state = PrepState()

        self.setWindowTitle("SorSU - CICT Desktop Data Analytics Application")
        self.resize(1260, 800)

        root = BackgroundCanvas()
        root.setObjectName("Canvas")
        self.root_canvas = root
        self.setCentralWidget(root)

        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(10)

        root_layout.addWidget(self._build_top_bar())

        body_layout = QHBoxLayout()
        body_layout.setSpacing(10)
        self.sidebar = self._build_sidebar()
        body_layout.addWidget(self.sidebar)

        self.import_view = ImportView(self.dataset, self.on_dataset_loaded)
        self.prepare_view = PrepareView(self.prep_state, self.on_prep_updated)
        self.explore_view = ExploreView(self.prep_state)
        self.regression_view = RegressionView(self.prep_state)
        self.classification_view = ClassificationView(self.prep_state)
        self.clustering_view = ClusteringView(self.prep_state)
        self.manual_view = ManualView(self.base_dir / "docs" / "manual.md")

        self.views: dict[str, QWidget] = {
            "01": self.import_view,
            "02": self.prepare_view,
            "03": self.explore_view,
            "04": self.regression_view,
            "05": self.classification_view,
            "06": self.clustering_view,
            "?": self.manual_view,
        }

        self.stack = QStackedWidget()
        self.page_scroll_areas: dict[str, QScrollArea] = {}
        for code, _ in self.STEPS:
            scroll_area = QScrollArea()
            scroll_area.setObjectName("PageScrollArea")
            scroll_area.setWidgetResizable(True)
            scroll_area.setFrameShape(QFrame.Shape.NoFrame)
            scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
            scroll_area.setVerticalScrollBarPolicy(
                Qt.ScrollBarPolicy.ScrollBarAlwaysOff
                if code == "04"
                else Qt.ScrollBarPolicy.ScrollBarAlwaysOn
            )
            scroll_area.verticalScrollBar().setSingleStep(24)
            scroll_area.verticalScrollBar().setPageStep(240)
            scroll_area.verticalScrollBar().setToolTip("Scroll to see the rest of this page")
            scroll_area.setWidget(self.views[code])
            self.page_scroll_areas[code] = scroll_area
            self.stack.addWidget(scroll_area)

        body_layout.addWidget(self.stack, stretch=1)
        root_layout.addLayout(body_layout, stretch=1)

        self.apply_theme()
        self.switch_step("01")

    def _logo_label(self, filename: str, fallback_text: str) -> QLabel:
        lbl = QLabel()
        path = self.base_dir / "assets" / filename
        candidates = [path]
        target_stem = path.stem.lower()
        friendly_stem = "sorsu" if target_stem.startswith("sorsu") else "cict"
        if path.parent.exists():
            candidates.extend([
                candidate for candidate in path.parent.iterdir()
                if candidate.is_file()
                and candidate.suffix.lower() in {".png", ".jfif", ".jpg", ".jpeg"}
                and (
                    candidate.stem.lower() == target_stem
                    or candidate.stem.lower().startswith(friendly_stem)
                )
            ])
        path = next((candidate for candidate in candidates if candidate.exists()), None)
        if path is not None:
            pm = QPixmap(str(path)).scaled(
                36, 36, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation
            )
            lbl.setPixmap(pm)
        else:
            lbl.setText(fallback_text)
            lbl.setObjectName("Muted")
        return lbl

    def _build_top_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("TopBar")
        outer = QVBoxLayout(bar)
        outer.setContentsMargins(12, 9, 12, 9)
        outer.setSpacing(8)

        header = QHBoxLayout()
        header.setSpacing(8)

        rail_btn = QPushButton("☰")
        rail_btn.setObjectName("RailToggle")
        rail_btn.setFixedSize(32, 32)
        rail_btn.setToolTip("Toggle navigation sidebar")
        rail_btn.clicked.connect(self.toggle_sidebar)
        header.addWidget(rail_btn)

        sor_su_badge = QFrame()
        sor_su_badge.setObjectName("SorSUBadge")
        sor_layout = QHBoxLayout(sor_su_badge)
        sor_layout.setContentsMargins(7, 4, 7, 4)
        sor_layout.setSpacing(5)
        sor_layout.addWidget(self._logo_label("sorsu_logo.png", "SorSU"))
        sor_label = QLabel("SorSU")
        sor_label.setObjectName("SorSULabel")
        sor_layout.addWidget(sor_label)
        header.addWidget(sor_su_badge)

        cict_badge = QFrame()
        cict_badge.setObjectName("CICTBadge")
        cict_layout = QHBoxLayout(cict_badge)
        cict_layout.setContentsMargins(7, 4, 7, 4)
        cict_layout.setSpacing(5)
        cict_layout.addWidget(self._logo_label("cict_logo.png", "CICT"))
        cict_label = QLabel("CICT")
        cict_label.setObjectName("CICTLabel")
        cict_layout.addWidget(cict_label)
        header.addWidget(cict_badge)

        title_box = QVBoxLayout()
        title_box.setSpacing(1)
        title = QLabel("SorSU · CICT Data Analytics Studio")
        title.setStyleSheet("font-weight: 700; font-size: 15px;")
        subtitle = QLabel("CS 212 Desktop GUI • Bulan Campus")
        subtitle.setObjectName("Muted")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header.addLayout(title_box)

        header.addStretch()

        self.dataset_badge = QLabel("No dataset loaded")
        self.dataset_badge.setObjectName("DatasetBadge")
        header.addWidget(self.dataset_badge)

        self.theme_btn = QPushButton("Dark Mode")
        self.theme_btn.clicked.connect(self.toggle_theme)
        header.addWidget(self.theme_btn)
        outer.addLayout(header)
        outer.addWidget(self._build_workflow_nav())
        return bar

    def _build_workflow_nav(self) -> QFrame:
        nav = QFrame()
        nav.setObjectName("WorkflowNav")
        layout = QHBoxLayout(nav)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        nav_labels = {
            "01": "01 Import",
            "02": "02 Prepare",
            "03": "03 Explore",
            "04": "04 Regression",
            "05": "05 Classification",
            "06": "06 Clustering",
            "?": "Manual",
        }
        self.workflow_nav_buttons: dict[str, QPushButton] = {}
        for code, _label in self.STEPS:
            btn = QPushButton(nav_labels[code])
            btn.setObjectName("WorkflowNavButton")
            btn.setProperty("navCode", code)
            btn.clicked.connect(lambda checked=False, c=code: self.switch_step(c))
            self.workflow_nav_buttons[code] = btn
            layout.addWidget(btn)
        layout.addStretch()
        return nav

    def _build_sidebar(self) -> QScrollArea:
        nav = QFrame()
        nav.setObjectName("SideNav")
        layout = QVBoxLayout(nav)
        layout.setContentsMargins(10, 12, 10, 12)
        layout.setSpacing(6)

        progress_card = QFrame()
        progress_card.setObjectName("ProgressCard")
        progress_layout = QVBoxLayout(progress_card)
        progress_layout.setContentsMargins(10, 8, 10, 8)
        progress_layout.setSpacing(5)
        progress_head = QHBoxLayout()
        progress_title = QLabel("WORKFLOW PROGRESS")
        progress_title.setObjectName("Muted")
        progress_title.setStyleSheet("font-family: 'JetBrains Mono', monospace; font-size: 10px;")
        self.progress_label = QLabel("1 / 7")
        self.progress_label.setStyleSheet("font-family: 'JetBrains Mono', monospace; font-weight: 700;")
        progress_head.addWidget(progress_title)
        progress_head.addStretch()
        progress_head.addWidget(self.progress_label)
        progress_layout.addLayout(progress_head)
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 7)
        self.progress_bar.setValue(1)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(6)
        progress_layout.addWidget(self.progress_bar)
        layout.addWidget(progress_card)

        heading = QLabel("WORKFLOW")
        heading.setObjectName("Muted")
        heading.setStyleSheet("font-weight: 700; letter-spacing: 0.6px; padding-left: 4px;")
        layout.addWidget(heading)

        for code, label in self.STEPS:
            descriptions = {
                "01": "CSV load, types, nulls & rows",
                "02": "Clean, scale, encode & log",
                "03": "Canvas scatter & bar charts",
                "04": "Numeric target prediction",
                "05": "Categorical target prediction",
                "06": "Unsupervised cluster grouping",
                "?": "Guide, limits & troubleshooting",
            }
            btn = QPushButton()
            btn.setObjectName("SideStageButton")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip(descriptions[code])
            btn.setText(f"{code}  {label}\n{descriptions[code]}")
            btn.clicked.connect(lambda checked=False, c=code: self.switch_step(c))
            self.nav_buttons[code] = btn
            layout.addWidget(btn)

        layout.addStretch()
        leak_card = QFrame()
        leak_card.setObjectName("LeakCard")
        leak_layout = QVBoxLayout(leak_card)
        leak_layout.setContentsMargins(10, 8, 10, 8)
        leak_layout.setSpacing(4)
        leak_title = QLabel("●  NO DATA LEAKAGE")
        leak_title.setObjectName("LeakTitle")
        leak_text = QLabel("Fit preprocessing on training data only. Repeatable random seed: 42.")
        leak_text.setObjectName("Muted")
        leak_text.setWordWrap(True)
        leak_layout.addWidget(leak_title)
        leak_layout.addWidget(leak_text)
        layout.addWidget(leak_card)

        scroll_area = QScrollArea()
        scroll_area.setObjectName("SidebarScrollArea")
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        scroll_area.setFixedWidth(258)
        scroll_area.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        scroll_area.verticalScrollBar().setSingleStep(18)
        scroll_area.verticalScrollBar().setPageStep(180)
        scroll_area.verticalScrollBar().setToolTip("Scroll to see the remaining workflow steps")
        scroll_area.setWidget(nav)
        return scroll_area

    def on_dataset_loaded(self) -> None:
        if self.dataset.file_path is not None:
            self.dataset_badge.setText(f"Dataset: {self.dataset.file_path.name}")
        self.prep_state.sync_from_raw(self.dataset.df)
        self._refresh_downstream_views()

    def on_prep_updated(self, reset_raw: bool = False) -> None:
        if reset_raw and self.dataset.df is not None:
            self.prep_state.sync_from_raw(self.dataset.df)
        self._refresh_downstream_views()

    def _refresh_downstream_views(self) -> None:
        self.prepare_view.refresh_columns()
        self.explore_view.refresh_columns()
        self.regression_view.refresh_columns()
        self.classification_view.refresh_columns()
        self.clustering_view.refresh_columns()

    def switch_step(self, code: str) -> None:
        if code in self.page_scroll_areas:
            self.stack.setCurrentWidget(self.page_scroll_areas[code])
            self.page_scroll_areas[code].verticalScrollBar().setValue(0)
            if code == "04":
                self.regression_view.results_scroll.verticalScrollBar().setValue(0)
        for k, btn in self.nav_buttons.items():
            btn.setProperty("active", k == code)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        for k, btn in getattr(self, "workflow_nav_buttons", {}).items():
            btn.setProperty("active", k == code)
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if hasattr(self, "progress_label"):
            index = [c for c, _ in self.STEPS].index(code) + 1
            self.progress_label.setText(f"{index} / {len(self.STEPS)}")
            self.progress_bar.setValue(index)

    def toggle_sidebar(self) -> None:
        self.sidebar.setVisible(not self.sidebar.isVisible())

    def toggle_theme(self) -> None:
        self.is_dark = not self.is_dark
        self.theme_btn.setText("Light Mode" if self.is_dark else "Dark Mode")
        self.apply_theme()

    def apply_theme(self) -> None:
        self.setProperty("darkTheme", self.is_dark)
        self.setStyleSheet(DARK_THEME if self.is_dark else LIGHT_THEME)
        background_name = "dark_bg.jpeg" if self.is_dark else "light_bg.jpeg"
        self.root_canvas.set_background(self.base_dir / "assets" / background_name)
        primary_background = (
            "rgba(3, 70, 105, 204)" if self.is_dark else "rgba(7, 89, 133, 204)"
        )
        primary_hover = (
            "rgba(3, 70, 105, 230)" if self.is_dark else "rgba(7, 89, 133, 230)"
        )
        primary_pressed = "#034669" if self.is_dark else "#075985"
        for button in self.findChildren(QPushButton, "PrimaryActionButton"):
            button.setStyleSheet(
                "QPushButton {"
                f"background-color: {primary_background}; color: #ffffff;"
                "border: 1px solid #0369a1; border-radius: 8px;"
                "padding: 7px 12px; font-weight: 600;"
                "}"
                f"QPushButton:hover {{ background-color: {primary_hover}; }}"
                f"QPushButton:pressed {{ background-color: {primary_pressed}; }}"
            )
        self.prepare_view.apply_theme(self.is_dark)
        stat_surface = "#111827" if self.is_dark else "#ffffff"
        stat_border = "#273449" if self.is_dark else "#e2e8f0"
        for card in (
            self.import_view.rows_card,
            self.import_view.cols_card,
            self.import_view.missing_card,
            self.import_view.dupes_card,
        ):
            card.setStyleSheet(
                "QFrame#StatCard {"
                f"background-color: {stat_surface}; border: 1px solid {stat_border};"
                "border-radius: 12px;"
                "}"
            )
        self.manual_view.apply_theme(self.is_dark)
        palette = self.palette()
        if self.is_dark:
            palette.setColor(QPalette.ColorRole.Window, QColor("#0b1120"))
            palette.setColor(QPalette.ColorRole.WindowText, QColor("#f1f5f9"))
            palette.setColor(QPalette.ColorRole.Base, QColor("#0f172a"))
            palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#152238"))
            palette.setColor(QPalette.ColorRole.Text, QColor("#f1f5f9"))
            palette.setColor(QPalette.ColorRole.BrightText, QColor("#ffffff"))
            palette.setColor(QPalette.ColorRole.Button, QColor("#1e293b"))
            palette.setColor(QPalette.ColorRole.ButtonText, QColor("#f1f5f9"))
            palette.setColor(QPalette.ColorRole.Highlight, QColor("#1e5a78"))
            palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#ffffff"))
            palette.setColor(QPalette.ColorRole.PlaceholderText, QColor("#94a3b8"))
        else:
            palette.setColor(QPalette.ColorRole.Window, QColor("#f8fafc"))
            palette.setColor(QPalette.ColorRole.WindowText, QColor("#0f172a"))
            palette.setColor(QPalette.ColorRole.Base, QColor("#ffffff"))
            palette.setColor(QPalette.ColorRole.AlternateBase, QColor("#f8fafc"))
            palette.setColor(QPalette.ColorRole.Text, QColor("#0f172a"))
            palette.setColor(QPalette.ColorRole.BrightText, QColor("#0f172a"))
            palette.setColor(QPalette.ColorRole.Button, QColor("#f1f5f9"))
            palette.setColor(QPalette.ColorRole.ButtonText, QColor("#0f172a"))
            palette.setColor(QPalette.ColorRole.Highlight, QColor("#dff2fc"))
            palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#0f172a"))
            palette.setColor(QPalette.ColorRole.PlaceholderText, QColor("#64748b"))
        self.setPalette(palette)
        transparent = QColor(0, 0, 0, 0)
        scroll_areas = [self.sidebar, *self.page_scroll_areas.values(), self.regression_view.results_scroll]
        for scroll_area in scroll_areas:
            area_palette = scroll_area.palette()
            area_palette.setColor(QPalette.ColorRole.Base, transparent)
            scroll_area.setPalette(area_palette)
            scroll_area.setAutoFillBackground(False)
            scroll_area.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            viewport = scroll_area.viewport()
            viewport.setPalette(area_palette)
            viewport.setStyleSheet("background: transparent;")
            viewport.setAutoFillBackground(False)
            viewport.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)

        results_scroll = self.regression_view.results_scroll
        results_palette = results_scroll.palette()
        results_palette.setColor(QPalette.ColorRole.Base, transparent)
        results_scroll.setPalette(results_palette)
        results_scroll.viewport().setPalette(results_palette)
        results_scroll.viewport().setStyleSheet("background: transparent;")
        results_scroll.viewport().setAutoFillBackground(False)
        results_content = results_scroll.widget()
        results_content.setPalette(results_palette)
        results_content.setAutoFillBackground(False)
        results_content.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        for table in self.findChildren(QTableWidget):
            table_palette = table.palette()
            table_palette.setColor(QPalette.ColorRole.Base, transparent)
            table_palette.setColor(QPalette.ColorRole.Text, palette.color(QPalette.ColorRole.Text))
            table.setPalette(table_palette)
            table.viewport().setPalette(table_palette)
            table.viewport().setStyleSheet(
                "background-color: rgba(15, 23, 42, 128);"
                if self.is_dark
                else "background-color: rgba(255, 255, 255, 128);"
            )
            table.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            table.viewport().setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            table.setAutoFillBackground(False)
            table.viewport().setAutoFillBackground(False)
        self.import_view.apply_table_theme(self.is_dark)
        self.regression_view.apply_table_theme(self.is_dark)
        field_background = QColor("#0f172a") if self.is_dark else QColor("#ffffff")
        field_text = QColor("#f1f5f9") if self.is_dark else QColor("#0f172a")
        popup_background = "#0f172a" if self.is_dark else "#ffffff"
        popup_text = "#f1f5f9" if self.is_dark else "#0f172a"
        popup_selection = "#1e5a78" if self.is_dark else "#dff2fc"
        popup_selection_text = "#ffffff" if self.is_dark else "#0f172a"
        popup_stylesheet = (
            "QAbstractItemView {"
            f"background-color: {popup_background}; color: {popup_text};"
            f"selection-background-color: {popup_selection};"
            f"selection-color: {popup_selection_text};"
            "border: 1px solid #94a3b8; }"
            "QAbstractItemView::item { padding: 5px 8px; }"
        )
        for combo in self.findChildren(QComboBox):
            combo_palette = combo.palette()
            combo_palette.setColor(QPalette.ColorRole.Base, field_background)
            combo_palette.setColor(QPalette.ColorRole.Text, field_text)
            combo_palette.setColor(QPalette.ColorRole.Button, field_background)
            combo_palette.setColor(QPalette.ColorRole.ButtonText, field_text)
            combo.setPalette(combo_palette)
            popup = combo.view()
            popup_palette = popup.palette()
            popup_palette.setColor(QPalette.ColorRole.Window, field_background)
            popup_palette.setColor(QPalette.ColorRole.Base, field_background)
            popup_palette.setColor(QPalette.ColorRole.Text, field_text)
            popup_palette.setColor(
                QPalette.ColorRole.Highlight,
                QColor("#1e5a78") if self.is_dark else QColor("#dff2fc"),
            )
            popup_palette.setColor(
                QPalette.ColorRole.HighlightedText,
                QColor("#ffffff") if self.is_dark else QColor("#0f172a"),
            )
            popup.setPalette(popup_palette)
            popup.setStyleSheet(popup_stylesheet)
            popup.setAutoFillBackground(True)
            popup.viewport().setPalette(popup_palette)
            popup.viewport().setAutoFillBackground(True)
        for view in (
            getattr(self, "explore_view", None),
            getattr(self, "regression_view", None),
            getattr(self, "classification_view", None),
            getattr(self, "clustering_view", None),
        ):
            if view is None:
                continue
            figure = getattr(view, "figure", None)
            canvas = getattr(view, "canvas", None)
            if figure is None:
                continue
            style_matplotlib_figure(
                figure,
                canvas,
                palette,
            )