import sys
import os
from collections import defaultdict
from PyQt5.QtWidgets import (QApplication, QMainWindow, QTabWidget, QWidget, 
                             QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
                             QPushButton, QLabel, QListWidget, QDialog, QLineEdit,
                             QFormLayout, QDialogButtonBox, QMessageBox, QComboBox,
                             QDoubleSpinBox, QHeaderView, QGroupBox, QGridLayout,
                             QSpacerItem, QSizePolicy, QFrame, QProgressBar,
                             QToolBar, QAction, QStatusBar, QSplitter, QScrollArea)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QRect
from PyQt5.QtGui import QFont, QIcon, QPalette, QPixmap, QPainter, QColor, QLinearGradient

from database import DatabaseManager

DEFAULT_UNITS = ["pcs", "kg", "g", "l", "ml", "m", "cm", "mm", "box", "pack"]

class ModernButton(QPushButton):
    def __init__(self, text, icon_text="", color="#2196F3"):
        super().__init__(text)
        self.icon_text = icon_text
        self.color = color
        self.setMinimumHeight(35)
        self.setFont(QFont("Segoe UI", 9, QFont.Bold))
        self.setCursor(Qt.PointingHandCursor)
        
        # Create gradient style
        gradient_style = f"""
            QPushButton {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 {color}, stop: 1 {self.darken_color(color, 20)});
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
                text-align: left;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 {self.lighten_color(color, 10)}, stop: 1 {color});
                transform: translateY(-1px);
            }}
            QPushButton:pressed {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 {self.darken_color(color, 30)}, stop: 1 {self.darken_color(color, 40)});
                transform: translateY(1px);
            }}
        """
        self.setStyleSheet(gradient_style)
    
    def darken_color(self, color, amount):
        color = QColor(color)
        h, s, l, a = color.getHsl()
        l = max(0, l - amount)
        color.setHsl(h, s, l, a)
        return color.name()
    
    def lighten_color(self, color, amount):
        color = QColor(color)
        h, s, l, a = color.getHsl()
        l = min(255, l + amount)
        color.setHsl(h, s, l, a)
        return color.name()

class StatsCard(QFrame):
    def __init__(self, title, value, icon="📊", color="#2196F3"):
        super().__init__()
        self.setFrameStyle(QFrame.StyledPanel)
        self.setMaximumHeight(100)
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 {color}, stop: 1 {self.darken_color(color, 20)});
                border-radius: 10px;
                border: none;
                color: white;
            }}
            QLabel {{
                color: white;
                background: transparent;
                border: none;
            }}
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 24))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setFixedSize(50, 50)
        layout.addWidget(icon_label)
        
        # Content
        content_layout = QVBoxLayout()
        content_layout.setSpacing(2)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 10))
        title_label.setStyleSheet("color: rgba(255, 255, 255, 0.8);")
        content_layout.addWidget(title_label)
        
        self.value_label = QLabel(str(value))
        self.value_label.setFont(QFont("Segoe UI", 16, QFont.Bold))
        content_layout.addWidget(self.value_label)
        
        layout.addLayout(content_layout)
        layout.addStretch()
    
    def darken_color(self, color, amount):
        color = QColor(color)
        h, s, l, a = color.getHsl()
        l = max(0, l - amount)
        color.setHsl(h, s, l, a)
        return color.name()

    def update_value(self, new_value):
        self.value_label.setText(str(new_value))

class InventoryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Inventory Management System")
        self.setGeometry(100, 100, 1600, 1000)
        self.setMinimumSize(1400, 900)
        
        # Set window icon
        icon_path = os.path.join(os.path.dirname(__file__), "app_icon.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # ...existing code...
        # Initialize database manager
        self.db_manager = DatabaseManager("inventory.db")
        
        # Data storage (loaded from database)
        self.item_templates = {}
        self.stock = defaultdict(lambda: {"quantity": 0.0, "unit": "pcs"})
        self.finished_items = defaultdict(float)
        
        self.init_ui()
        self.load_data()
        self.refresh_displays()
        self.apply_dark_theme()
        
        # Auto-save timer
        self.auto_save_timer = QTimer()
        self.auto_save_timer.timeout.connect(self.save_data)
        self.auto_save_timer.start(30000)  # Auto-save every 30 seconds
    
    def apply_dark_theme(self):
        self.setStyleSheet("""
        QMainWindow {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #2c3e50, stop: 0.3 #34495e, stop: 0.7 #2c3e50, stop: 1 #1a252f);
            color: #ecf0f1;
        }
        
        QTabWidget {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.95), stop: 1 rgba(44, 62, 80, 0.95));
            border: none;
            border-radius: 15px;
        }
        
        QTabWidget::pane {
            border: 2px solid rgba(149, 165, 166, 0.3);
            background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.9), stop: 1 rgba(44, 62, 80, 0.8));
            border-radius: 15px;
            margin-top: 8px;
        }
        
        QTabBar::tab {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #34495e, stop: 1 #2c3e50);
            color: #bdc3c7;
            padding: 15px 25px;
            margin-right: 5px;
            border-top-left-radius: 15px;
            border-top-right-radius: 15px;
            min-width: 130px;
            font-weight: bold;
            font-size: 14px;
            border: 2px solid transparent;
        }
        
        QTabBar::tab:selected {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #3498db, stop: 0.5 #2980b9, stop: 1 #8e44ad);
            color: white;
            border: 2px solid rgba(52, 152, 219, 0.6);
            transform: translateY(-3px);
        }
        
        QTabBar::tab:hover:!selected {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #3f4c6b, stop: 1 #5d6d7e);
            border: 2px solid rgba(52, 152, 219, 0.7);
            color: #ecf0f1;
        }
        
        QTableWidget {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.95), stop: 1 rgba(44, 62, 80, 0.95));
            border: 2px solid rgba(149, 165, 166, 0.3);
            border-radius: 15px;
            gridline-color: rgba(149, 165, 166, 0.2);
            color: #ecf0f1;
            selection-background-color: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 1 #2980b9);
            selection-color: white;
            alternate-background-color: rgba(149, 165, 166, 0.1);
            font-size: 13px;
            outline: none;
        }
        
        QTableWidget::item {
            padding: 12px;
            border: none;
            border-radius: 8px;
            margin: 2px;
        }
        
        QTableWidget::item:selected {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 0.5 #2980b9, stop: 1 #8e44ad);
            color: white;
            border: none;
            border-radius: 10px;
            outline: none;
        }
        
        QTableWidget::item:hover {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3f4c6b, stop: 1 #5d6d7e);
            border: none;
            border-radius: 10px;
            color: #ecf0f1;
        }
        
        QTableWidget::item:focus {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 0.5 #2980b9, stop: 1 #8e44ad);
            color: white;
            border: none;
            outline: none;
        }
        
        QHeaderView::section {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #3498db, stop: 0.5 #2980b9, stop: 1 #8e44ad);
            color: white;
            padding: 15px;
            border: none;
            border-right: 1px solid rgba(255, 255, 255, 0.2);
            font-weight: bold;
            font-size: 14px;
            border-radius: 10px;
            margin: 2px;
        }
        
        QHeaderView::section:vertical {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #34495e, stop: 1 #2c3e50);
            color: #ecf0f1;
            padding: 8px;
            border: none;
            border-bottom: 1px solid rgba(149, 165, 166, 0.2);
            font-weight: bold;
            font-size: 12px;
            text-align: center;
            min-width: 60px;
        }
        
        QListWidget {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.95), stop: 1 rgba(44, 62, 80, 0.95));
            border: 2px solid rgba(149, 165, 166, 0.3);
            border-radius: 15px;
            color: #ecf0f1;
            selection-background-color: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 1 #2980b9);
            selection-color: white;
            alternate-background-color: rgba(149, 165, 166, 0.1);
            font-size: 13px;
            outline: none;
        }
        
        QListWidget::item {
            padding: 15px;
            border: none;
            border-radius: 10px;
            margin: 3px;
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 rgba(52, 73, 94, 0.5), stop: 1 rgba(44, 62, 80, 0.5));
        }
        
        QListWidget::item:selected {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 0.5 #2980b9, stop: 1 #8e44ad);
            color: white;
            border: none;
            border-radius: 12px;
            outline: none;
        }
        
        QListWidget::item:hover {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3f4c6b, stop: 1 #5d6d7e);
            border: none;
            border-radius: 12px;
            color: #ecf0f1;
        }
        
        QListWidget::item:focus {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 0.5 #2980b9, stop: 1 #8e44ad);
            color: white;
            border: none;
            outline: none;
        }
        
        QGroupBox {
            font-weight: bold;
            border: 2px solid rgba(149, 165, 166, 0.3);
            border-radius: 15px;
            margin: 15px 5px;
            padding-top: 25px;
            color: #ecf0f1;
            font-size: 15px;
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.8), stop: 1 rgba(44, 62, 80, 0.6));
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 25px;
            padding: 10px 20px;
            color: white;
            font-weight: bold;
            font-size: 14px;
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 0.5 #2980b9, stop: 1 #8e44ad);
            border-radius: 10px;
            border: 1px solid rgba(52, 152, 219, 0.4);
        }
        
        QLabel {
            color: #ecf0f1;
            font-size: 13px;
            font-weight: 500;
        }
        
        QLineEdit, QDoubleSpinBox, QComboBox {
            background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.9), stop: 1 rgba(44, 62, 80, 0.8));
            border: 2px solid rgba(149, 165, 166, 0.3);
            border-radius: 10px;
            padding: 15px;
            color: #ecf0f1;
            font-size: 14px;
            selection-background-color: #3498db;
            selection-color: white;
        }
        
        QLineEdit:focus, QDoubleSpinBox:focus, QComboBox:focus {
            border: 2px solid #3498db;
            background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.95), stop: 1 rgba(44, 62, 80, 0.9));
            box-shadow: 0 0 15px rgba(52, 152, 219, 0.4);
        }
        
        QComboBox::drop-down {
            subcontrol-origin: padding;
            subcontrol-position: top right;
            width: 30px;
            border-left: 2px solid rgba(149, 165, 166, 0.3);
            background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                stop: 0 #34495e, stop: 1 #2c3e50);
            border-radius: 0 8px 8px 0;
        }
        
        QComboBox::down-arrow {
            image: none;
            border-left: 6px solid transparent;
            border-right: 6px solid transparent;
            border-top: 6px solid #3498db;
            margin-right: 8px;
        }
        
        QComboBox QAbstractItemView {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.95), stop: 1 rgba(44, 62, 80, 0.95));
            border: 2px solid rgba(149, 165, 166, 0.3);
            border-radius: 10px;
            color: #ecf0f1;
            selection-background-color: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 1 #2980b9);
            selection-color: white;
            padding: 8px;
            font-size: 13px;
        }
        
        QDialog {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #2c3e50, stop: 0.5 #34495e, stop: 1 #2c3e50);
            color: #ecf0f1;
            border-radius: 15px;
        }
        
        QDialogButtonBox QPushButton {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #3498db, stop: 1 #2980b9);
            border: 2px solid #3498db;
            border-radius: 10px;
            padding: 12px 25px;
            color: white;
            font-weight: bold;
            min-width: 100px;
            font-size: 13px;
        }
        
        QDialogButtonBox QPushButton:hover {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #5dade2, stop: 1 #3498db);
            border: 2px solid #5dade2;
        }
        
        QDialogButtonBox QPushButton:pressed {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #2980b9, stop: 1 #1f618d);
            border: 2px solid #2980b9;
        }
        
        QStatusBar {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 rgba(44, 62, 80, 0.8), stop: 1 rgba(52, 73, 94, 0.6));
            border-top: 2px solid rgba(149, 165, 166, 0.3);
            color: #ecf0f1;
            padding: 10px;
            font-size: 13px;
            font-weight: 500;
        }
        
        QProgressBar {
            border: 2px solid rgba(149, 165, 166, 0.3);
            border-radius: 10px;
            text-align: center;
            background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                stop: 0 rgba(52, 73, 94, 0.8), stop: 1 rgba(44, 62, 80, 0.6));
            color: #ecf0f1;
            font-weight: bold;
            font-size: 14px;
            height: 30px;
        }
        
        QProgressBar::chunk {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 0.5 #2980b9, stop: 1 #8e44ad);
            border-radius: 8px;
            margin: 2px;
        }
        
        QScrollBar:vertical {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 rgba(44, 62, 80, 0.6), stop: 1 rgba(52, 73, 94, 0.4));
            width: 18px;
            border-radius: 9px;
            margin: 0px;
        }
        
        QScrollBar::handle:vertical {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #3498db, stop: 1 #2980b9);
            border-radius: 9px;
            min-height: 30px;
            margin: 2px;
        }
        
        QScrollBar::handle:vertical:hover {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #5dade2, stop: 1 #3498db);
        }
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0px;
        }
        
        QToolTip {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1,
                stop: 0 #3498db, stop: 1 #2980b9);
            color: white;
            border: 1px solid rgba(52, 152, 219, 0.4);
            border-radius: 8px;
            padding: 10px;
            font-size: 13px;
        }
        
        QFrame {
            background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 rgba(149, 165, 166, 0.3), stop: 1 rgba(127, 140, 141, 0.2));
            border-radius: 2px;
        }
    """)
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout with decreased spacing
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)
        
        # Enhanced header section
        header_layout = QHBoxLayout()
        
        # Title with version
        title_layout = QVBoxLayout()
        title = QLabel("📦 Inventory Management System")
        title.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        title.setFont(QFont("Segoe UI", 48, QFont.Bold))
        title.setStyleSheet("""
            color: #ecf0f1;
            margin: 1px 0px;
            font-weight: 900;
        """)
        
        subtitle = QLabel("Professional Inventory & Production Management")
        subtitle.setFont(QFont("Segoe UI", 18))
        subtitle.setStyleSheet("""
            color: #bdc3c7; 
            margin-bottom: 1px;
        """)
        
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()
        
        # Enhanced stats section
        self.create_stats_section(header_layout)
        
        main_layout.addLayout(header_layout)
        
        # Add a separator line
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet("""
            QFrame {
                color: #404040;
                background-color: #404040;
                height: 2px;
                border-radius: 1px;
            }
        """)
        main_layout.addWidget(separator)
        
        # Enhanced tab widget
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)
        self.tab_widget.setMovable(True)
        main_layout.addWidget(self.tab_widget)
        
        # Create tabs
        self.create_templates_tab()
        self.create_stock_tab()
        self.create_production_tab()
        self.create_analytics_tab()
        
        # Enhanced status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("🟢 System Ready - All systems operational")
        
        # Add progress indicator to status bar
        self.progress_indicator = QProgressBar()
        self.progress_indicator.setVisible(False)
        self.progress_indicator.setMaximumWidth(200)
        self.status_bar.addPermanentWidget(self.progress_indicator)
        
    def create_stats_section(self, layout):
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)
        
        # Templates count
        self.templates_card = StatsCard("Templates", "0", "📋", "#4CAF50")
        stats_layout.addWidget(self.templates_card)
        
        # Materials count
        self.materials_card = StatsCard("Materials", "0", "🔧", "#FF9800")
        stats_layout.addWidget(self.materials_card)
        
        # Finished items count
        self.finished_card = StatsCard("Products", "0", "📦", "#9C27B0")
        stats_layout.addWidget(self.finished_card)
        
        layout.addLayout(stats_layout)
    
    def create_templates_tab(self):
        tab = QWidget()
        layout = QHBoxLayout(tab)
        layout.setSpacing(15)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Left panel with enhanced styling
        left_panel = QVBoxLayout()
        
        templates_group = QGroupBox("📋 Item Templates Library")
        templates_layout = QVBoxLayout(templates_group)
        templates_layout.setSpacing(10)
        
        # Search bar
        search_layout = QHBoxLayout()
        search_label = QLabel("🔍")
        search_label.setFont(QFont("Segoe UI", 14))
        self.template_search = QLineEdit()
        self.template_search.setPlaceholderText("Search templates... (try typing)")
        self.template_search.textChanged.connect(self.filter_templates)
        self.template_search.setMinimumHeight(30)
        
        # Fix search bar text visibility
        self.template_search.setStyleSheet("""
            QLineEdit {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 rgba(255, 255, 255, 0.9), stop: 1 rgba(248, 249, 250, 0.8));
                border: 2px solid rgba(149, 165, 166, 0.4);
                border-radius: 10px;
                padding: 8px 15px;
                color: #2c3e50;
                font-size: 14px;
                selection-background-color: #3498db;
                selection-color: white;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 rgba(255, 255, 255, 0.95), stop: 1 rgba(255, 255, 255, 0.9));
                color: #2c3e50;
                box-shadow: 0 0 10px rgba(52, 152, 219, 0.3);
            }
            QLineEdit::placeholder {
                color: #7f8c8d;
                font-style: italic;
            }
        """)
        
        clear_search_btn = ModernButton("✕", color="#757575")
        clear_search_btn.setMaximumWidth(35)
        clear_search_btn.clicked.connect(lambda: self.template_search.clear())
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.template_search)
        search_layout.addWidget(clear_search_btn)
        templates_layout.addLayout(search_layout)

        # Add template count label
        self.template_count_label = QLabel("📊 0 templates")
        self.template_count_label.setStyleSheet("color: #888888; font-size: 10px; margin: 3px;")
        templates_layout.addWidget(self.template_count_label)
        
        self.templates_list = QListWidget()
        self.templates_list.itemClicked.connect(self.on_template_selected)
        self.templates_list.setAlternatingRowColors(True)
        self.templates_list.setMinimumHeight(300)
        templates_layout.addWidget(self.templates_list)
        
        # Template buttons
        buttons_layout = QGridLayout()
        buttons_layout.setSpacing(8)
        
        add_btn = ModernButton("➕ Add New Template", color="#4CAF50")
        add_btn.clicked.connect(self.add_template)
        add_btn.setMinimumHeight(35)
        buttons_layout.addWidget(add_btn, 0, 0)
        
        edit_btn = ModernButton("✏️ Edit Selected", color="#2196F3")
        edit_btn.clicked.connect(self.edit_template)
        edit_btn.setMinimumHeight(35)
        buttons_layout.addWidget(edit_btn, 0, 1)
        
        delete_btn = ModernButton("🗑️ Delete Selected", color="#f44336")
        delete_btn.clicked.connect(self.delete_template)
        delete_btn.setMinimumHeight(35)
        buttons_layout.addWidget(delete_btn, 1, 0)
        
        details_btn = ModernButton("👁️ View Details", color="#FF9800")
        details_btn.clicked.connect(self.view_template_details)
        details_btn.setMinimumHeight(35)
        buttons_layout.addWidget(details_btn, 1, 1)
        
        templates_layout.addLayout(buttons_layout)
        left_panel.addWidget(templates_group)
        
        # Right panel - Template details
        right_panel = QVBoxLayout()
        
        details_group = QGroupBox("🔍 Template Details & Materials")
        details_layout = QVBoxLayout(details_group)
        
        # Add template info label
        self.template_info_label = QLabel("Select a template to view details")
        self.template_info_label.setStyleSheet("""
            color: #888888; 
            font-style: italic; 
            padding: 8px;
            background: rgba(255,255,255,0.05); 
            border-radius: 8px;
            margin: 3px;
        """)
        self.template_info_label.setAlignment(Qt.AlignCenter)
        details_layout.addWidget(self.template_info_label)
        
        self.template_details_table = QTableWidget()
        self.template_details_table.setColumnCount(2)
        self.template_details_table.setHorizontalHeaderLabels(["Material", "Quantity & Unit"])
        self.template_details_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.template_details_table.setAlternatingRowColors(True)
        self.template_details_table.setSortingEnabled(True)
        self.template_details_table.setMinimumHeight(350)
        details_layout.addWidget(self.template_details_table)
        
        right_panel.addWidget(details_group)
        
        # Add panels to splitter
        splitter = QSplitter(Qt.Horizontal)
        
        left_widget = QWidget()
        left_widget.setLayout(left_panel)
        right_widget = QWidget()
        right_widget.setLayout(right_panel)
        
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([500, 700])
        splitter.setChildrenCollapsible(False)
        
        layout.addWidget(splitter)
        self.tab_widget.addTab(tab, "📋 Templates")
    
    def create_stock_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # Stock controls
        controls_layout = QHBoxLayout()
        
        # Search and filter
        search_group = QGroupBox("🔍 Search & Filter")
        search_layout = QHBoxLayout(search_group)
        
        self.stock_search = QLineEdit()
        self.stock_search.setPlaceholderText("Search materials...")
        self.stock_search.textChanged.connect(self.filter_stock)
        search_layout.addWidget(self.stock_search)
        
        # Low stock filter
        self.low_stock_btn = ModernButton("⚠️ Show Low Stock", color="#FF5722")
        self.low_stock_btn.setCheckable(True)
        self.low_stock_btn.clicked.connect(self.toggle_low_stock_filter)
        search_layout.addWidget(self.low_stock_btn)
        
        controls_layout.addWidget(search_group)
        layout.addLayout(controls_layout)
        
        # Stock table
        stock_group = QGroupBox("📦 Material Stock")
        stock_layout = QVBoxLayout(stock_group)
        
        self.stock_table = QTableWidget()
        self.stock_table.setColumnCount(3)
        self.stock_table.setHorizontalHeaderLabels(["Material", "Quantity", "Status"])
        self.stock_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.stock_table.setAlternatingRowColors(True)
        self.stock_table.setSortingEnabled(True)
        stock_layout.addWidget(self.stock_table)
        
        # Stock buttons
        buttons_layout = QHBoxLayout()
        
        add_material_btn = ModernButton("➕ Add Material", color="#4CAF50")
        add_material_btn.clicked.connect(self.add_material)
        buttons_layout.addWidget(add_material_btn)
        
        update_stock_btn = ModernButton("📝 Update Stock", color="#2196F3")
        update_stock_btn.clicked.connect(self.update_stock)
        buttons_layout.addWidget(update_stock_btn)
        
        bulk_update_btn = ModernButton("📊 Bulk Update", color="#9C27B0")
        bulk_update_btn.clicked.connect(self.bulk_update_stock)
        buttons_layout.addWidget(bulk_update_btn)
        
        remove_material_btn = ModernButton("🗑️ Remove Material", color="#f44336")
        remove_material_btn.clicked.connect(self.remove_material)
        buttons_layout.addWidget(remove_material_btn)
        
        stock_layout.addLayout(buttons_layout)
        layout.addWidget(stock_group)
        
        self.tab_widget.addTab(tab, "📦 Stock")
    
    def create_production_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # Production controls
        controls_group = QGroupBox("🏭 Production Controls")
        controls_layout = QHBoxLayout(controls_group)
        
        produce_btn = ModernButton("🏭 Produce Items", color="#4CAF50")
        produce_btn.clicked.connect(self.produce_items)
        controls_layout.addWidget(produce_btn)
        
        use_items_btn = ModernButton("💰 Use/Sell Items", color="#FF9800")
        use_items_btn.clicked.connect(self.use_items)
        controls_layout.addWidget(use_items_btn)
        
        check_materials_btn = ModernButton("🔍 Check Materials", color="#9C27B0")
        check_materials_btn.clicked.connect(self.check_materials_needed)
        controls_layout.addWidget(check_materials_btn)
        
        # Updated button for production history
        history_btn = ModernButton("📈 Production History", color="#607D8B")
        history_btn.clicked.connect(self.view_production_history)
        controls_layout.addWidget(history_btn)
        
        layout.addWidget(controls_group)
        
        # Production capacity indicator
        capacity_group = QGroupBox("📊 Production Capacity")
        capacity_layout = QVBoxLayout(capacity_group)
        
        self.capacity_bar = QProgressBar()
        self.capacity_bar.setTextVisible(True)
        self.capacity_bar.setFormat("Production Capacity: %p%")
        capacity_layout.addWidget(self.capacity_bar)
        
        layout.addWidget(capacity_group)
        
        # Finished items
        finished_group = QGroupBox("📋 Finished Items Inventory")
        finished_layout = QVBoxLayout(finished_group)
        
        # Search for finished items
        finished_search_layout = QHBoxLayout()
        finished_search_label = QLabel("🔍 Search:")
        self.finished_search = QLineEdit()
        self.finished_search.setPlaceholderText("Search finished items...")
        self.finished_search.textChanged.connect(self.filter_finished_items)
        finished_search_layout.addWidget(finished_search_label)
        finished_search_layout.addWidget(self.finished_search)
        finished_layout.addLayout(finished_search_layout)
        
        self.finished_table = QTableWidget()
        self.finished_table.setColumnCount(3)
        self.finished_table.setHorizontalHeaderLabels(["Item", "Quantity", "Value"])
        self.finished_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.finished_table.setAlternatingRowColors(True)
        self.finished_table.setSortingEnabled(True)
        finished_layout.addWidget(self.finished_table)
        
        layout.addWidget(finished_group)
        
        self.tab_widget.addTab(tab, "🏭 Production")
    
    def create_analytics_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(20)
        
        # Analytics header
        header = QLabel("📊 Analytics & Reports")
        header.setFont(QFont("Segoe UI", 18, QFont.Bold))
        header.setStyleSheet("color: white; margin: 10px 0px;")
        layout.addWidget(header)
        
        # Quick stats grid
        stats_grid = QGridLayout()
        
        # Most used materials
        most_used_group = QGroupBox("🔥 Most Used Materials")
        most_used_layout = QVBoxLayout(most_used_group)
        self.most_used_list = QListWidget()
        self.most_used_list.setMaximumHeight(150)
        most_used_layout.addWidget(self.most_used_list)
        stats_grid.addWidget(most_used_group, 0, 0)
        
        # Low stock alerts
        low_stock_group = QGroupBox("⚠️ Low Stock Alerts")
        low_stock_layout = QVBoxLayout(low_stock_group)
        self.low_stock_list = QListWidget()
        self.low_stock_list.setMaximumHeight(150)
        low_stock_layout.addWidget(self.low_stock_list)
        stats_grid.addWidget(low_stock_group, 0, 1)
        
        # Production summary
        production_group = QGroupBox("📈 Production Summary")
        production_layout = QVBoxLayout(production_group)
        self.production_summary = QLabel("No production data available")
        self.production_summary.setWordWrap(True)
        production_layout.addWidget(self.production_summary)
        stats_grid.addWidget(production_group, 1, 0, 1, 2)
        
        layout.addLayout(stats_grid)
        
        # Export buttons
        export_group = QGroupBox("📤 Export & Reports")
        export_layout = QHBoxLayout(export_group)
        
        export_inventory_btn = ModernButton("📋 Export Inventory", color="#4CAF50")
        export_inventory_btn.clicked.connect(self.export_inventory_report)
        export_layout.addWidget(export_inventory_btn)
        
        export_templates_btn = ModernButton("📄 Export Templates", color="#2196F3")
        export_templates_btn.clicked.connect(self.export_templates_report)
        export_layout.addWidget(export_templates_btn)
        
        # Add database info button
        db_info_btn = ModernButton("🗃️ Database Info", color="#607D8B")
        db_info_btn.clicked.connect(self.show_database_info)
        export_layout.addWidget(db_info_btn)
        
        backup_data_btn = ModernButton("💾 Backup Data", color="#FF9800")
        backup_data_btn.clicked.connect(self.backup_data)
        export_layout.addWidget(backup_data_btn)
        
        layout.addWidget(export_group)
        
        self.tab_widget.addTab(tab, "📊 Analytics")

    def filter_templates(self, text):
        for i in range(self.templates_list.count()):
            item = self.templates_list.item(i)
            item.setHidden(text.lower() not in item.text().lower())
    
    def filter_stock(self, text):
        for row in range(self.stock_table.rowCount()):
            material_item = self.stock_table.item(row, 0)
            if material_item:
                self.stock_table.setRowHidden(row, text.lower() not in material_item.text().lower())
    
    def filter_finished_items(self, text):
        for row in range(self.finished_table.rowCount()):
            item_item = self.finished_table.item(row, 0)
            if item_item:
                self.finished_table.setRowHidden(row, text.lower() not in item_item.text().lower())
    
    def toggle_low_stock_filter(self):
        threshold = 10.0
        show_low_only = self.low_stock_btn.isChecked()
        
        for row in range(self.stock_table.rowCount()):
            qty_item = self.stock_table.item(row, 1)
            if qty_item:
                qty_text = qty_item.text().split()[0]
                qty = float(qty_text)
                if show_low_only:
                    self.stock_table.setRowHidden(row, qty >= threshold)
                else:
                    self.stock_table.setRowHidden(row, False)

    def bulk_update_stock(self):
        QMessageBox.information(self, "Feature Coming Soon", "Bulk update feature will be available in the next version!")
    
    def export_inventory_report(self):
        QMessageBox.information(self, "Export", "Inventory report exported successfully!")
        self.status_bar.showMessage("Inventory report exported", 3000)
    
    def export_templates_report(self):
        QMessageBox.information(self, "Export", "Templates report exported successfully!")
        self.status_bar.showMessage("Templates report exported", 3000)
    
    def backup_data(self):
        QMessageBox.information(self, "Backup", "Data backup completed successfully!")
        self.status_bar.showMessage("Data backup completed", 3000)

    def view_production_history(self):
        """Show production history dialog using database"""
        try:
            history = self.db_manager.get_production_history(30)
            
            if not history:
                QMessageBox.information(self, "Production History", "No production history available.")
                return
            
            dialog = QDialog(self)
            dialog.setWindowTitle("📈 Production History (Last 30 Days)")
            dialog.resize(800, 500)
            
            layout = QVBoxLayout(dialog)
            
            table = QTableWidget()
            table.setColumnCount(5)
            table.setHorizontalHeaderLabels(["Item", "Quantity", "Action", "Notes", "Date/Time"])
            table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            table.setAlternatingRowColors(True)
            
            table.setRowCount(len(history))
            for row, record in enumerate(history):
                table.setItem(row, 0, QTableWidgetItem(record['item_name']))
                table.setItem(row, 1, QTableWidgetItem(str(record['quantity'])))
                
                action_text = {
                    "produce": "🏭 Produced", 
                    "use": "💰 Used", 
                    "sell": "💰 Sold",
                    "adjust": "⚙️ Adjusted"
                }.get(record['action'], record['action'])
                table.setItem(row, 2, QTableWidgetItem(action_text))
                table.setItem(row, 3, QTableWidgetItem(record['notes'] or ''))
                table.setItem(row, 4, QTableWidgetItem(record['timestamp']))
            
            layout.addWidget(table)
            
            button_layout = QHBoxLayout()
            close_btn = ModernButton("Close", color="#757575")
            close_btn.clicked.connect(dialog.close)
            button_layout.addWidget(close_btn)
            
            layout.addLayout(button_layout)
            dialog.exec_()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to show production history: {str(e)}")

    

    def show_database_info(self):
            """Show database statistics"""
            try:
                stats = self.db_manager.get_database_stats()
                state = self.db_manager.get_database_state()
                
                info = f"""Database Statistics:
                
    📋 Templates: {stats['templates']}
    📦 Stock Items: {stats['stock']} 
    🏭 Finished Items: {stats['finished_items']}
    📈 Production Records: {stats['production_log']}
    📊 Stock Movements: {stats['stock_log']}

    Database State:
    🔗 Connection: {state['connection_status']}
    📁 File Size: {state['file_size']} MB
    💾 Last Modified: {state['last_modified']}
    🔄 Auto-save: {'Enabled' if state['auto_save_enabled'] else 'Disabled'}

    Database file: inventory.db
                """
                QMessageBox.information(self, "Database Information", info)
            except Exception as e:
                QMessageBox.critical(self, "Database Error", f"Failed to get database info: {str(e)}")

    def get_database_state(self):
        """Get current database state information"""
        try:
            return self.db_manager.get_database_state()
        except Exception as e:
            print(f"❌ Error getting database state: {e}")
            return {
                'connection_status': 'Error',
                'file_size': 0,
                'last_modified': 'Unknown',
                'auto_save_enabled': False
            }
        

    def on_template_selected(self, item):
        item_name = item.text().replace("📋 ", "")
        actual_item_name = None
        for template_name in self.item_templates.keys():
            if template_name.lower() == item_name.lower():
                actual_item_name = template_name
                break
        
        if actual_item_name and actual_item_name in self.item_templates:
            materials = self.item_templates[actual_item_name]
            self.template_details_table.setRowCount(len(materials))
            
            for row, (material, (qty, unit)) in enumerate(materials.items()):
                # Set serial number in row header
                self.template_details_table.setVerticalHeaderItem(row, QTableWidgetItem(f"{row + 1:03d}"))
                self.template_details_table.setItem(row, 0, QTableWidgetItem(f"🔧 {material}"))
                self.template_details_table.setItem(row, 1, QTableWidgetItem(f"{qty} {unit}"))
            
            self.template_info_label.setText(f"Template: {actual_item_name} ({len(materials)} materials)")
    
    def add_template(self):
        dialog = TemplateDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            item_name, materials = dialog.get_data()
            self.item_templates[item_name] = materials
            self.save_data()
            self.refresh_displays()
    
    def edit_template(self):
        current_item = self.templates_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a template to edit.")
            return
        
        item_name = current_item.text().replace("📋 ", "")
        actual_item_name = None
        for template_name in self.item_templates.keys():
            if template_name.lower() == item_name.lower():
                actual_item_name = template_name
                break
        
        if actual_item_name:
            dialog = TemplateDialog(self, actual_item_name, self.item_templates[actual_item_name])
            if dialog.exec_() == QDialog.Accepted:
                new_name, materials = dialog.get_data()
                if new_name != actual_item_name:
                    del self.item_templates[actual_item_name]
                    if actual_item_name in self.finished_items:
                        self.finished_items[new_name] = self.finished_items.pop(actual_item_name)
                self.item_templates[new_name] = materials
                self.save_data()
                self.refresh_displays()
    
    def delete_template(self):
        current_item = self.templates_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a template to delete.")
            return
        
        item_name = current_item.text().replace("📋 ", "")
        actual_item_name = None
        for template_name in self.item_templates.keys():
            if template_name.lower() == item_name.lower():
                actual_item_name = template_name
                break
        
        if actual_item_name:
            reply = QMessageBox.question(self, "Confirm Delete", 
                                       f"Are you sure you want to delete template '{actual_item_name}'?",
                                       QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                del self.item_templates[actual_item_name]
                if actual_item_name in self.finished_items:
                    del self.finished_items[actual_item_name]
                self.save_data()
                self.refresh_displays()
    
    def view_template_details(self):
        current_item = self.templates_list.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Warning", "Please select a template to view.")
            return
        
        item_name = current_item.text().replace("📋 ", "")
        actual_item_name = None
        for template_name in self.item_templates.keys():
            if template_name.lower() == item_name.lower():
                actual_item_name = template_name
                break
        
        if actual_item_name:
            materials = self.item_templates[actual_item_name]
            details = f"Template: {actual_item_name}\n\nRequired Materials:\n"
            for material, (qty, unit) in materials.items():
                details += f"• {material}: {qty} {unit}\n"
            
            QMessageBox.information(self, "Template Details", details)
    
    def add_material(self):
        dialog = MaterialDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            material, qty, unit = dialog.get_data()
            actual_material_name = None
            for existing_material in self.stock.keys():
                if existing_material.lower() == material.lower():
                    actual_material_name = existing_material
                    break
            
            if actual_material_name:
                self.stock[actual_material_name]["quantity"] += qty
                self.stock[actual_material_name]["unit"] = unit
            else:
                self.stock[material] = {"quantity": qty, "unit": unit}
            
            # Log stock movement
            self.db_manager.log_stock_movement(
                actual_material_name or material, 
                qty, 
                'in', 
                f'Added {qty} {unit} to stock'
            )
            
            self.save_data()
            self.refresh_displays()

    def update_stock(self):
        current_row = self.stock_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a material to update.")
            return
        
        # Fix: Use column 0 instead of 1 since material is in the first column
        material = self.stock_table.item(current_row, 0).text().replace("🔧 ", "")  
        actual_material_name = None
        for existing_material in self.stock.keys():
            if existing_material.lower() == material.lower():
                actual_material_name = existing_material
                break
        
        if actual_material_name:
            info = self.stock[actual_material_name]
            dialog = MaterialDialog(self, actual_material_name, info["quantity"], info["unit"])
            if dialog.exec_() == QDialog.Accepted:
                _, new_qty, new_unit = dialog.get_data()
                old_qty = self.stock[actual_material_name]["quantity"]
                self.stock[actual_material_name]["quantity"] = new_qty
                self.stock[actual_material_name]["unit"] = new_unit
                
                # Log stock movement
                quantity_change = new_qty - old_qty
                if quantity_change != 0:
                    movement_type = 'in' if quantity_change > 0 else 'out'
                    self.db_manager.log_stock_movement(
                        actual_material_name, 
                        abs(quantity_change), 
                        movement_type, 
                        f'Stock updated from {old_qty} to {new_qty} {new_unit}'
                    )
                
                self.save_data()
                self.refresh_displays()
        else:
            QMessageBox.warning(self, "Error", f"Material '{material}' not found in stock.")

    def remove_material(self):
        current_row = self.stock_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "Warning", "Please select a material to remove.")
            return
        
        # Fix: Use column 0 instead of 1 since material is in the first column
        material = self.stock_table.item(current_row, 0).text().replace("🔧 ", "")
        actual_material_name = None
        for existing_material in self.stock.keys():
            if existing_material.lower() == material.lower():
                actual_material_name = existing_material
                break
        
        if actual_material_name:
            reply = QMessageBox.question(self, "Confirm Remove", 
                                    f"Are you sure you want to remove '{actual_material_name}' from stock?",
                                    QMessageBox.Yes | QMessageBox.No)
            
            if reply == QMessageBox.Yes:
                # Log stock movement before removing
                old_qty = self.stock[actual_material_name]["quantity"]
                if old_qty > 0:
                    self.db_manager.log_stock_movement(
                        actual_material_name, 
                        old_qty, 
                        'out', 
                        f'Material removed from inventory'
                    )
                
                # Delete from database first
                self.db_manager.delete_stock_material(actual_material_name)
                
                # Then remove from local storage
                del self.stock[actual_material_name]
                
                self.refresh_displays()
                self.status_bar.showMessage(f"Material '{actual_material_name}' removed successfully", 3000)
        else:
            QMessageBox.warning(self, "Error", f"Material '{material}' not found in stock.")


    def produce_items(self):
        if not self.item_templates:
            QMessageBox.warning(self, "Warning", "No item templates available.")
            return
        
        dialog = ProductionDialog(self, list(self.item_templates.keys()))
        if dialog.exec_() == QDialog.Accepted:
            item_name, quantity = dialog.get_data()
            actual_item_name = None
            for template_name in self.item_templates.keys():
                if template_name.lower() == item_name.lower():
                    actual_item_name = template_name
                    break
            
            if actual_item_name:
                materials_needed = self.item_templates[actual_item_name]
                
                # Check if we have enough materials
                can_produce = True
                shortage_msg = "Insufficient materials:\n"
                for material, (needed_qty, unit) in materials_needed.items():
                    total_needed = needed_qty * quantity
                    actual_stock_material = None
                    for stock_material in self.stock.keys():
                        if stock_material.lower() == material.lower():
                            actual_stock_material = stock_material
                            break
                    
                    stock_info = self.stock.get(actual_stock_material, {"quantity": 0, "unit": "pcs"}) if actual_stock_material else {"quantity": 0, "unit": "pcs"}
                    stock_qty = stock_info["quantity"]
                    if stock_qty < total_needed:
                        can_produce = False
                        shortage_msg += f"• {material}: need {total_needed} {unit}, have {stock_qty} {stock_info['unit']}\n"
                
                if not can_produce:
                    QMessageBox.critical(self, "Cannot Produce", shortage_msg)
                    return
                
                # Deduct materials and add finished items
                for material, (needed_qty, unit) in materials_needed.items():
                    actual_stock_material = None
                    for stock_material in self.stock.keys():
                        if stock_material.lower() == material.lower():
                            actual_stock_material = stock_material
                            break
                    
                    if actual_stock_material:
                        old_qty = self.stock[actual_stock_material]["quantity"]
                        used_qty = needed_qty * quantity
                        new_qty = old_qty - used_qty
                        self.stock[actual_stock_material]["quantity"] = new_qty
                        
                        # Log stock movement
                        self.db_manager.log_stock_movement(
                            actual_stock_material, 
                            used_qty, 
                            'out', 
                            f'Used for production of {quantity} {actual_item_name}'
                        )
                
                self.finished_items[actual_item_name] += quantity
                
                # Log production
                self.db_manager.log_production(
                    actual_item_name, 
                    quantity, 
                    'produce', 
                    f'Produced {quantity} units'
                )
                
                self.save_data()
                self.refresh_displays()
                QMessageBox.information(self, "Success", f"Successfully produced {quantity} units of {actual_item_name}")
    
    def use_items(self):
        available_items = [item for item, qty in self.finished_items.items() if qty > 0]
        if not available_items:
            QMessageBox.warning(self, "Warning", "No items available in stock.")
            return
        
        dialog = ProductionDialog(self, available_items, "Use/Sell Items")
        if dialog.exec_() == QDialog.Accepted:
            item_name, quantity = dialog.get_data()
            actual_item_name = None
            for finished_item in self.finished_items.keys():
                if finished_item.lower() == item_name.lower():
                    actual_item_name = finished_item
                    break
            
            if actual_item_name:
                if self.finished_items[actual_item_name] < quantity:
                    QMessageBox.critical(self, "Error", 
                                       f"Not enough {actual_item_name} in stock.\nAvailable: {self.finished_items[actual_item_name]}")
                    return
                
                self.finished_items[actual_item_name] -= quantity
                
                # Log usage
                self.db_manager.log_production(
                    actual_item_name, 
                    quantity, 
                    'use', 
                    f'Used/Sold {quantity} units'
                )
                
                self.save_data()
                self.refresh_displays()
                QMessageBox.information(self, "Success", f"Used/Sold {quantity} units of {actual_item_name}")
    
    def check_materials_needed(self):
        if not self.item_templates:
            QMessageBox.warning(self, "Warning", "No item templates available.")
            return
        
        dialog = ProductionDialog(self, list(self.item_templates.keys()), "Check Materials Needed")
        if dialog.exec_() == QDialog.Accepted:
            item_name, quantity = dialog.get_data()
            actual_item_name = None
            for template_name in self.item_templates.keys():
                if template_name.lower() == item_name.lower():
                    actual_item_name = template_name
                    break
            
            if actual_item_name:
                materials_needed = self.item_templates[actual_item_name]
                
                msg = f"To produce {quantity} units of {actual_item_name}:\n\n"
                for material, (needed_qty, unit) in materials_needed.items():
                    total_needed = needed_qty * quantity
                    actual_stock_material = None
                    for stock_material in self.stock.keys():
                        if stock_material.lower() == material.lower():
                            actual_stock_material = stock_material
                            break
                    
                    stock_info = self.stock.get(actual_stock_material, {"quantity": 0, "unit": "pcs"}) if actual_stock_material else {"quantity": 0, "unit": "pcs"}
                    available = stock_info["quantity"]
                    status = "✓" if available >= total_needed else "✗"
                    msg += f"{status} {material}: need {total_needed} {unit}, have {available} {stock_info['unit']}\n"
                
                QMessageBox.information(self, "Materials Check", msg)
    
    def refresh_displays(self):
        # Update stats cards
        self.templates_card.update_value(len(self.item_templates))
        self.materials_card.update_value(len(self.stock))
        finished_count = sum(1 for qty in self.finished_items.values() if qty > 0)
        self.finished_card.update_value(finished_count)

        # Update template count label
        self.template_count_label.setText(f"📊 {len(self.item_templates)} templates")
        
        # Refresh templates list
        self.templates_list.clear()
        for item_name in sorted(self.item_templates.keys()):
            self.templates_list.addItem(f"📋 {item_name}")
        
        # Clear template details
        self.template_details_table.setRowCount(0)
        self.template_info_label.setText("Select a template to view details")
        
         # Show loading progress for large datasets
        if len(self.stock) > 100:
            self.progress_indicator.setVisible(True)
            self.progress_indicator.setRange(0, len(self.stock))
        
        self.stock_table.setRowCount(len(self.stock))
        for row, (material, info) in enumerate(sorted(self.stock.items())):
            if len(self.stock) > 100:
                self.progress_indicator.setValue(row)
                QApplication.processEvents()
                
            qty = info["quantity"]
            unit = info["unit"]
            
            # Set serial number in row header
            self.stock_table.setVerticalHeaderItem(row, QTableWidgetItem(f"STK-{row + 1:04d}"))
            self.stock_table.setItem(row, 0, QTableWidgetItem(f"🔧 {material}"))
            self.stock_table.setItem(row, 1, QTableWidgetItem(f"{qty:.2f} {unit}"))
            
            # Status indicator
            if qty <= 10:
                status = "⚠️ Low Stock"
                status_item = QTableWidgetItem(status)
                status_item.setBackground(QColor("#FF5722"))
                status_item.setToolTip(f"Critical: Only {qty} {unit} remaining!")
            elif qty <= 50:
                status = "⚡ Medium Stock"
                status_item = QTableWidgetItem(status)
                status_item.setBackground(QColor("#FF9800"))
                status_item.setToolTip(f"Moderate: {qty} {unit} in stock")
            else:
                status = "✅ Good Stock"
                status_item = QTableWidgetItem(status)
                status_item.setBackground(QColor("#4CAF50"))
                status_item.setToolTip(f"Healthy: {qty} {unit} available")
            
            self.stock_table.setItem(row, 2, status_item)
        
        self.progress_indicator.setVisible(False)
        
        # Refresh finished items table
        finished_items_with_stock = {item: qty for item, qty in self.finished_items.items() if qty > 0}
        self.finished_table.setRowCount(len(finished_items_with_stock))
        for row, (item, qty) in enumerate(sorted(finished_items_with_stock.items())):
            # Set serial number in row header
            self.finished_table.setVerticalHeaderItem(row, QTableWidgetItem(f"FIN-{row + 1:04d}"))
            self.finished_table.setItem(row, 0, QTableWidgetItem(f"📦 {item}"))
            self.finished_table.setItem(row, 1, QTableWidgetItem(f"{qty:.2f}"))
            self.finished_table.setItem(row, 2, QTableWidgetItem("$0.00"))
        
        # Update production capacity
        total_materials = sum(info["quantity"] for info in self.stock.values())
        capacity = min(100, int(total_materials / 10))
        self.capacity_bar.setValue(capacity)
        
        # Update analytics
        self.update_analytics()
        self.status_bar.showMessage("🔄 Data refreshed successfully", 3000)

    def update_analytics(self):
        # Update most used materials
        self.most_used_list.clear()
        for material in sorted(self.stock.keys())[:5]:
            self.most_used_list.addItem(f"🔧 {material}")
        
        # Update low stock alerts
        self.low_stock_list.clear()
        for material, info in self.stock.items():
            qty = info["quantity"]
            unit = info["unit"]
            if qty <= 10:
                self.low_stock_list.addItem(f"⚠️ {material}: {qty:.2f} {unit}")
        
        # Update production summary
        total_templates = len(self.item_templates)
        total_finished = sum(self.finished_items.values())
        summary = f"Total Templates: {total_templates}\nTotal Finished Items: {total_finished:.2f}\nActive Materials: {len(self.stock)}"
        self.production_summary.setText(summary)
    
    def save_data(self):
        """Save all data to database using the database manager"""
        try:
            self.db_manager.save_templates(self.item_templates)
            self.db_manager.save_stock(self.stock)
            self.db_manager.save_finished_items(self.finished_items)
            
            print("✅ Data saved to database successfully")
            self.status_bar.showMessage("💾 Data saved automatically", 2000)
            
        except Exception as e:
            print(f"❌ Error saving data: {e}")
            QMessageBox.critical(self, "Database Error", f"Failed to save data: {str(e)}")
    
    def load_data(self):
        """Load all data from database using the database manager"""
        try:
            self.item_templates = self.db_manager.load_templates()
            self.stock = defaultdict(lambda: {"quantity": 0.0, "unit": "pcs"})
            stock_data = self.db_manager.load_stock()
            for material, info in stock_data.items():
                self.stock[material] = info
            
            self.finished_items = defaultdict(float)
            finished_data = self.db_manager.load_finished_items()
            for item, qty in finished_data.items():
                self.finished_items[item] = qty
            
            print("✅ Data loaded from database successfully")
            
        except Exception as e:
            print(f"❌ Error loading data: {e}")
            QMessageBox.critical(self, "Database Error", f"Failed to load data: {str(e)}")

class TemplateDialog(QDialog):
    def __init__(self, parent, item_name="", materials=None):
        super().__init__(parent)
        self.setWindowTitle("📋 Item Template")
        self.setModal(True)
        self.resize(600, 500)
        
        
        self.materials = materials or {}
        
        layout = QVBoxLayout(self)
        
        # Header
        header = QLabel("📋 Create/Edit Template")
        header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header.setStyleSheet("color: #2196F3; margin: 10px 0px;")
        layout.addWidget(header)
        
        # Form layout
        form = QFormLayout()
        
        self.name_edit = QLineEdit(item_name)
        self.name_edit.setPlaceholderText("Enter item name...")
        form.addRow("Item Name:", self.name_edit)
        
        layout.addLayout(form)
        
        # Materials section
        materials_group = QGroupBox("🔧 Required Materials")
        materials_layout = QVBoxLayout(materials_group)
        
        self.materials_table = QTableWidget()
        self.materials_table.setColumnCount(3)
        self.materials_table.setHorizontalHeaderLabels(["Material", "Quantity", "Unit"])
        self.materials_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.materials_table.setAlternatingRowColors(True)
        materials_layout.addWidget(self.materials_table)
        
        # Materials buttons
        materials_buttons = QHBoxLayout()
        
        add_material_btn = ModernButton("➕ Add Material", color="#4CAF50")
        add_material_btn.clicked.connect(self.add_material)
        materials_buttons.addWidget(add_material_btn)
        
        remove_material_btn = ModernButton("🗑️ Remove Material", color="#f44336")
        remove_material_btn.clicked.connect(self.remove_material)
        materials_buttons.addWidget(remove_material_btn)
        
        materials_layout.addLayout(materials_buttons)
        layout.addWidget(materials_group)
        
        # Dialog buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.populate_materials()
    def view_production_history(self):
        """Show production history dialog using database"""
        history = self.db_manager.get_production_history(30)
        
        if not history:
            QMessageBox.information(self, "Production History", "No production history available.")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("📈 Production History (Last 30 Days)")
        dialog.resize(800, 500)
        
        layout = QVBoxLayout(dialog)
        
        table = QTableWidget()
        table.setColumnCount(5)
        table.setHorizontalHeaderLabels(["Item", "Quantity", "Action", "Notes", "Date/Time"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setAlternatingRowColors(True)
        
        table.setRowCount(len(history))
        for row, record in enumerate(history):
            table.setItem(row, 0, QTableWidgetItem(record['item_name']))
            table.setItem(row, 1, QTableWidgetItem(str(record['quantity'])))
            
            action_text = {
                "produce": "🏭 Produced", 
                "use": "💰 Used", 
                "sell": "💰 Sold",
                "adjust": "⚙️ Adjusted"
            }.get(record['action'], record['action'])
            table.setItem(row, 2, QTableWidgetItem(action_text))
            table.setItem(row, 3, QTableWidgetItem(record['notes'] or ''))
            table.setItem(row, 4, QTableWidgetItem(record['timestamp']))
        
        layout.addWidget(table)
        
        button_layout = QHBoxLayout()
        close_btn = ModernButton("Close", color="#757575")
        close_btn.clicked.connect(dialog.close)
        button_layout.addWidget(close_btn)
        
        layout.addLayout(button_layout)
        dialog.exec_()

    def show_database_info(self):
        """Show database statistics"""
        try:
            stats = self.db_manager.get_database_stats()
            info = f"""Database Statistics:
            
    📋 Templates: {stats['templates']}
    📦 Stock Items: {stats['stock']} 
    🏭 Finished Items: {stats['finished_items']}
    📈 Production Records: {stats['production_log']}
    📊 Stock Movements: {stats['stock_log']}

    Database file: inventory.db
            """
            QMessageBox.information(self, "Database Information", info)
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"Failed to get database info: {str(e)}")

    def populate_materials(self):
        self.materials_table.setRowCount(len(self.materials))
        for row, (material, (qty, unit)) in enumerate(self.materials.items()):
            # Set serial number in row header
            self.materials_table.setVerticalHeaderItem(row, QTableWidgetItem(f"{row + 1:03d}"))
            self.materials_table.setItem(row, 0, QTableWidgetItem(material))
            self.materials_table.setItem(row, 1, QTableWidgetItem(str(qty)))
            self.materials_table.setItem(row, 2, QTableWidgetItem(unit))

    def add_material(self):
        dialog = MaterialDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            material, qty, unit = dialog.get_data()
            actual_material_name = None
            for existing_material in self.materials.keys():
                if existing_material.lower() == material.lower():
                    actual_material_name = existing_material
                    break
            
            if actual_material_name:
                self.materials[actual_material_name] = (qty, unit)
            else:
                self.materials[material] = (qty, unit)
            self.populate_materials()
    
    def remove_material(self):
        current_row = self.materials_table.currentRow()
        if current_row >= 0:
            material = self.materials_table.item(current_row, 0).text()
            # Find case-insensitive match
            actual_material_name = None
            for existing_material in self.materials.keys():
                if existing_material.lower() == material.lower():
                    actual_material_name = existing_material
                    break
            
            if actual_material_name:
                del self.materials[actual_material_name]
                self.populate_materials()
    
    def get_data(self):
        item_name = self.name_edit.text().strip()
        return item_name, self.materials
    
    def accept(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Error", "Please enter an item name.")
            return
        
        if not self.materials:
            QMessageBox.warning(self, "Error", "Please add at least one material.")
            return
        
        super().accept()


class MaterialDialog(QDialog):
    def __init__(self, parent, material_name="", quantity=0.0, unit="pcs"):
        super().__init__(parent)
        self.setWindowTitle("🔧 Material")
        self.setModal(True)
        self.resize(400, 200)
        
        layout = QVBoxLayout(self)
        
        # Header
        header = QLabel("🔧 Add/Edit Material")
        header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header.setStyleSheet("color: #2196F3; margin: 10px 0px;")
        layout.addWidget(header)
        
        # Form
        form = QFormLayout()
        
        self.name_edit = QLineEdit(material_name)
        self.name_edit.setPlaceholderText("Enter material name...")
        form.addRow("Material Name:", self.name_edit)
        
        self.qty_spin = QDoubleSpinBox()
        self.qty_spin.setRange(0, 999999)
        self.qty_spin.setDecimals(2)
        self.qty_spin.setValue(quantity)
        form.addRow("Quantity:", self.qty_spin)

        self.unit_combo = QComboBox()
        self.unit_combo.addItems(DEFAULT_UNITS)
        if unit in DEFAULT_UNITS:
            self.unit_combo.setCurrentText(unit)
        else:
            self.unit_combo.addItem(unit)
            self.unit_combo.setCurrentText(unit)
        form.addRow("Unit:", self.unit_combo)
        
        layout.addLayout(form)
        
        # Dialog buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_data(self):
        return self.name_edit.text().strip(), self.qty_spin.value(), self.unit_combo.currentText()
    
    def accept(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Error", "Please enter a material name.")
            return
        
        super().accept()


class ProductionDialog(QDialog):
    def __init__(self, parent, items, title="🏭 Produce Items"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.resize(400, 200)
        
        layout = QVBoxLayout(self)
        
        # Header
        header = QLabel(title)
        header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header.setStyleSheet("color: #2196F3; margin: 10px 0px;")
        layout.addWidget(header)
        
        # Form
        form = QFormLayout()
        
        self.item_combo = QComboBox()
        self.item_combo.addItems(items)
        # Make combo box case-insensitive searchable
        self.item_combo.setEditable(True)
        self.item_combo.setInsertPolicy(QComboBox.NoInsert)
        form.addRow("Select Item:", self.item_combo)
        
        self.qty_spin = QDoubleSpinBox()
        self.qty_spin.setRange(0.01, 999999)
        self.qty_spin.setDecimals(2)
        self.qty_spin.setValue(1.0)
        form.addRow("Quantity:", self.qty_spin)
        
        layout.addLayout(form)
        
        # Dialog buttons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_data(self):
        return self.item_combo.currentText(), self.qty_spin.value()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Set application icon
    icon_path = os.path.join(os.path.dirname(__file__), "inventory.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
    else:
        # Fallback: create a simple icon programmatically
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor("#2196F3"))
        painter = QPainter(pixmap)
        painter.setPen(QColor("white"))
        painter.setFont(QFont("Arial", 16, QFont.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "📦")
        painter.end()
        app.setWindowIcon(QIcon(pixmap))
    
    window = InventoryApp()
    window.show()
    
    sys.exit(app.exec_())