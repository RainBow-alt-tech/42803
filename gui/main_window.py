import sys
import os
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QTableWidget,
                             QTableWidgetItem, QSplitter, QFrame, QStackedWidget,
                             QMessageBox, QMenu, QAction, QToolBar, QStatusBar,
                             QDialog, QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox,
                             QTextEdit, QGroupBox, QTabWidget, QDateEdit, QHeaderView,
                             QSizePolicy, QScrollArea)
from PyQt5.QtGui import QFont, QIcon, QColor
from PyQt5.QtCore import Qt, QSize, QDate

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.user_manager import user_manager
from modules.product_manager import product_manager, category_manager
from modules.inventory_manager import inventory_manager
from modules.sale_manager import sale_manager
from modules.statistics_manager import statistics_manager
from modules.system_manager import system_manager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_user = user_manager.current_user
        self.init_ui()
        self.load_dashboard()
    
    def init_ui(self):
        self.setWindowTitle('超市管理系统')
        self.setMinimumSize(1200, 800)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f7fa;
            }
            QMenuBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
                padding: 5px;
            }
            QMenuBar::item {
                padding: 5px 15px;
                background-color: transparent;
            }
            QMenuBar::item:selected {
                background-color: #e6f7ff;
            }
            QMenu {
                background-color: #ffffff;
                border: 1px solid #e0e0e0;
            }
            QMenu::item {
                padding: 5px 30px;
            }
            QMenu::item:selected {
                background-color: #e6f7ff;
            }
            QToolBar {
                background-color: #ffffff;
                border-bottom: 1px solid #e0e0e0;
                padding: 5px;
                spacing: 10px;
            }
            QToolButton {
                padding: 8px 15px;
                border-radius: 5px;
            }
            QToolButton:hover {
                background-color: #e6f7ff;
            }
            QStatusBar {
                background-color: #ffffff;
                border-top: 1px solid #e0e0e0;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                gridline-color: #f0f0f0;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #e6f7ff;
                color: #1890ff;
            }
            QHeaderView::section {
                background-color: #fafafa;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #e0e0e0;
                font-weight: bold;
            }
            QPushButton {
                padding: 8px 20px;
                border-radius: 5px;
                font-size: 13px;
            }
            QPushButton:hover {
                opacity: 0.9;
            }
            QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QDateEdit {
                padding: 8px 12px;
                border: 1px solid #d9d9d9;
                border-radius: 5px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus {
                border-color: #1890ff;
            }
            QGroupBox {
                font-weight: bold;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: white;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
            }
            QTabWidget::pane {
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                background-color: white;
            }
            QTabBar::tab {
                padding: 10px 20px;
                border: 1px solid #e0e0e0;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                background-color: #fafafa;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: white;
                border-bottom: 1px solid white;
                color: #1890ff;
            }
        """)
        
        self.create_menu_bar()
        self.create_tool_bar()
        self.create_status_bar()
        self.create_central_widget()
        
        self.center()
    
    def create_menu_bar(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu('文件(&F)')
        
        pos_action = QAction('收银台', self)
        pos_action.triggered.connect(self.open_pos_window)
        file_menu.addAction(pos_action)
        
        file_menu.addSeparator()
        
        backup_action = QAction('数据备份', self)
        backup_action.triggered.connect(self.backup_database)
        file_menu.addAction(backup_action)
        
        restore_action = QAction('数据恢复', self)
        restore_action.triggered.connect(self.restore_database)
        file_menu.addAction(restore_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction('退出', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        data_menu = menubar.addMenu('数据(&D)')
        
        product_action = QAction('商品管理', self)
        product_action.triggered.connect(self.show_product_management)
        data_menu.addAction(product_action)
        
        category_action = QAction('分类管理', self)
        category_action.triggered.connect(self.show_category_management)
        data_menu.addAction(category_action)
        
        inventory_action = QAction('库存管理', self)
        inventory_action.triggered.connect(self.show_inventory_management)
        data_menu.addAction(inventory_action)
        
        sales_action = QAction('销售记录', self)
        sales_action.triggered.connect(self.show_sales_records)
        data_menu.addAction(sales_action)
        
        stats_menu = menubar.addMenu('统计(&S)')
        
        sales_stats_action = QAction('销售统计', self)
        sales_stats_action.triggered.connect(self.show_sales_statistics)
        stats_menu.addAction(sales_stats_action)
        
        hot_products_action = QAction('热门商品', self)
        hot_products_action.triggered.connect(self.show_hot_products)
        stats_menu.addAction(hot_products_action)
        
        inventory_stats_action = QAction('库存统计', self)
        inventory_stats_action.triggered.connect(self.show_inventory_statistics)
        stats_menu.addAction(inventory_stats_action)
        
        system_menu = menubar.addMenu('系统(&Y)')
        
        user_manage_action = QAction('用户管理', self)
        user_manage_action.triggered.connect(self.show_user_management)
        system_menu.addAction(user_manage_action)
        
        settings_action = QAction('系统设置', self)
        settings_action.triggered.connect(self.show_system_settings)
        system_menu.addAction(settings_action)
        
        logs_action = QAction('操作日志', self)
        logs_action.triggered.connect(self.show_system_logs)
        system_menu.addAction(logs_action)
        
        system_menu.addSeparator()
        
        logout_action = QAction('退出登录', self)
        logout_action.triggered.connect(self.logout)
        system_menu.addAction(logout_action)
        
        help_menu = menubar.addMenu('帮助(&H)')
        
        about_action = QAction('关于', self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
    
    def create_tool_bar(self):
        toolbar = self.addToolBar('主工具栏')
        toolbar.setMovable(False)
        
        pos_btn = QPushButton('收银台')
        pos_btn.setStyleSheet("""
            QPushButton {
                background-color: #52c41a;
                color: white;
                border: none;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #73d13d;
            }
        """)
        pos_btn.clicked.connect(self.open_pos_window)
        toolbar.addWidget(pos_btn)
        
        toolbar.addSeparator()
        
        product_btn = QPushButton('商品管理')
        product_btn.clicked.connect(self.show_product_management)
        toolbar.addWidget(product_btn)
        
        inventory_btn = QPushButton('库存管理')
        inventory_btn.clicked.connect(self.show_inventory_management)
        toolbar.addWidget(inventory_btn)
        
        sales_btn = QPushButton('销售记录')
        sales_btn.clicked.connect(self.show_sales_records)
        toolbar.addWidget(sales_btn)
        
        stats_btn = QPushButton('统计报表')
        stats_btn.clicked.connect(self.show_sales_statistics)
        toolbar.addWidget(stats_btn)
        
        toolbar.addSeparator()
        
        backup_btn = QPushButton('数据备份')
        backup_btn.clicked.connect(self.backup_database)
        toolbar.addWidget(backup_btn)
        
        toolbar.addSeparator()
        
        dashboard_btn = QPushButton('首页')
        dashboard_btn.clicked.connect(self.load_dashboard)
        toolbar.addWidget(dashboard_btn)
    
    def create_status_bar(self):
        statusbar = self.statusBar()
        
        self.user_info_label = QLabel(f'当前用户: {self.current_user["username"]} ({self.current_user["role"]})')
        statusbar.addWidget(self.user_info_label)
        
        statusbar.addPermanentWidget(QLabel(f'日期: {datetime.now().strftime("%Y-%m-%d")}'))
    
    def create_central_widget(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        self.stacked_widget = QStackedWidget()
        
        self.dashboard_page = QWidget()
        self.create_dashboard_page()
        
        self.stacked_widget.addWidget(self.dashboard_page)
        
        main_layout.addWidget(self.stacked_widget)
    
    def create_dashboard_page(self):
        layout = QVBoxLayout(self.dashboard_page)
        layout.setSpacing(20)
        
        welcome_label = QLabel(f'欢迎使用超市管理系统，{self.current_user["real_name"] or self.current_user["username"]}！')
        welcome_label.setFont(QFont('Microsoft YaHei', 16, QFont.Bold))
        welcome_label.setStyleSheet('color: #1890ff;')
        layout.addWidget(welcome_label)
        
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)
        
        today_stats = statistics_manager.get_dashboard_data()
        
        stats_data = [
            ('今日订单', today_stats['today']['orders'], '#1890ff'),
            ('今日销售额', f'¥{today_stats["today"]["amount"]:.2f}', '#52c41a'),
            ('库存预警', today_stats['inventory']['low_stock'], '#faad14'),
            ('总商品数', today_stats['inventory']['total_products'], '#722ed1'),
        ]
        
        for title, value, color in stats_data:
            stat_frame = QFrame()
            stat_frame.setStyleSheet(f"""
                QFrame {{
                    background-color: white;
                    border-radius: 10px;
                    border-left: 5px solid {color};
                }}
            """)
            stat_frame.setMinimumHeight(100)
            
            stat_layout = QVBoxLayout(stat_frame)
            stat_layout.setContentsMargins(20, 20, 20, 20)
            
            title_label = QLabel(title)
            title_label.setStyleSheet(f'color: {color}; font-size: 14px;')
            
            value_label = QLabel(str(value))
            value_label.setFont(QFont('Microsoft YaHei', 24, QFont.Bold))
            value_label.setStyleSheet('color: #333333;')
            
            stat_layout.addWidget(title_label)
            stat_layout.addWidget(value_label)
            
            stats_layout.addWidget(stat_frame)
        
        layout.addLayout(stats_layout)
        
        tabs = QTabWidget()
        
        low_stock_tab = QWidget()
        low_stock_layout = QVBoxLayout(low_stock_tab)
        
        self.low_stock_table = QTableWidget()
        self.low_stock_table.setColumnCount(5)
        self.low_stock_table.setHorizontalHeaderLabels(['商品名称', '条码', '当前库存', '最低库存', '分类'])
        self.low_stock_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        low_stock_layout.addWidget(self.low_stock_table)
        
        tabs.addTab(low_stock_tab, '库存预警')
        
        recent_sales_tab = QWidget()
        recent_sales_layout = QVBoxLayout(recent_sales_tab)
        
        self.recent_sales_table = QTableWidget()
        self.recent_sales_table.setColumnCount(6)
        self.recent_sales_table.setHorizontalHeaderLabels(['订单号', '金额', '优惠', '实收', '收银员', '时间'])
        self.recent_sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        recent_sales_layout.addWidget(self.recent_sales_table)
        
        tabs.addTab(recent_sales_tab, '最近销售')
        
        layout.addWidget(tabs)
        
        self.load_dashboard_data()
    
    def load_dashboard_data(self):
        low_stock_products = inventory_manager.get_low_stock_products()
        self.low_stock_table.setRowCount(len(low_stock_products))
        
        for row, product in enumerate(low_stock_products):
            self.low_stock_table.setItem(row, 0, QTableWidgetItem(product['name']))
            self.low_stock_table.setItem(row, 1, QTableWidgetItem(product['barcode'] or ''))
            self.low_stock_table.setItem(row, 2, QTableWidgetItem(str(product['stock'])))
            self.low_stock_table.setItem(row, 3, QTableWidgetItem(str(product['min_stock'])))
            self.low_stock_table.setItem(row, 4, QTableWidgetItem(product['category_name'] or ''))
        
        recent_sales = sale_manager.get_sales(limit=20)
        self.recent_sales_table.setRowCount(len(recent_sales))
        
        for row, sale in enumerate(recent_sales):
            self.recent_sales_table.setItem(row, 0, QTableWidgetItem(sale['order_no']))
            self.recent_sales_table.setItem(row, 1, QTableWidgetItem(f'¥{sale["total_amount"]:.2f}'))
            self.recent_sales_table.setItem(row, 2, QTableWidgetItem(f'¥{sale["discount"]:.2f}'))
            self.recent_sales_table.setItem(row, 3, QTableWidgetItem(f'¥{sale["actual_amount"]:.2f}'))
            self.recent_sales_table.setItem(row, 4, QTableWidgetItem(sale['cashier_name'] or ''))
            self.recent_sales_table.setItem(row, 5, QTableWidgetItem(sale['created_at']))
    
    def load_dashboard(self):
        self.load_dashboard_data()
        self.stacked_widget.setCurrentWidget(self.dashboard_page)
    
    def open_pos_window(self):
        from gui.pos_window import POSWindow
        self.pos_window = POSWindow()
        self.pos_window.show()
    
    def show_product_management(self):
        dialog = ProductManagementDialog(self)
        dialog.exec_()
    
    def show_category_management(self):
        dialog = CategoryManagementDialog(self)
        dialog.exec_()
    
    def show_inventory_management(self):
        dialog = InventoryManagementDialog(self)
        dialog.exec_()
    
    def show_sales_records(self):
        dialog = SalesRecordsDialog(self)
        dialog.exec_()
    
    def show_sales_statistics(self):
        dialog = SalesStatisticsDialog(self)
        dialog.exec_()
    
    def show_hot_products(self):
        dialog = HotProductsDialog(self)
        dialog.exec_()
    
    def show_inventory_statistics(self):
        dialog = InventoryStatisticsDialog(self)
        dialog.exec_()
    
    def show_user_management(self):
        if not user_manager.is_admin():
            QMessageBox.warning(self, '权限不足', '只有管理员可以访问用户管理！')
            return
        dialog = UserManagementDialog(self)
        dialog.exec_()
    
    def show_system_settings(self):
        dialog = SystemSettingsDialog(self)
        dialog.exec_()
    
    def show_system_logs(self):
        dialog = SystemLogsDialog(self)
        dialog.exec_()
    
    def backup_database(self):
        success, result = system_manager.backup_database()
        if success:
            QMessageBox.information(self, '备份成功', f'数据库已备份到:\n{result}')
        else:
            QMessageBox.warning(self, '备份失败', result)
    
    def restore_database(self):
        if not user_manager.is_admin():
            QMessageBox.warning(self, '权限不足', '只有管理员可以恢复数据！')
            return
        
        from PyQt5.QtWidgets import QFileDialog
        filepath, _ = QFileDialog.getOpenFileName(
            self, '选择备份文件', system_manager.BACKUP_DIR,
            '数据库文件 (*.db);;所有文件 (*)'
        )
        
        if filepath:
            reply = QMessageBox.question(
                self, '确认恢复',
                '恢复数据库将覆盖当前所有数据，是否继续？',
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                success, message = system_manager.restore_database(filepath)
                if success:
                    QMessageBox.information(self, '恢复成功', message)
                else:
                    QMessageBox.warning(self, '恢复失败', message)
    
    def logout(self):
        reply = QMessageBox.question(
            self, '确认退出',
            '确定要退出登录吗？',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            user_manager.logout()
            from gui.login_window import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()
    
    def show_about(self):
        QMessageBox.about(
            self, '关于',
            '超市管理系统 v1.0\n\n'
            '基于 Python + PyQt5 + SQLite 开发\n'
            '功能: 商品管理、库存管理、销售管理、统计报表等\n\n'
            '© 2024 超市管理系统'
        )
    
    def center(self):
        screen = QApplication.primaryScreen().geometry()
        size = self.geometry()
        self.move((screen.width() - size.width()) // 2,
                  (screen.height() - size.height()) // 2)


class ProductManagementDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('商品管理')
        self.setMinimumSize(1000, 700)
        self.init_ui()
        self.load_products()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        search_layout = QHBoxLayout()
        
        search_layout.addWidget(QLabel('搜索:'))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('输入商品名称/条码搜索...')
        self.search_input.setMinimumWidth(300)
        search_layout.addWidget(self.search_input)
        
        search_btn = QPushButton('搜索')
        search_btn.clicked.connect(self.search_products)
        search_layout.addWidget(search_btn)
        
        refresh_btn = QPushButton('刷新')
        refresh_btn.clicked.connect(self.load_products)
        search_layout.addWidget(refresh_btn)
        
        search_layout.addStretch()
        
        add_btn = QPushButton('新增商品')
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
            QPushButton:hover {
                background-color: #40a9ff;
            }
        """)
        add_btn.clicked.connect(self.add_product)
        search_layout.addWidget(add_btn)
        
        layout.addLayout(search_layout)
        
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(9)
        self.product_table.setHorizontalHeaderLabels([
            'ID', '条码', '名称', '分类', '售价', '成本', '库存', '单位', '操作'
        ])
        self.product_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.product_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.product_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.product_table)
    
    def load_products(self):
        products = product_manager.get_all_products()
        self.display_products(products)
    
    def search_products(self):
        keyword = self.search_input.text().strip()
        if keyword:
            products = product_manager.search_products(keyword)
        else:
            products = product_manager.get_all_products()
        self.display_products(products)
    
    def display_products(self, products):
        self.product_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.product_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
            self.product_table.setItem(row, 1, QTableWidgetItem(product['barcode'] or ''))
            self.product_table.setItem(row, 2, QTableWidgetItem(product['name']))
            self.product_table.setItem(row, 3, QTableWidgetItem(product['category_name'] or ''))
            self.product_table.setItem(row, 4, QTableWidgetItem(f'¥{product["price"]:.2f}'))
            self.product_table.setItem(row, 5, QTableWidgetItem(f'¥{product["cost"]:.2f}'))
            self.product_table.setItem(row, 6, QTableWidgetItem(str(product['stock'])))
            self.product_table.setItem(row, 7, QTableWidgetItem(product['unit']))
            
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(5, 2, 5, 2)
            
            edit_btn = QPushButton('编辑')
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1890ff;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    font-size: 12px;
                }
            """)
            edit_btn.clicked.connect(lambda checked, pid=product['id']: self.edit_product(pid))
            action_layout.addWidget(edit_btn)
            
            delete_btn = QPushButton('删除')
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #ff4d4f;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    font-size: 12px;
                }
            """)
            delete_btn.clicked.connect(lambda checked, pid=product['id']: self.delete_product(pid))
            action_layout.addWidget(delete_btn)
            
            action_layout.addStretch()
            self.product_table.setCellWidget(row, 8, action_widget)
    
    def add_product(self):
        dialog = ProductEditDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
    
    def edit_product(self, product_id):
        product = product_manager.get_product_by_id(product_id)
        if product:
            dialog = ProductEditDialog(self, product)
            if dialog.exec_() == QDialog.Accepted:
                self.load_products()
    
    def delete_product(self, product_id):
        reply = QMessageBox.question(
            self, '确认删除',
            '确定要删除这个商品吗？',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, message = product_manager.delete_product(product_id)
            if success:
                QMessageBox.information(self, '删除成功', '商品已删除')
                self.load_products()
            else:
                QMessageBox.warning(self, '删除失败', message)


class ProductEditDialog(QDialog):
    def __init__(self, parent=None, product=None):
        super().__init__(parent)
        self.product = product
        self.setWindowTitle('新增商品' if product is None else '编辑商品')
        self.setMinimumWidth(500)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        form_layout = QVBoxLayout()
        
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel('商品名称:*'))
        self.name_input = QLineEdit()
        if self.product:
            self.name_input.setText(self.product['name'])
        name_layout.addWidget(self.name_input)
        form_layout.addLayout(name_layout)
        
        barcode_layout = QHBoxLayout()
        barcode_layout.addWidget(QLabel('商品条码:'))
        self.barcode_input = QLineEdit()
        if self.product:
            self.barcode_input.setText(self.product['barcode'] or '')
        barcode_layout.addWidget(self.barcode_input)
        form_layout.addLayout(barcode_layout)
        
        category_layout = QHBoxLayout()
        category_layout.addWidget(QLabel('分类:'))
        self.category_combo = QComboBox()
        self.category_combo.addItem('无分类', None)
        
        categories = category_manager.get_all_categories()
        for cat in categories:
            self.category_combo.addItem(cat['name'], cat['id'])
        
        if self.product and self.product['category_id']:
            index = self.category_combo.findData(self.product['category_id'])
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
        
        category_layout.addWidget(self.category_combo)
        form_layout.addLayout(category_layout)
        
        price_layout = QHBoxLayout()
        price_layout.addWidget(QLabel('售价:*'))
        self.price_input = QDoubleSpinBox()
        self.price_input.setRange(0, 999999)
        self.price_input.setDecimals(2)
        self.price_input.setPrefix('¥')
        if self.product:
            self.price_input.setValue(self.product['price'])
        price_layout.addWidget(self.price_input)
        form_layout.addLayout(price_layout)
        
        cost_layout = QHBoxLayout()
        cost_layout.addWidget(QLabel('成本价:'))
        self.cost_input = QDoubleSpinBox()
        self.cost_input.setRange(0, 999999)
        self.cost_input.setDecimals(2)
        self.cost_input.setPrefix('¥')
        if self.product:
            self.cost_input.setValue(self.product['cost'])
        cost_layout.addWidget(self.cost_input)
        form_layout.addLayout(cost_layout)
        
        stock_layout = QHBoxLayout()
        stock_layout.addWidget(QLabel('库存:'))
        self.stock_input = QSpinBox()
        self.stock_input.setRange(0, 999999)
        if self.product:
            self.stock_input.setValue(self.product['stock'])
        stock_layout.addWidget(self.stock_input)
        form_layout.addLayout(stock_layout)
        
        min_stock_layout = QHBoxLayout()
        min_stock_layout.addWidget(QLabel('最低库存:'))
        self.min_stock_input = QSpinBox()
        self.min_stock_input.setRange(0, 999999)
        if self.product:
            self.min_stock_input.setValue(self.product['min_stock'])
        else:
            self.min_stock_input.setValue(10)
        min_stock_layout.addWidget(self.min_stock_input)
        form_layout.addLayout(min_stock_layout)
        
        unit_layout = QHBoxLayout()
        unit_layout.addWidget(QLabel('单位:'))
        self.unit_input = QLineEdit()
        if self.product:
            self.unit_input.setText(self.product['unit'] or '个')
        else:
            self.unit_input.setText('个')
        unit_layout.addWidget(self.unit_input)
        form_layout.addLayout(unit_layout)
        
        desc_layout = QVBoxLayout()
        desc_layout.addWidget(QLabel('描述:'))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(100)
        if self.product:
            self.desc_input.setText(self.product['description'] or '')
        desc_layout.addWidget(self.desc_input)
        form_layout.addLayout(desc_layout)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton('取消')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton('保存')
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
        """)
        save_btn.clicked.connect(self.save_product)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def save_product(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, '警告', '请输入商品名称！')
            return
        
        barcode = self.barcode_input.text().strip() or None
        category_id = self.category_combo.currentData()
        price = self.price_input.value()
        cost = self.cost_input.value()
        stock = self.stock_input.value()
        min_stock = self.min_stock_input.value()
        unit = self.unit_input.text().strip() or '个'
        description = self.desc_input.toPlainText().strip() or None
        
        if self.product is None:
            success, result = product_manager.create_product(
                name=name,
                price=price,
                category_id=category_id,
                barcode=barcode,
                cost=cost,
                stock=stock,
                min_stock=min_stock,
                unit=unit,
                description=description
            )
        else:
            data = {
                'name': name,
                'barcode': barcode,
                'category_id': category_id,
                'price': price,
                'cost': cost,
                'stock': stock,
                'min_stock': min_stock,
                'unit': unit,
                'description': description
            }
            success = product_manager.update_product(self.product['id'], data)
            result = '更新成功' if success else '更新失败'
        
        if success:
            QMessageBox.information(self, '成功', result if isinstance(result, str) else '保存成功')
            self.accept()
        else:
            QMessageBox.warning(self, '失败', result)


class CategoryManagementDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('分类管理')
        self.setMinimumSize(600, 500)
        self.init_ui()
        self.load_categories()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        add_btn = QPushButton('新增分类')
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
        """)
        add_btn.clicked.connect(self.add_category)
        btn_layout.addWidget(add_btn)
        
        layout.addLayout(btn_layout)
        
        self.category_table = QTableWidget()
        self.category_table.setColumnCount(4)
        self.category_table.setHorizontalHeaderLabels(['ID', '分类名称', '描述', '操作'])
        self.category_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.category_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.category_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.category_table)
    
    def load_categories(self):
        categories = category_manager.get_all_categories()
        self.category_table.setRowCount(len(categories))
        
        for row, cat in enumerate(categories):
            self.category_table.setItem(row, 0, QTableWidgetItem(str(cat['id'])))
            self.category_table.setItem(row, 1, QTableWidgetItem(cat['name']))
            self.category_table.setItem(row, 2, QTableWidgetItem(cat['description'] or ''))
            
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(5, 2, 5, 2)
            
            edit_btn = QPushButton('编辑')
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1890ff;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    font-size: 12px;
                }
            """)
            edit_btn.clicked.connect(lambda checked, cid=cat['id']: self.edit_category(cid))
            action_layout.addWidget(edit_btn)
            
            delete_btn = QPushButton('删除')
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #ff4d4f;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    font-size: 12px;
                }
            """)
            delete_btn.clicked.connect(lambda checked, cid=cat['id']: self.delete_category(cid))
            action_layout.addWidget(delete_btn)
            
            action_layout.addStretch()
            self.category_table.setCellWidget(row, 3, action_widget)
    
    def add_category(self):
        dialog = CategoryEditDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_categories()
    
    def edit_category(self, category_id):
        category = category_manager.get_category_by_id(category_id)
        if category:
            dialog = CategoryEditDialog(self, category)
            if dialog.exec_() == QDialog.Accepted:
                self.load_categories()
    
    def delete_category(self, category_id):
        reply = QMessageBox.question(
            self, '确认删除',
            '确定要删除这个分类吗？',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, message = category_manager.delete_category(category_id)
            if success:
                QMessageBox.information(self, '删除成功', '分类已删除')
                self.load_categories()
            else:
                QMessageBox.warning(self, '删除失败', message)


class CategoryEditDialog(QDialog):
    def __init__(self, parent=None, category=None):
        super().__init__(parent)
        self.category = category
        self.setWindowTitle('新增分类' if category is None else '编辑分类')
        self.setMinimumWidth(400)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        form_layout = QVBoxLayout()
        
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel('分类名称:*'))
        self.name_input = QLineEdit()
        if self.category:
            self.name_input.setText(self.category['name'])
        name_layout.addWidget(self.name_input)
        form_layout.addLayout(name_layout)
        
        desc_layout = QVBoxLayout()
        desc_layout.addWidget(QLabel('描述:'))
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(100)
        if self.category:
            self.desc_input.setText(self.category['description'] or '')
        desc_layout.addWidget(self.desc_input)
        form_layout.addLayout(desc_layout)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton('取消')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton('保存')
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
        """)
        save_btn.clicked.connect(self.save_category)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def save_category(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, '警告', '请输入分类名称！')
            return
        
        description = self.desc_input.toPlainText().strip() or None
        
        if self.category is None:
            success, result = category_manager.create_category(name, description)
        else:
            success, result = category_manager.update_category(
                self.category['id'], name, description
            )
        
        if success:
            QMessageBox.information(self, '成功', '保存成功')
            self.accept()
        else:
            QMessageBox.warning(self, '失败', result)


class InventoryManagementDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('库存管理')
        self.setMinimumSize(900, 600)
        self.init_ui()
        self.load_products()
        self.load_records()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        tabs = QTabWidget()
        
        stock_tab = QWidget()
        stock_layout = QVBoxLayout(stock_tab)
        
        stock_btn_layout = QHBoxLayout()
        stock_btn_layout.addStretch()
        
        stock_in_btn = QPushButton('入库')
        stock_in_btn.setStyleSheet("""
            QPushButton {
                background-color: #52c41a;
                color: white;
                border: none;
            }
        """)
        stock_in_btn.clicked.connect(self.stock_in)
        stock_btn_layout.addWidget(stock_in_btn)
        
        stock_out_btn = QPushButton('出库')
        stock_out_btn.setStyleSheet("""
            QPushButton {
                background-color: #faad14;
                color: white;
                border: none;
            }
        """)
        stock_out_btn.clicked.connect(self.stock_out)
        stock_btn_layout.addWidget(stock_out_btn)
        
        stock_layout.addLayout(stock_btn_layout)
        
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(7)
        self.inventory_table.setHorizontalHeaderLabels([
            'ID', '商品名称', '条码', '当前库存', '最低库存', '库存状态', '库存价值'
        ])
        self.inventory_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.inventory_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.inventory_table.setEditTriggers(QTableWidget.NoEditTriggers)
        stock_layout.addWidget(self.inventory_table)
        
        tabs.addTab(stock_tab, '库存列表')
        
        records_tab = QWidget()
        records_layout = QVBoxLayout(records_tab)
        
        self.records_table = QTableWidget()
        self.records_table.setColumnCount(7)
        self.records_table.setHorizontalHeaderLabels([
            '商品名称', '类型', '数量', '变动前', '变动后', '操作员', '时间'
        ])
        self.records_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.records_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.records_table.setEditTriggers(QTableWidget.NoEditTriggers)
        records_layout.addWidget(self.records_table)
        
        tabs.addTab(records_tab, '入库/出库记录')
        
        layout.addWidget(tabs)
    
    def load_products(self):
        products = product_manager.get_all_products()
        self.inventory_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.inventory_table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
            self.inventory_table.setItem(row, 1, QTableWidgetItem(product['name']))
            self.inventory_table.setItem(row, 2, QTableWidgetItem(product['barcode'] or ''))
            self.inventory_table.setItem(row, 3, QTableWidgetItem(str(product['stock'])))
            self.inventory_table.setItem(row, 4, QTableWidgetItem(str(product['min_stock'])))
            
            stock_status = '正常'
            if product['stock'] <= 0:
                stock_status = '缺货'
            elif product['stock'] <= product['min_stock']:
                stock_status = '预警'
            
            status_item = QTableWidgetItem(stock_status)
            if stock_status == '缺货':
                status_item.setForeground(QColor('#ff4d4f'))
            elif stock_status == '预警':
                status_item.setForeground(QColor('#faad14'))
            self.inventory_table.setItem(row, 5, status_item)
            
            inventory_value = product['stock'] * product['cost']
            self.inventory_table.setItem(row, 6, QTableWidgetItem(f'¥{inventory_value:.2f}'))
    
    def load_records(self):
        records = inventory_manager.get_inventory_records(limit=100)
        self.records_table.setRowCount(len(records))
        
        for row, record in enumerate(records):
            self.records_table.setItem(row, 0, QTableWidgetItem(record['product_name'] or ''))
            self.records_table.setItem(row, 1, QTableWidgetItem(record['type']))
            self.records_table.setItem(row, 2, QTableWidgetItem(str(record['quantity'])))
            self.records_table.setItem(row, 3, QTableWidgetItem(str(record['before_stock'])))
            self.records_table.setItem(row, 4, QTableWidgetItem(str(record['after_stock'])))
            self.records_table.setItem(row, 5, QTableWidgetItem(record['operator_name'] or ''))
            self.records_table.setItem(row, 6, QTableWidgetItem(record['created_at']))
    
    def stock_in(self):
        selected_rows = self.inventory_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, '警告', '请先选择一个商品！')
            return
        
        row = selected_rows[0].row()
        product_id = int(self.inventory_table.item(row, 0).text())
        product_name = self.inventory_table.item(row, 1).text()
        
        dialog = StockOperationDialog(self, product_id, product_name, 'in')
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
            self.load_records()
    
    def stock_out(self):
        selected_rows = self.inventory_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, '警告', '请先选择一个商品！')
            return
        
        row = selected_rows[0].row()
        product_id = int(self.inventory_table.item(row, 0).text())
        product_name = self.inventory_table.item(row, 1).text()
        current_stock = int(self.inventory_table.item(row, 3).text())
        
        dialog = StockOperationDialog(self, product_id, product_name, 'out', current_stock)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
            self.load_records()


class StockOperationDialog(QDialog):
    def __init__(self, parent=None, product_id=None, product_name='', operation_type='in', current_stock=0):
        super().__init__(parent)
        self.product_id = product_id
        self.product_name = product_name
        self.operation_type = operation_type
        self.current_stock = current_stock
        
        self.setWindowTitle('入库' if operation_type == 'in' else '出库')
        self.setMinimumWidth(400)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        info_label = QLabel(f'商品: {self.product_name}')
        info_label.setFont(QFont('Microsoft YaHei', 12, QFont.Bold))
        layout.addWidget(info_label)
        
        if self.operation_type == 'out':
            stock_label = QLabel(f'当前库存: {self.current_stock}')
            layout.addWidget(stock_label)
        
        quantity_layout = QHBoxLayout()
        quantity_layout.addWidget(QLabel('数量:'))
        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 999999)
        if self.operation_type == 'out':
            self.quantity_input.setMaximum(self.current_stock)
        quantity_layout.addWidget(self.quantity_input)
        layout.addLayout(quantity_layout)
        
        reason_layout = QVBoxLayout()
        reason_layout.addWidget(QLabel('原因/备注:'))
        self.reason_input = QTextEdit()
        self.reason_input.setMaximumHeight(80)
        if self.operation_type == 'in':
            self.reason_input.setText('商品入库')
        else:
            self.reason_input.setText('商品出库')
        reason_layout.addWidget(self.reason_input)
        layout.addLayout(reason_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton('取消')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        confirm_btn = QPushButton('确认')
        confirm_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
        """)
        confirm_btn.clicked.connect(self.do_operation)
        btn_layout.addWidget(confirm_btn)
        
        layout.addLayout(btn_layout)
    
    def do_operation(self):
        quantity = self.quantity_input.value()
        reason = self.reason_input.toPlainText().strip()
        
        if self.operation_type == 'in':
            success, result = inventory_manager.stock_in(
                self.product_id, quantity,
                user_manager.current_user['id'] if user_manager.current_user else None,
                reason
            )
        else:
            success, result = inventory_manager.stock_out(
                self.product_id, quantity,
                user_manager.current_user['id'] if user_manager.current_user else None,
                reason
            )
        
        if success:
            QMessageBox.information(self, '成功', '操作成功')
            self.accept()
        else:
            QMessageBox.warning(self, '失败', result)


class SalesRecordsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('销售记录')
        self.setMinimumSize(1000, 700)
        self.init_ui()
        self.load_sales()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel('开始日期:'))
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.start_date.setCalendarPopup(True)
        filter_layout.addWidget(self.start_date)
        
        filter_layout.addWidget(QLabel('结束日期:'))
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        filter_layout.addWidget(self.end_date)
        
        query_btn = QPushButton('查询')
        query_btn.clicked.connect(self.load_sales)
        filter_layout.addWidget(query_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(8)
        self.sales_table.setHorizontalHeaderLabels([
            '订单号', '商品总额', '优惠', '实收', '支付方式', '收银员', '客户', '时间'
        ])
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.sales_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.sales_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.sales_table.doubleClicked.connect(self.show_sale_detail)
        layout.addWidget(self.sales_table)
    
    def load_sales(self):
        start_date = self.start_date.date().toString('yyyy-MM-dd')
        end_date = self.end_date.date().toString('yyyy-MM-dd')
        
        sales = sale_manager.get_sales(start_date=start_date, end_date=end_date, limit=100)
        self.sales_table.setRowCount(len(sales))
        
        for row, sale in enumerate(sales):
            self.sales_table.setItem(row, 0, QTableWidgetItem(sale['order_no']))
            self.sales_table.setItem(row, 1, QTableWidgetItem(f'¥{sale["total_amount"]:.2f}'))
            self.sales_table.setItem(row, 2, QTableWidgetItem(f'¥{sale["discount"]:.2f}'))
            self.sales_table.setItem(row, 3, QTableWidgetItem(f'¥{sale["actual_amount"]:.2f}'))
            self.sales_table.setItem(row, 4, QTableWidgetItem(sale['payment_method']))
            self.sales_table.setItem(row, 5, QTableWidgetItem(sale['cashier_name'] or ''))
            self.sales_table.setItem(row, 6, QTableWidgetItem(sale['customer_name'] or ''))
            self.sales_table.setItem(row, 7, QTableWidgetItem(sale['created_at']))
    
    def show_sale_detail(self, index):
        row = index.row()
        order_no = self.sales_table.item(row, 0).text()
        
        sale = sale_manager.get_sale_by_order_no(order_no)
        if sale:
            dialog = SaleDetailDialog(self, sale)
            dialog.exec_()


class SaleDetailDialog(QDialog):
    def __init__(self, parent=None, sale=None):
        super().__init__(parent)
        self.sale = sale
        self.setWindowTitle(f'销售单详情 - {sale["order_no"]}')
        self.setMinimumSize(600, 500)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        info_group = QGroupBox('订单信息')
        info_layout = QVBoxLayout(info_group)
        
        info_text = f'''
        订单号: {self.sale['order_no']}
        商品总额: ¥{self.sale['total_amount']:.2f}
        优惠金额: ¥{self.sale['discount']:.2f}
        实收金额: ¥{self.sale['actual_amount']:.2f}
        支付方式: {self.sale['payment_method']}
        收银员: {self.sale['cashier_name'] or ''}
        客户: {self.sale['customer_name'] or ''}
        客户电话: {self.sale['customer_phone'] or ''}
        备注: {self.sale['remark'] or ''}
        时间: {self.sale['created_at']}
        '''
        info_label = QLabel(info_text)
        info_layout.addWidget(info_label)
        
        layout.addWidget(info_group)
        
        items_group = QGroupBox('商品明细')
        items_layout = QVBoxLayout(items_group)
        
        items_table = QTableWidget()
        items_table.setColumnCount(5)
        items_table.setHorizontalHeaderLabels(['商品名称', '单价', '数量', '小计', ''])
        items_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        items_table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        items = self.sale.get('items', [])
        items_table.setRowCount(len(items))
        
        for row, item in enumerate(items):
            items_table.setItem(row, 0, QTableWidgetItem(item['product_name']))
            items_table.setItem(row, 1, QTableWidgetItem(f'¥{item["price"]:.2f}'))
            items_table.setItem(row, 2, QTableWidgetItem(str(item['quantity'])))
            items_table.setItem(row, 3, QTableWidgetItem(f'¥{item["subtotal"]:.2f}'))
        
        items_layout.addWidget(items_table)
        layout.addWidget(items_group)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        close_btn = QPushButton('关闭')
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        
        layout.addLayout(btn_layout)


class SalesStatisticsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('销售统计')
        self.setMinimumSize(800, 600)
        self.init_ui()
        self.load_statistics()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel('开始日期:'))
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-30))
        self.start_date.setCalendarPopup(True)
        filter_layout.addWidget(self.start_date)
        
        filter_layout.addWidget(QLabel('结束日期:'))
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        filter_layout.addWidget(self.end_date)
        
        query_btn = QPushButton('查询')
        query_btn.clicked.connect(self.load_statistics)
        filter_layout.addWidget(query_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(5)
        self.stats_table.setHorizontalHeaderLabels(['日期', '订单数', '商品总额', '优惠金额', '实收金额'])
        self.stats_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.stats_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.stats_table)
        
        summary_group = QGroupBox('汇总')
        summary_layout = QVBoxLayout(summary_group)
        
        self.summary_label = QLabel()
        summary_layout.addWidget(self.summary_label)
        
        layout.addWidget(summary_group)
    
    def load_statistics(self):
        start_date = self.start_date.date().toString('yyyy-MM-dd')
        end_date = self.end_date.date().toString('yyyy-MM-dd')
        
        daily_sales = sale_manager.get_daily_sales(start_date, end_date)
        total_stats = sale_manager.get_sales_statistics(start_date, end_date)
        
        self.stats_table.setRowCount(len(daily_sales))
        
        for row, sale in enumerate(daily_sales):
            self.stats_table.setItem(row, 0, QTableWidgetItem(sale['sale_date']))
            self.stats_table.setItem(row, 1, QTableWidgetItem(str(sale['total_orders'])))
            self.stats_table.setItem(row, 2, QTableWidgetItem(f'¥{sale["total_amount"]:.2f}'))
            self.stats_table.setItem(row, 3, QTableWidgetItem(f'¥{sale["total_discount"]:.2f}'))
            self.stats_table.setItem(row, 4, QTableWidgetItem(f'¥{sale["total_actual_amount"]:.2f}'))
        
        summary_text = f'''
        总订单数: {total_stats['total_orders']}
        商品总额: ¥{total_stats['total_amount']:.2f}
        优惠金额: ¥{total_stats['total_discount']:.2f}
        实收金额: ¥{total_stats['total_actual_amount']:.2f}
        '''
        self.summary_label.setText(summary_text)


class HotProductsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('热门商品排行')
        self.setMinimumSize(700, 500)
        self.init_ui()
        self.load_hot_products()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel('统计天数:'))
        self.days_combo = QComboBox()
        self.days_combo.addItems(['7天', '14天', '30天', '90天'])
        self.days_combo.setCurrentIndex(2)
        filter_layout.addWidget(self.days_combo)
        
        query_btn = QPushButton('查询')
        query_btn.clicked.connect(self.load_hot_products)
        filter_layout.addWidget(query_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        self.products_table = QTableWidget()
        self.products_table.setColumnCount(5)
        self.products_table.setHorizontalHeaderLabels(['排名', '商品名称', '销售数量', '销售金额', ''])
        self.products_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.products_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.products_table)
    
    def load_hot_products(self):
        days_map = {'7天': 7, '14天': 14, '30天': 30, '90天': 90}
        days = days_map.get(self.days_combo.currentText(), 30)
        
        products = statistics_manager.get_hot_products_ranking(days=days, limit=20)
        self.products_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.products_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            self.products_table.setItem(row, 1, QTableWidgetItem(product['product_name']))
            self.products_table.setItem(row, 2, QTableWidgetItem(str(product['total_quantity'])))
            self.products_table.setItem(row, 3, QTableWidgetItem(f'¥{product["total_amount"]:.2f}'))


class InventoryStatisticsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('库存统计')
        self.setMinimumSize(700, 500)
        self.init_ui()
        self.load_statistics()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        summary_group = QGroupBox('库存汇总')
        summary_layout = QVBoxLayout(summary_group)
        
        self.summary_label = QLabel()
        summary_layout.addWidget(self.summary_label)
        
        layout.addWidget(summary_group)
        
        self.category_table = QTableWidget()
        self.category_table.setColumnCount(5)
        self.category_table.setHorizontalHeaderLabels(['分类', '商品数', '总库存', '库存价值', ''])
        self.category_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.category_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.category_table)
    
    def load_statistics(self):
        inventory_summary = inventory_manager.get_inventory_summary()
        category_stats = statistics_manager.get_inventory_value_by_category()
        
        summary_text = f'''
        总商品数: {inventory_summary['total_products']}
        总库存数量: {inventory_summary['total_stock']}
        总库存价值: ¥{inventory_summary['total_inventory_value']:.2f}
        库存预警商品数: {inventory_summary['low_stock_count']}
        '''
        self.summary_label.setText(summary_text)
        
        self.category_table.setRowCount(len(category_stats))
        
        for row, stat in enumerate(category_stats):
            self.category_table.setItem(row, 0, QTableWidgetItem(stat['category_name'] or '无分类'))
            self.category_table.setItem(row, 1, QTableWidgetItem(str(stat['product_count'])))
            self.category_table.setItem(row, 2, QTableWidgetItem(str(stat['total_stock'])))
            self.category_table.setItem(row, 3, QTableWidgetItem(f'¥{stat["total_value"]:.2f}'))


class UserManagementDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('用户管理')
        self.setMinimumSize(800, 500)
        self.init_ui()
        self.load_users()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        add_btn = QPushButton('新增用户')
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
        """)
        add_btn.clicked.connect(self.add_user)
        btn_layout.addWidget(add_btn)
        
        layout.addLayout(btn_layout)
        
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(7)
        self.user_table.setHorizontalHeaderLabels([
            'ID', '用户名', '姓名', '角色', '电话', '最后登录', '操作'
        ])
        self.user_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.user_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.user_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.user_table)
    
    def load_users(self):
        users = user_manager.get_all_users()
        self.user_table.setRowCount(len(users))
        
        for row, user in enumerate(users):
            self.user_table.setItem(row, 0, QTableWidgetItem(str(user['id'])))
            self.user_table.setItem(row, 1, QTableWidgetItem(user['username']))
            self.user_table.setItem(row, 2, QTableWidgetItem(user['real_name'] or ''))
            
            role_text = '管理员' if user['role'] == 'admin' else '收银员'
            self.user_table.setItem(row, 3, QTableWidgetItem(role_text))
            self.user_table.setItem(row, 4, QTableWidgetItem(user['phone'] or ''))
            self.user_table.setItem(row, 5, QTableWidgetItem(user['last_login'] or ''))
            
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(5, 2, 5, 2)
            
            edit_btn = QPushButton('编辑')
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1890ff;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    font-size: 12px;
                }
            """)
            edit_btn.clicked.connect(lambda checked, uid=user['id']: self.edit_user(uid))
            action_layout.addWidget(edit_btn)
            
            if user['id'] != user_manager.current_user['id']:
                delete_btn = QPushButton('删除')
                delete_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #ff4d4f;
                        color: white;
                        border: none;
                        padding: 5px 10px;
                        font-size: 12px;
                    }
                """)
                delete_btn.clicked.connect(lambda checked, uid=user['id']: self.delete_user(uid))
                action_layout.addWidget(delete_btn)
            
            action_layout.addStretch()
            self.user_table.setCellWidget(row, 6, action_widget)
    
    def add_user(self):
        dialog = UserEditDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_users()
    
    def edit_user(self, user_id):
        user = user_manager.get_user_by_id(user_id)
        if user:
            dialog = UserEditDialog(self, user)
            if dialog.exec_() == QDialog.Accepted:
                self.load_users()
    
    def delete_user(self, user_id):
        reply = QMessageBox.question(
            self, '确认删除',
            '确定要删除这个用户吗？',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, message = user_manager.delete_user(user_id)
            if success:
                QMessageBox.information(self, '删除成功', '用户已删除')
                self.load_users()
            else:
                QMessageBox.warning(self, '删除失败', message)


class UserEditDialog(QDialog):
    def __init__(self, parent=None, user=None):
        super().__init__(parent)
        self.user = user
        self.setWindowTitle('新增用户' if user is None else '编辑用户')
        self.setMinimumWidth(400)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        form_layout = QVBoxLayout()
        
        username_layout = QHBoxLayout()
        username_layout.addWidget(QLabel('用户名:*'))
        self.username_input = QLineEdit()
        if self.user:
            self.username_input.setText(self.user['username'])
            self.username_input.setEnabled(False)
        username_layout.addWidget(self.username_input)
        form_layout.addLayout(username_layout)
        
        if self.user is None:
            password_layout = QHBoxLayout()
            password_layout.addWidget(QLabel('密码:*'))
            self.password_input = QLineEdit()
            self.password_input.setEchoMode(QLineEdit.Password)
            password_layout.addWidget(self.password_input)
            form_layout.addLayout(password_layout)
        
        real_name_layout = QHBoxLayout()
        real_name_layout.addWidget(QLabel('姓名:'))
        self.real_name_input = QLineEdit()
        if self.user:
            self.real_name_input.setText(self.user['real_name'] or '')
        real_name_layout.addWidget(self.real_name_input)
        form_layout.addLayout(real_name_layout)
        
        role_layout = QHBoxLayout()
        role_layout.addWidget(QLabel('角色:'))
        self.role_combo = QComboBox()
        self.role_combo.addItems(['收银员', '管理员'])
        if self.user:
            index = 0 if self.user['role'] == 'cashier' else 1
            self.role_combo.setCurrentIndex(index)
        role_layout.addWidget(self.role_combo)
        form_layout.addLayout(role_layout)
        
        phone_layout = QHBoxLayout()
        phone_layout.addWidget(QLabel('电话:'))
        self.phone_input = QLineEdit()
        if self.user:
            self.phone_input.setText(self.user['phone'] or '')
        phone_layout.addWidget(self.phone_input)
        form_layout.addLayout(phone_layout)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton('取消')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton('保存')
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
        """)
        save_btn.clicked.connect(self.save_user)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def save_user(self):
        username = self.username_input.text().strip()
        if not username:
            QMessageBox.warning(self, '警告', '请输入用户名！')
            return
        
        if self.user is None:
            password = self.password_input.text()
            if not password:
                QMessageBox.warning(self, '警告', '请输入密码！')
                return
        
        real_name = self.real_name_input.text().strip() or None
        role = 'admin' if self.role_combo.currentIndex() == 1 else 'cashier'
        phone = self.phone_input.text().strip() or None
        
        if self.user is None:
            success, result = user_manager.create_user(
                username=username,
                password=password,
                role=role,
                real_name=real_name,
                phone=phone
            )
        else:
            data = {
                'real_name': real_name,
                'role': role,
                'phone': phone
            }
            success = user_manager.update_user(self.user['id'], data)
            result = '更新成功' if success else '更新失败'
        
        if success:
            QMessageBox.information(self, '成功', '保存成功')
            self.accept()
        else:
            QMessageBox.warning(self, '失败', result)


class SystemSettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('系统设置')
        self.setMinimumSize(500, 400)
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        form_layout = QVBoxLayout()
        
        store_name_layout = QHBoxLayout()
        store_name_layout.addWidget(QLabel('超市名称:'))
        self.store_name_input = QLineEdit()
        store_name_layout.addWidget(self.store_name_input)
        form_layout.addLayout(store_name_layout)
        
        store_address_layout = QHBoxLayout()
        store_address_layout.addWidget(QLabel('超市地址:'))
        self.store_address_input = QLineEdit()
        store_address_layout.addWidget(self.store_address_input)
        form_layout.addLayout(store_address_layout)
        
        store_phone_layout = QHBoxLayout()
        store_phone_layout.addWidget(QLabel('联系电话:'))
        self.store_phone_input = QLineEdit()
        store_phone_layout.addWidget(self.store_phone_input)
        form_layout.addLayout(store_phone_layout)
        
        invoice_prefix_layout = QHBoxLayout()
        invoice_prefix_layout.addWidget(QLabel('销售单号前缀:'))
        self.invoice_prefix_input = QLineEdit()
        invoice_prefix_layout.addWidget(self.invoice_prefix_input)
        form_layout.addLayout(invoice_prefix_layout)
        
        inventory_warning_layout = QHBoxLayout()
        inventory_warning_layout.addWidget(QLabel('库存预警阈值:'))
        self.inventory_warning_input = QSpinBox()
        self.inventory_warning_input.setRange(0, 999999)
        inventory_warning_layout.addWidget(self.inventory_warning_input)
        form_layout.addLayout(inventory_warning_layout)
        
        layout.addLayout(form_layout)
        
        layout.addStretch()
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton('取消')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton('保存')
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
        """)
        save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
    
    def load_settings(self):
        settings = system_manager.get_system_settings()
        
        self.store_name_input.setText(settings.get('store_name', {}).get('value', ''))
        self.store_address_input.setText(settings.get('store_address', {}).get('value', ''))
        self.store_phone_input.setText(settings.get('store_phone', {}).get('value', ''))
        self.invoice_prefix_input.setText(settings.get('invoice_prefix', {}).get('value', 'XS'))
        
        warning_value = settings.get('inventory_warning', {}).get('value', '10')
        try:
            self.inventory_warning_input.setValue(int(warning_value))
        except:
            self.inventory_warning_input.setValue(10)
    
    def save_settings(self):
        system_manager.update_setting('store_name', self.store_name_input.text().strip())
        system_manager.update_setting('store_address', self.store_address_input.text().strip())
        system_manager.update_setting('store_phone', self.store_phone_input.text().strip())
        system_manager.update_setting('invoice_prefix', self.invoice_prefix_input.text().strip())
        system_manager.update_setting('inventory_warning', str(self.inventory_warning_input.value()))
        
        QMessageBox.information(self, '成功', '设置已保存')
        self.accept()


class SystemLogsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('操作日志')
        self.setMinimumSize(900, 600)
        self.init_ui()
        self.load_logs()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel('开始日期:'))
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate().addDays(-7))
        self.start_date.setCalendarPopup(True)
        filter_layout.addWidget(self.start_date)
        
        filter_layout.addWidget(QLabel('结束日期:'))
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        filter_layout.addWidget(self.end_date)
        
        filter_layout.addWidget(QLabel('模块:'))
        self.module_combo = QComboBox()
        self.module_combo.addItem('全部', '')
        self.module_combo.addItem('用户管理', '用户管理')
        self.module_combo.addItem('商品管理', '商品管理')
        self.module_combo.addItem('库存管理', '库存管理')
        self.module_combo.addItem('销售管理', '销售管理')
        self.module_combo.addItem('系统管理', '系统管理')
        filter_layout.addWidget(self.module_combo)
        
        query_btn = QPushButton('查询')
        query_btn.clicked.connect(self.load_logs)
        filter_layout.addWidget(query_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(7)
        self.logs_table.setHorizontalHeaderLabels([
            '时间', '级别', '模块', '操作', '用户', '消息', ''
        ])
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.logs_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.logs_table)
    
    def load_logs(self):
        start_date = self.start_date.date().toString('yyyy-MM-dd')
        end_date = self.end_date.date().toString('yyyy-MM-dd')
        module = self.module_combo.currentData()
        
        logs = system_manager.get_logs(
            module=module if module else None,
            start_date=start_date,
            end_date=end_date,
            limit=100
        )
        
        self.logs_table.setRowCount(len(logs))
        
        for row, log in enumerate(logs):
            self.logs_table.setItem(row, 0, QTableWidgetItem(log['created_at']))
            self.logs_table.setItem(row, 1, QTableWidgetItem(log['level']))
            self.logs_table.setItem(row, 2, QTableWidgetItem(log['module'] or ''))
            self.logs_table.setItem(row, 3, QTableWidgetItem(log['action'] or ''))
            self.logs_table.setItem(row, 4, QTableWidgetItem(log['username'] or ''))
            self.logs_table.setItem(row, 5, QTableWidgetItem(log['message'] or ''))