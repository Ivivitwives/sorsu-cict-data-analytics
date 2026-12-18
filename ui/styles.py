def is_dark_theme(widget, palette) -> bool:
    theme_hint = widget.window().property("darkTheme") if widget is not None else None
    if theme_hint is not None:
        return bool(theme_hint)
    return palette.window().color().lightness() < 128


def add_scatter_glow(ax, x, y, color: str, size: float = 42, alpha: float = 0.24) -> None:
    ax.scatter(
        x,
        y,
        s=size * 2.8,
        color=color,
        alpha=alpha,
        linewidths=0,
        zorder=2,
        label="_nolegend_",
    )


def style_matplotlib_figure(
    figure,
    canvas,
    palette,
    solid_surface: bool = False,
    graph_background_alpha: float | None = None,
) -> None:
    dark = is_dark_theme(canvas, palette)
    text_color = "#f1f5f9" if dark else "#0f172a"
    axis_color = "#94a3b8" if dark else "#64748b"
    surface_color = "#111827" if dark else "#ffffff"
    face_alpha = (
        graph_background_alpha
        if graph_background_alpha is not None
        else (1.0 if solid_surface else 0.9)
    )

    figure.patch.set_facecolor(surface_color)
    figure.patch.set_alpha(face_alpha)
    for axes in figure.axes:
        axes.set_facecolor(surface_color)
        axes.patch.set_alpha(
            graph_background_alpha
            if graph_background_alpha is not None
            else (0.0 if not solid_surface else face_alpha)
        )
        axes.title.set_color(text_color)
        axes.xaxis.label.set_color(text_color)
        axes.yaxis.label.set_color(text_color)
        axes.tick_params(colors=axis_color)
        for spine in axes.spines.values():
            spine.set_color(axis_color)
        legend = axes.get_legend()
        if legend is not None:
            legend.get_frame().set_facecolor(surface_color)
            legend.get_frame().set_alpha(
                graph_background_alpha
                if graph_background_alpha is not None
                else (0.9 if not solid_surface else 0.92)
            )
            legend.get_frame().set_edgecolor(axis_color)
            for legend_text in legend.get_texts():
                legend_text.set_color(text_color)
    canvas.setAutoFillBackground(False)
    canvas.setStyleSheet("background: transparent;")
    canvas.draw()


LIGHT_THEME = """
QMainWindow, QWidget#Canvas {
    background: transparent;
    color: #0f172a;
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    font-size: 13px;
}
QWidget {
    outline: none;
}
QLabel {
    color: #0f172a;
}
QLabel#PageTitle {
    color: #0f172a;
    font-size: 20px;
    font-weight: 700;
}
QLabel#Muted, QLabel[objectName="Muted"] {
    color: #475569;
    font-size: 12px;
}
QLabel#MetricText {
    color: #0f172a;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 14px;
    font-weight: 700;
}
QFrame#TopBar {
    background: rgba(255, 255, 255, 245);
    border: 1px solid #dfe7ef;
    border-radius: 16px;
}
QScrollArea#PageScrollArea, QScrollArea#SidebarScrollArea {
    background: transparent;
    border: none;
}
QStackedWidget { background: transparent; }
QScrollArea#ResultsScrollArea {
    background: transparent;
    border: none;
}
QFrame#SideNav, QFrame#Card {
    background: rgba(255, 255, 255, 244);
    border: 1px solid #dfe7ef;
    border-radius: 14px;
}
QFrame#FeatureEngineeringCard {
    background: rgba(255, 255, 255, 204);
    border: 1px solid #dfe7ef;
    border-radius: 14px;
}
QFrame#WorkflowNav {
    background: transparent;
    border: none;
}
QFrame#ProgressCard, QFrame#LeakCard {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
}
QFrame#GroupLegendPanel {
    background: rgba(248, 250, 252, 236);
    border: 1px solid #cbd5e1;
    border-radius: 10px;
}
QListWidget#GroupLegendList {
    background: transparent;
    border: none;
    color: #0f172a;
    padding: 2px;
}
QListWidget#GroupLegendList::item {
    color: #0f172a;
    padding: 4px 2px;
}
QFrame#StatCard {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
}
QLabel#DatasetBadge {
    background: #eef6fb;
    color: #334155;
    border: 1px solid #d9e6ef;
    border-radius: 12px;
    padding: 5px 9px;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 11px;
}
QFrame#SorSUBadge {
    background: #e8f4fb;
    border: 1px solid #b9dcef;
    border-radius: 9px;
}
QFrame#CICTBadge {
    background: #e7f6f4;
    border: 1px solid #b8ded8;
    border-radius: 9px;
}
QLabel#SorSULabel { color: #0369a1; font-weight: 700; }
QLabel#CICTLabel { color: #0f766e; font-weight: 700; }
QLabel#LeakTitle {
    color: #0f766e;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 10px;
    font-weight: 700;
}
QLabel#StatLabel {
    color: #334155;
    font-size: 12px;
    font-weight: 700;
}
QLabel#StatValue {
    color: #0f172a;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 24px;
    font-weight: 700;
}
QLabel#StatValuePrimary { color: #0369a1; }
QLabel#StatValueWarning { color: #b45309; }
QLabel#StatValueTeal { color: #0f766e; }
QPushButton {
    background: #f1f5f9;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 7px 12px;
    font-weight: 600;
}
QPushButton:hover {
    background: #e8f0f6;
    border-color: #94a3b8;
}
QPushButton:pressed { background: #dbe8f0; }
QPushButton:disabled {
    background: #e2e8f0;
    color: #94a3b8;
    border-color: #e2e8f0;
}
QPushButton[active="true"] {
    background: #0284c7;
    color: #ffffff;
    border-color: #0284c7;
}
QPushButton#RailToggle {
    background: #f1f5f9;
    color: #334155;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 0;
}
QPushButton#WorkflowNavButton {
    background: #f8fafc;
    color: #475569;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 6px 10px;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 11px;
}
QPushButton#WorkflowNavButton[active="true"] {
    background: #0284c7;
    color: #ffffff;
    border-color: #0284c7;
}
QPushButton#SideStageButton {
    text-align: left;
    background: transparent;
    color: #334155;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 8px 10px;
    min-height: 42px;
}
QPushButton#SideStageButton:hover {
    background: #f1f5f9;
    border-color: #dbe7ef;
}
QPushButton#SideStageButton[active="true"] {
    background: #eaf4fb;
    color: #0f172a;
    border-color: #9cd2ed;
}
QProgressBar {
    background: #e2e8f0;
    border: none;
    border-radius: 3px;
}
QProgressBar::chunk {
    background: #0284c7;
    border-radius: 3px;
}
QTableWidget, QTableView {
    background: transparent;
    alternate-background-color: transparent;
    color: #0f172a;
    selection-background-color: rgba(2, 132, 199, 55);
    selection-color: #0f172a;
    border: 1px solid rgba(148, 163, 184, 150);
    border-radius: 8px;
    gridline-color: rgba(100, 116, 139, 90);
}
QTableWidget::item, QTableView::item {
    background: rgba(255, 255, 255, 75);
    color: #1e293b;
    padding: 5px;
}
QTableWidget::item:selected, QTableView::item:selected {
    background: rgba(2, 132, 199, 55);
    color: #0f172a;
}
QListWidget, QTextEdit, QPlainTextEdit,
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: #ffffff;
    color: #0f172a;
    selection-background-color: #bae6fd;
    selection-color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 5px 7px;
}
QTableWidget:focus, QListWidget:focus, QTextEdit:focus,
QPlainTextEdit:focus, QLineEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #38bdf8;
}
QTableWidget::item:selected, QListWidget::item:selected {
    background: #dff2fc;
    color: #0f172a;
}
QTableWidget::item:alternate { background: rgba(255, 255, 255, 75); }
QHeaderView::section {
    background: rgba(226, 232, 240, 128);
    color: #334155;
    border: none;
    border-right: 1px solid #e2e8f0;
    border-bottom: 1px solid #e2e8f0;
    padding: 7px;
    font-weight: 700;
}
QHeaderView::section:vertical {
    background: rgba(226, 232, 240, 128);
    color: #334155;
}
QTableCornerButton::section {
    background: rgba(226, 232, 240, 128);
    border: none;
}
QListWidget::item {
    color: #1e293b;
    border-radius: 5px;
    padding: 6px;
}
QListWidget::item:hover { background: #f1f5f9; }
QListWidget::item:selected { background: #dff2fc; }
QComboBox::drop-down {
    width: 22px;
    border: none;
}
QComboBox QAbstractItemView {
    background: #ffffff;
    color: #0f172a;
    border: 1px solid #cbd5e1;
    selection-background-color: #dff2fc;
    selection-color: #0f172a;
    padding: 4px;
}
QComboBox QAbstractItemView::item {
    background: #ffffff;
    color: #0f172a;
    padding: 5px 8px;
}
QComboBox QAbstractItemView::item:selected {
    background: #dff2fc;
    color: #0f172a;
}
QCheckBox {
    color: #334155;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #94a3b8;
    border-radius: 4px;
    background: #ffffff;
}
QCheckBox::indicator:checked {
    background: #0284c7;
    border-color: #0284c7;
}
QScrollBar:vertical, QScrollBar:horizontal {
    background: transparent;
    border: none;
    margin: 0;
}
QScrollBar:vertical { width: 16px; }
QScrollBar:horizontal { height: 16px; }
QScrollBar:vertical, QScrollBar:horizontal {
    background: rgba(226, 232, 240, 190);
    border: 1px solid rgba(148, 163, 184, 130);
    border-radius: 8px;
}
QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
    background: #64748b;
    border: 1px solid #475569;
    border-radius: 7px;
    min-height: 48px;
    min-width: 48px;
    margin: 2px;
}
QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover { background: #0284c7; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }

"""

DARK_THEME = """
QMainWindow, QWidget#Canvas {
    background: transparent;
    color: #f1f5f9;
    font-family: "Segoe UI", "Inter", Arial, sans-serif;
    font-size: 13px;
}
QWidget { outline: none; }
QLabel { color: #e5edf7; }
QLabel#PageTitle {
    color: #f8fafc;
    font-size: 20px;
    font-weight: 700;
}
QLabel#Muted, QLabel[objectName="Muted"] {
    color: #a6b5c8;
    font-size: 12px;
}
QLabel#MetricText {
    color: #f8fafc;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 14px;
    font-weight: 700;
}
QFrame#TopBar {
    background: rgba(17, 24, 39, 245);
    border: 1px solid #273449;
    border-radius: 16px;
}
QScrollArea#PageScrollArea, QScrollArea#SidebarScrollArea {
    background: transparent;
    border: none;
}
QStackedWidget { background: transparent; }
QScrollArea#ResultsScrollArea {
    background: transparent;
    border: none;
}
QFrame#SideNav, QFrame#Card {
    background: rgba(17, 24, 39, 244);
    border: 1px solid #273449;
    border-radius: 14px;
}
QFrame#FeatureEngineeringCard {
    background: rgba(17, 24, 39, 204);
    border: 1px solid #273449;
    border-radius: 14px;
}
QFrame#WorkflowNav {
    background: transparent;
    border: none;
}
QFrame#ProgressCard, QFrame#LeakCard {
    background: #172033;
    border: 1px solid #273449;
    border-radius: 10px;
}
QFrame#GroupLegendPanel {
    background: rgba(15, 23, 42, 236);
    border: 1px solid #334155;
    border-radius: 10px;
}
QListWidget#GroupLegendList {
    background: transparent;
    border: none;
    color: #f1f5f9;
    padding: 2px;
}
QListWidget#GroupLegendList::item {
    color: #f1f5f9;
    padding: 4px 2px;
}
QFrame#StatCard {
    background: #111827;
    border: 1px solid #273449;
    border-radius: 12px;
}
QLabel#DatasetBadge {
    background: #172033;
    color: #d8e2ef;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 5px 9px;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 11px;
}
QFrame#SorSUBadge {
    background: #153247;
    border: 1px solid #285a73;
    border-radius: 9px;
}
QFrame#CICTBadge {
    background: #143934;
    border: 1px solid #285e57;
    border-radius: 9px;
}
QLabel#SorSULabel { color: #7dd3fc; font-weight: 700; }
QLabel#CICTLabel { color: #5eead4; font-weight: 700; }
QLabel#LeakTitle {
    color: #5eead4;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 10px;
    font-weight: 700;
}
QLabel#StatLabel {
    color: #f8fafc;
    font-size: 12px;
    font-weight: 700;
}
QLabel#StatValue {
    color: #f8fafc;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 24px;
    font-weight: 700;
}
QLabel#StatValuePrimary { color: #7dd3fc; }
QLabel#StatValueWarning { color: #fbbf24; }
QLabel#StatValueTeal { color: #5eead4; }
QPushButton {
    background: #1e293b;
    color: #f1f5f9;
    border: 1px solid #3a4a60;
    border-radius: 8px;
    padding: 7px 12px;
    font-weight: 600;
}
QPushButton:hover {
    background: #29384b;
    border-color: #55708c;
}
QPushButton:pressed { background: #334155; }
QPushButton:disabled {
    background: #172033;
    color: #64748b;
    border-color: #273449;
}
QPushButton[active="true"] {
    background: #0284c7;
    color: #ffffff;
    border-color: #38bdf8;
}
QPushButton#RailToggle {
    background: #1e293b;
    color: #dbe7f3;
    border: 1px solid #334155;
    border-radius: 8px;
    padding: 0;
}
QPushButton#WorkflowNavButton {
    background: #172033;
    color: #cbd5e1;
    border: 1px solid #273449;
    border-radius: 8px;
    padding: 6px 10px;
    font-family: "JetBrains Mono", "Consolas", monospace;
    font-size: 11px;
}
QPushButton#WorkflowNavButton[active="true"] {
    background: #38bdf8;
    color: #082f49;
    border-color: #38bdf8;
}
QPushButton#SideStageButton {
    text-align: left;
    background: transparent;
    color: #dbe7f3;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 8px 10px;
    min-height: 42px;
}
QPushButton#SideStageButton:hover {
    background: #1a2638;
    border-color: #2c4a64;
}
QPushButton#SideStageButton[active="true"] {
    background: #18304a;
    color: #f8fafc;
    border-color: #2e6388;
}
QProgressBar {
    background: #273449;
    border: none;
    border-radius: 3px;
}
QProgressBar::chunk {
    background: #38bdf8;
    border-radius: 3px;
}
QTableWidget, QTableView {
    background: transparent;
    alternate-background-color: transparent;
    color: #f1f5f9;
    selection-background-color: rgba(56, 189, 248, 75);
    selection-color: #ffffff;
    border: 1px solid rgba(100, 116, 139, 170);
    border-radius: 8px;
    gridline-color: rgba(148, 163, 184, 75);
}
QTableWidget::item, QTableView::item {
    background: rgba(15, 23, 42, 75);
    color: #e5edf7;
    padding: 5px;
}
QTableWidget::item:selected, QTableView::item:selected {
    background: rgba(56, 189, 248, 75);
    color: #ffffff;
}
QListWidget, QTextEdit, QPlainTextEdit,
QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: #0f172a;
    color: #f1f5f9;
    selection-background-color: #1e5a78;
    selection-color: #ffffff;
    border: 1px solid #3a4a60;
    border-radius: 8px;
    padding: 5px 7px;
}
QTableWidget:focus, QListWidget:focus, QTextEdit:focus,
QPlainTextEdit:focus, QLineEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #38bdf8;
}
QTableWidget::item:selected, QListWidget::item:selected {
    background: #1e5a78;
    color: #ffffff;
}
QTableWidget::item:alternate { background: rgba(15, 23, 42, 75); }
QHeaderView::section {
    background: rgba(30, 41, 59, 128);
    color: #f1f5f9;
    border: none;
    border-right: 1px solid #334155;
    border-bottom: 1px solid #334155;
    padding: 7px;
    font-weight: 700;
}
QHeaderView::section:vertical {
    background: rgba(30, 41, 59, 128);
    color: #f1f5f9;
}
QTableCornerButton::section {
    background: rgba(30, 41, 59, 128);
    border: none;
}
QListWidget::item {
    color: #e5edf7;
    border-radius: 5px;
    padding: 6px;
}
QListWidget::item:hover { background: #1a2638; }
QListWidget::item:selected { background: #1e5a78; color: #ffffff; }
QComboBox::drop-down {
    width: 22px;
    border: none;
}
QComboBox QAbstractItemView {
    background: #0f172a;
    color: #f1f5f9;
    border: 1px solid #3a4a60;
    selection-background-color: #1e5a78;
    selection-color: #ffffff;
    padding: 4px;
}
QCheckBox {
    color: #dbe7f3;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #64748b;
    border-radius: 4px;
    background: #0f172a;
}
QCheckBox::indicator:checked {
    background: #38bdf8;
    border-color: #38bdf8;
}
QScrollBar:vertical, QScrollBar:horizontal {
    background: transparent;
    border: none;
    margin: 0;
}
QScrollBar:vertical { width: 16px; }
QScrollBar:horizontal { height: 16px; }
QScrollBar:vertical, QScrollBar:horizontal {
    background: rgba(30, 41, 59, 220);
    border: 1px solid #475569;
    border-radius: 8px;
}
QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
    background: #94a3b8;
    border: 1px solid #cbd5e1;
    border-radius: 7px;
    min-height: 48px;
    min-width: 48px;
    margin: 2px;
}
QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover { background: #38bdf8; }
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal { background: transparent; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }

"""
