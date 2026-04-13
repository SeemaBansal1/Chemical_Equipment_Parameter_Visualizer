"""
Chemical Equipment Parameter Visualizer - Desktop Client
PyQt5 application with enhanced Matplotlib charts and modern 2026 styling
"""

import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QFileDialog,
    QLabel, QTabWidget, QFrame, QHeaderView, QMessageBox,
    QProgressBar, QSplitter, QComboBox, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QPalette, QColor, QLinearGradient, QBrush

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

import requests
import json

# API Configuration
API_BASE_URL = "http://localhost:8000/api"


class UploadWorker(QThread):
    """Worker thread for non-blocking CSV uploads."""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(int)
    
    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path
    
    def run(self):
        try:
            self.progress.emit(30)
            with open(self.file_path, 'rb') as f:
                files = {'file': (os.path.basename(self.file_path), f, 'text/csv')}
                self.progress.emit(60)
                response = requests.post(f"{API_BASE_URL}/upload/", files=files)
                
            self.progress.emit(90)
            if response.status_code == 201:
                self.progress.emit(100)
                self.finished.emit(response.json())
            else:
                self.error.emit(response.json().get('error', 'Upload failed'))
        except requests.exceptions.ConnectionError:
            self.error.emit("Cannot connect to server. Is Django running on port 8000?")
        except Exception as e:
            self.error.emit(str(e))


class ModernChartCanvas(FigureCanvas):
    """Enhanced Matplotlib canvas with modern 2026 styling."""
    
    def __init__(self, parent=None, width=6, height=4.5, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#0f172a')
        super().__init__(self.fig)
        self.setParent(parent)
        plt.rcParams['font.family'] = 'Segoe UI'
        
    def clear(self):
        self.fig.clear()
        
    def draw_bar_chart(self, stats):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor('#0f172a')
        
        labels = ['Flowrate', 'Pressure', 'Temperature']
        values = [stats['avg_flowrate'], stats['avg_pressure'], stats['avg_temperature']]
        
        # Gradient-like effect with multiple bars
        colors = ['#3b82f6', '#10b981', '#f59e0b']
        edge_colors = ['#60a5fa', '#34d399', '#fbbf24']
        
        x = np.arange(len(labels))
        bars = ax.bar(x, values, color=colors, edgecolor=edge_colors, linewidth=2, width=0.6)
        
        # Add value labels with glow effect
        for bar, val, color in zip(bars, values, edge_colors):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2, height + max(values)*0.03,
                   f'{val:.1f}', ha='center', va='bottom', 
                   color=color, fontsize=14, fontweight='bold')
        
        # Styling
        ax.set_xticks(x)
        ax.set_xticklabels(labels, color='#e2e8f0', fontsize=12, fontweight='600')
        ax.tick_params(axis='y', colors='#64748b', labelsize=10)
        ax.set_ylabel('Average Value', color='#94a3b8', fontsize=11)
        ax.set_title('Parameter Averages', color='white', fontsize=16, fontweight='bold', pad=20)
        
        # Grid and spines
        ax.grid(axis='y', alpha=0.1, color='white')
        ax.spines['bottom'].set_color('#334155')
        ax.spines['left'].set_color('#334155')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        # Add subtle shadow effect
        for bar in bars:
            bar.set_alpha(0.9)
        
        self.fig.tight_layout(pad=2)
        self.draw()
        
    def draw_pie_chart(self, type_distribution):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.set_facecolor('#0f172a')
        
        labels = list(type_distribution.keys())
        sizes = list(type_distribution.values())
        
        # Vibrant color palette
        colors = [
            '#6366f1', '#ec4899', '#22d3ee', '#fb923c', 
            '#a3e635', '#e879f9', '#4ade80', '#f87171',
            '#818cf8', '#f472b6'
        ]
        
        # Create doughnut chart
        wedges, texts, autotexts = ax.pie(
            sizes, 
            labels=None,
            autopct='',
            colors=colors[:len(labels)], 
            startangle=90,
            pctdistance=0.75,
            wedgeprops=dict(width=0.5, edgecolor='#0f172a', linewidth=2)
        )
        
        # Add center circle for doughnut effect
        centre_circle = plt.Circle((0, 0), 0.35, fc='#0f172a')
        ax.add_patch(centre_circle)
        
        # Add total in center
        total = sum(sizes)
        ax.text(0, 0.05, str(total), ha='center', va='center', 
               color='white', fontsize=28, fontweight='bold')
        ax.text(0, -0.15, 'Total', ha='center', va='center', 
               color='#64748b', fontsize=10)
        
        # Custom legend
        legend_labels = [f'{label}: {size}' for label, size in zip(labels, sizes)]
        ax.legend(wedges, legend_labels, loc='center left', bbox_to_anchor=(1, 0.5),
                 fontsize=9, frameon=False, labelcolor='#e2e8f0')
        
        ax.set_title('Equipment Type Distribution', color='white', fontsize=16, fontweight='bold', pad=15)
        
        self.fig.tight_layout(pad=1.5)
        self.draw()


class StatCard(QFrame):
    """Modern stat card widget with gradient background."""
    
    def __init__(self, title, value, unit, color_start, color_end, icon=""):
        super().__init__()
        self.color_start = color_start
        self.color_end = color_end
        self.value = value
        self.unit = unit
        
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 {color_start}40, stop:1 {color_end}20);
                border: 1px solid {color_start}50;
                border-radius: 16px;
                padding: 20px;
            }}
            QFrame:hover {{
                border: 1px solid {color_start}80;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 {color_start}50, stop:1 {color_end}30);
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        
        # Title with icon
        title_layout = QHBoxLayout()
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 16))
        title_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {color_start}; font-size: 12px; font-weight: 600; letter-spacing: 1px;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        layout.addLayout(title_layout)
        
        # Value
        value_layout = QHBoxLayout()
        self.value_label = QLabel(f"{value:.2f}")
        self.value_label.setFont(QFont("Segoe UI", 32, QFont.Bold))
        self.value_label.setStyleSheet("color: white;")
        value_layout.addWidget(self.value_label)
        
        unit_label = QLabel(unit)
        unit_label.setStyleSheet(f"color: {color_start}; font-size: 14px; margin-left: 8px;")
        value_layout.addWidget(unit_label)
        value_layout.addStretch()
        
        layout.addLayout(value_layout)
    
    def update_value(self, value):
        self.value = value
        self.value_label.setText(f"{value:.2f}")


class MainWindow(QMainWindow):
    """Main application window with modern 2026 styling."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Chemical Equipment Visualizer")
        self.setMinimumSize(1300, 900)
        self.data = None
        self.worker = None
        
        # Apply dark theme
        self.apply_modern_theme()
        
        # Create UI
        self.init_ui()
        
        # Load history
        self.load_history()
    
    def apply_modern_theme(self):
        palette = QPalette()
        palette.setColor(QPalette.Window, QColor("#020617"))
        palette.setColor(QPalette.WindowText, QColor("#f1f5f9"))
        palette.setColor(QPalette.Base, QColor("#0f172a"))
        palette.setColor(QPalette.AlternateBase, QColor("#1e293b"))
        palette.setColor(QPalette.ToolTipBase, QColor("#1e293b"))
        palette.setColor(QPalette.ToolTipText, QColor("#f1f5f9"))
        palette.setColor(QPalette.Text, QColor("#f1f5f9"))
        palette.setColor(QPalette.Button, QColor("#1e293b"))
        palette.setColor(QPalette.ButtonText, QColor("#f1f5f9"))
        palette.setColor(QPalette.Highlight, QColor("#6366f1"))
        palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
        self.setPalette(palette)
        
        self.setStyleSheet("""
            QMainWindow { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, 
                    stop:0 #020617, stop:0.5 #0f172a, stop:1 #020617);
            }
            QTabWidget::pane { 
                border: 1px solid #334155; 
                background: rgba(15, 23, 42, 0.8); 
                border-radius: 12px; 
            }
            QTabBar::tab { 
                background: transparent; 
                color: #64748b; 
                padding: 14px 28px; 
                margin-right: 4px; 
                border-top-left-radius: 12px; 
                border-top-right-radius: 12px;
                font-weight: 600;
                font-size: 13px;
            }
            QTabBar::tab:hover {
                color: #94a3b8;
                background: rgba(51, 65, 85, 0.3);
            }
            QTabBar::tab:selected { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #3b82f6, stop:1 #8b5cf6); 
                color: white; 
            }
            QTableWidget { 
                background-color: rgba(15, 23, 42, 0.9); 
                gridline-color: #1e293b; 
                border: 1px solid #334155; 
                border-radius: 12px;
                selection-background-color: #6366f1;
            }
            QTableWidget::item { 
                padding: 12px; 
                border-bottom: 1px solid #1e293b;
            }
            QTableWidget::item:hover {
                background-color: rgba(99, 102, 241, 0.1);
            }
            QHeaderView::section { 
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #1e293b, stop:1 #0f172a); 
                color: #94a3b8; 
                padding: 14px; 
                border: none; 
                font-weight: bold;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            QPushButton { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #3b82f6, stop:1 #8b5cf6); 
                color: white; 
                border: none; 
                padding: 14px 28px; 
                border-radius: 12px; 
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #2563eb, stop:1 #7c3aed); 
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #1d4ed8, stop:1 #6d28d9);
            }
            QPushButton:disabled { 
                background: #334155;
                color: #64748b;
            }
            QLabel { 
                color: #f1f5f9; 
            }
            QComboBox { 
                background-color: #1e293b; 
                color: #f1f5f9; 
                border: 1px solid #334155; 
                border-radius: 10px; 
                padding: 12px 16px;
                font-size: 13px;
            }
            QComboBox:hover {
                border-color: #6366f1;
            }
            QComboBox::drop-down {
                border: none;
                padding-right: 16px;
            }
            QProgressBar { 
                background-color: #1e293b; 
                border-radius: 6px; 
                text-align: center;
                border: none;
            }
            QProgressBar::chunk { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #3b82f6, stop:0.5 #8b5cf6, stop:1 #ec4899); 
                border-radius: 6px; 
            }
            QScrollBar:vertical {
                background: #0f172a;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                    stop:0 #3b82f6, stop:1 #8b5cf6);
                border-radius: 5px;
                min-height: 30px;
            }
        """)
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)
        
        # Header
        header = QFrame()
        header.setStyleSheet("background: transparent;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        
        # Logo and title
        logo_layout = QHBoxLayout()
        
        logo_label = QLabel("📊")
        logo_label.setFont(QFont("Segoe UI Emoji", 28))
        logo_layout.addWidget(logo_label)
        
        title_layout = QVBoxLayout()
        title_label = QLabel("Chemical Equipment Visualizer")
        title_label.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title_label.setStyleSheet("color: white;")
        title_layout.addWidget(title_label)
        
        subtitle_label = QLabel("Parameter Analysis Dashboard")
        subtitle_label.setStyleSheet("color: #64748b; font-size: 12px;")
        title_layout.addWidget(subtitle_label)
        
        logo_layout.addLayout(title_layout)
        header_layout.addLayout(logo_layout)
        
        header_layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        self.upload_btn = QPushButton("📁  Upload CSV")
        self.upload_btn.clicked.connect(self.open_file_dialog)
        btn_layout.addWidget(self.upload_btn)
        
        self.pdf_btn = QPushButton("📄  Download PDF")
        self.pdf_btn.setEnabled(False)
        self.pdf_btn.clicked.connect(self.download_pdf)
        self.pdf_btn.setStyleSheet("""
            QPushButton { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #10b981, stop:1 #14b8a6); 
            }
            QPushButton:hover { 
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #059669, stop:1 #0d9488); 
            }
            QPushButton:disabled { 
                background: #334155;
                color: #64748b;
            }
        """)
        btn_layout.addWidget(self.pdf_btn)
        
        header_layout.addLayout(btn_layout)
        main_layout.addWidget(header)
        
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setVisible(False)
        self.progress.setMaximumHeight(6)
        main_layout.addWidget(self.progress)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #94a3b8; font-size: 13px;")
        main_layout.addWidget(self.status_label)
        
        # Tabs
        self.tabs = QTabWidget()
        
        # Dashboard tab
        dashboard_tab = QWidget()
        dashboard_layout = QVBoxLayout(dashboard_tab)
        dashboard_layout.setSpacing(20)
        
        # Stats cards
        stats_frame = QFrame()
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.setSpacing(16)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        
        self.flowrate_card = StatCard("AVG FLOWRATE", 0.00, "m³/h", "#3b82f6", "#06b6d4", "💧")
        self.pressure_card = StatCard("AVG PRESSURE", 0.00, "bar", "#10b981", "#34d399", "📊")
        self.temp_card = StatCard("AVG TEMPERATURE", 0.00, "°C", "#f59e0b", "#fbbf24", "🌡️")
        
        stats_layout.addWidget(self.flowrate_card)
        stats_layout.addWidget(self.pressure_card)
        stats_layout.addWidget(self.temp_card)
        
        dashboard_layout.addWidget(stats_frame)
        
        # Charts
        charts_splitter = QSplitter(Qt.Horizontal)
        charts_splitter.setStyleSheet("QSplitter::handle { background: #334155; width: 2px; }")
        
        bar_frame = QFrame()
        bar_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 rgba(30, 41, 59, 0.9), stop:1 rgba(15, 23, 42, 0.9)); 
            border: 1px solid #334155;
            border-radius: 16px;
        """)
        bar_layout = QVBoxLayout(bar_frame)
        bar_layout.setContentsMargins(16, 16, 16, 16)
        self.bar_chart = ModernChartCanvas(bar_frame, width=6, height=4.5)
        bar_layout.addWidget(self.bar_chart)
        
        pie_frame = QFrame()
        pie_frame.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1, 
                stop:0 rgba(30, 41, 59, 0.9), stop:1 rgba(15, 23, 42, 0.9)); 
            border: 1px solid #334155;
            border-radius: 16px;
        """)
        pie_layout = QVBoxLayout(pie_frame)
        pie_layout.setContentsMargins(16, 16, 16, 16)
        self.pie_chart = ModernChartCanvas(pie_frame, width=6, height=4.5)
        pie_layout.addWidget(self.pie_chart)
        
        charts_splitter.addWidget(bar_frame)
        charts_splitter.addWidget(pie_frame)
        
        dashboard_layout.addWidget(charts_splitter, 1)
        self.tabs.addTab(dashboard_tab, "📊  Dashboard")
        
        # Data tab
        data_tab = QWidget()
        data_layout = QVBoxLayout(data_tab)
        data_layout.setContentsMargins(0, 16, 0, 0)
        
        self.data_table = QTableWidget()
        self.data_table.setColumnCount(5)
        self.data_table.setHorizontalHeaderLabels(["Equipment Name", "Type", "Flowrate", "Pressure", "Temp"])
        self.data_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.data_table.setAlternatingRowColors(True)
        self.data_table.setSortingEnabled(True)
        self.data_table.verticalHeader().setVisible(False)
        
        data_layout.addWidget(self.data_table)
        self.tabs.addTab(data_tab, "📋  Data Table")
        
        # History tab
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        history_layout.setContentsMargins(0, 16, 0, 0)
        
        combo_label = QLabel("Select Previous Upload:")
        combo_label.setStyleSheet("font-size: 14px; font-weight: 600; margin-bottom: 8px;")
        history_layout.addWidget(combo_label)
        
        self.history_combo = QComboBox()
        self.history_combo.setMinimumHeight(48)
        self.history_combo.currentIndexChanged.connect(self.on_history_selected)
        history_layout.addWidget(self.history_combo)
        
        history_layout.addSpacing(16)
        
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Filename", "Date", "Records", "Actions"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.history_table.verticalHeader().setVisible(False)
        history_layout.addWidget(self.history_table)
        
        self.tabs.addTab(history_tab, "🕐  History")
        
        main_layout.addWidget(self.tabs, 1)
    
    def open_file_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open CSV File", "", "CSV Files (*.csv)"
        )
        if file_path:
            self.upload_file(file_path)
    
    def upload_file(self, file_path):
        self.upload_btn.setEnabled(False)
        self.progress.setVisible(True)
        self.progress.setValue(0)
        self.status_label.setText(f"⏳ Uploading {os.path.basename(file_path)}...")
        
        self.worker = UploadWorker(file_path)
        self.worker.finished.connect(self.on_upload_success)
        self.worker.error.connect(self.on_upload_error)
        self.worker.progress.connect(self.progress.setValue)
        self.worker.start()
    
    def on_upload_success(self, data):
        self.upload_btn.setEnabled(True)
        self.progress.setVisible(False)
        self.pdf_btn.setEnabled(True)
        self.data = data
        
        self.status_label.setText(f"✅ Loaded {data['filename']} — {data['record_count']} records analyzed")
        
        # Update stats
        stats = data['stats']
        self.flowrate_card.update_value(stats['avg_flowrate'])
        self.pressure_card.update_value(stats['avg_pressure'])
        self.temp_card.update_value(stats['avg_temperature'])
        
        # Update charts
        self.bar_chart.draw_bar_chart(stats)
        self.pie_chart.draw_pie_chart(data['type_distribution'])
        
        # Update table
        self.populate_table(data['data'])
        
        # Switch to dashboard
        self.tabs.setCurrentIndex(0)
        
        # Reload history
        self.load_history()
    
    def on_upload_error(self, error_msg):
        self.upload_btn.setEnabled(True)
        self.progress.setVisible(False)
        self.status_label.setText(f"❌ Error: {error_msg}")
        QMessageBox.critical(self, "Upload Error", error_msg)
    
    def populate_table(self, data):
        self.data_table.setRowCount(len(data))
        for row, item in enumerate(data):
            self.data_table.setItem(row, 0, QTableWidgetItem(str(item.get('equipment_name', ''))))
            self.data_table.setItem(row, 1, QTableWidgetItem(str(item.get('type', ''))))
            self.data_table.setItem(row, 2, QTableWidgetItem(f"{item.get('flowrate', 0):.2f}"))
            self.data_table.setItem(row, 3, QTableWidgetItem(f"{item.get('pressure', 0):.2f}"))
            self.data_table.setItem(row, 4, QTableWidgetItem(f"{item.get('temperature', 0):.2f}"))
    
    def load_history(self):
        try:
            response = requests.get(f"{API_BASE_URL}/history/")
            if response.status_code == 200:
                history = response.json()
                
                # Update combo box
                self.history_combo.clear()
                self.history_combo.addItem("— Select a previous upload —", None)
                for item in history:
                    self.history_combo.addItem(
                        f"📄 {item['filename']} ({item['record_count']} records)", 
                        item
                    )
                
                # Update history table
                self.history_table.setRowCount(len(history))
                for row, item in enumerate(history):
                    self.history_table.setItem(row, 0, QTableWidgetItem(item['filename']))
                    self.history_table.setItem(row, 1, QTableWidgetItem(item['uploaded_at'][:16].replace('T', ' ')))
                    self.history_table.setItem(row, 2, QTableWidgetItem(str(item['record_count'])))
                    
                    load_btn = QPushButton("View")
                    load_btn.setStyleSheet("padding: 8px 16px; font-size: 11px;")
                    load_btn.clicked.connect(lambda checked, i=item: self.load_history_item(i))
                    self.history_table.setCellWidget(row, 3, load_btn)
        except:
            pass
    
    def on_history_selected(self, index):
        data = self.history_combo.currentData()
        if data:
            self.load_history_item(data)
    
    def load_history_item(self, item):
        self.data = {
            'id': item['id'],
            'filename': item['filename'],
            'record_count': item['record_count'],
            'stats': {
                'avg_flowrate': item['avg_flowrate'],
                'avg_pressure': item['avg_pressure'],
                'avg_temperature': item['avg_temperature'],
            },
            'type_distribution': item['type_distribution'],
            'data': item['raw_data'],
        }
        
        self.pdf_btn.setEnabled(True)
        self.status_label.setText(f"✅ Loaded {item['filename']} — {item['record_count']} records")
        
        stats = self.data['stats']
        self.flowrate_card.update_value(stats['avg_flowrate'])
        self.pressure_card.update_value(stats['avg_pressure'])
        self.temp_card.update_value(stats['avg_temperature'])
        
        self.bar_chart.draw_bar_chart(stats)
        self.pie_chart.draw_pie_chart(self.data['type_distribution'])
        self.populate_table(self.data['data'])
        
        self.tabs.setCurrentIndex(0)
    
    def download_pdf(self):
        if not self.data:
            return
            
        try:
            response = requests.get(f"{API_BASE_URL}/report/{self.data['id']}/", stream=True)
            if response.status_code == 200:
                file_path, _ = QFileDialog.getSaveFileName(
                    self, "Save PDF Report", f"report_{self.data['id']}.pdf", "PDF Files (*.pdf)"
                )
                if file_path:
                    with open(file_path, 'wb') as f:
                        f.write(response.content)
                    self.status_label.setText(f"✅ PDF saved to {file_path}")
                    QMessageBox.information(self, "Success", f"Report saved to:\n{file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to download PDF: {str(e)}")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Set application font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
