import sys
import os
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QDialog, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QTableWidget,
                             QTableWidgetItem, QFrame, QLineEdit, QComboBox,
                             QDoubleSpinBox, QSpinBox, QMessageBox, QHeaderView,
                             QGroupBox, QSplitter)
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt, QSize

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.user_manager import user_manager
from modules.product_manager import product_manager
from modules.sale_manager import sale_manager

class POSWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('收银台')
        self.setMinimumSize(1200, 700)
        self.cart_items = []
        self.init_ui()
    
    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(10)
        
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setSpacing(10)
        
        search_group = QGroupBox('商品搜索')
        search_layout = QVBoxLayout(search_group)
        
        search_input_layout = QHBoxLayout()
        search_input_layout.addWidget(QLabel('条码/名称:'))
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText('输入商品条码或名称，按回车添加')
        self.search_input.returnPressed.connect(self.search_and_add_product)
        search_input_layout.addWidget(self.search_input)
        
        search_btn = QPushButton('搜索')
        search_btn.clicked.connect(self.search_product)
        search_input_layout.addWidget(search_btn)
        
        search_layout.addLayout(search_input_layout)
        
        self.search_results_table = QTableWidget()
        self.search_results_table.setColumnCount(5)
        self.search_results_table.setHorizontalHeaderLabels(['条码', '名称', '售价', '库存', '操作'])
        self.search_results_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.search_results_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.search_results_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.search_results_table.setMaximumHeight(150)
        search_layout.addWidget(self.search_results_table)
        
        left_layout.addWidget(search_group)
        
        quick_group = QGroupBox('快捷商品')
        quick_layout = QVBoxLayout(quick_group)
        
        quick_btn_layout = QHBoxLayout()
        
        from modules.product_manager import product_manager
        products = product_manager.get_all_products()
        quick_products = products[:8] if len(products) > 8 else products
        
        for product in quick_products:
            btn = QPushButton(f'{product["name"]}\n¥{product["price"]:.2f}')
            btn.setMinimumSize(100, 60)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #e6f7ff;
                    border: 1px solid #91d5ff;
                    border-radius: 5px;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #bae7ff;
                }
            """)
            btn.clicked.connect(lambda checked, p=product: self.add_product_to_cart(p))
            quick_btn_layout.addWidget(btn)
        
        quick_layout.addLayout(quick_btn_layout)
        left_layout.addWidget(quick_group)
        
        left_layout.addStretch()
        
        main_layout.addWidget(left_widget, stretch=1)
        
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setSpacing(10)
        
        cart_group = QGroupBox('购物车')
        cart_layout = QVBoxLayout(cart_group)
        
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(6)
        self.cart_table.setHorizontalHeaderLabels(['商品名称', '单价', '数量', '小计', '库存', '操作'])
        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.cart_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectRows)
        cart_layout.addWidget(self.cart_table)
        
        right_layout.addWidget(cart_group)
        
        summary_group = QGroupBox('结算信息')
        summary_layout = QVBoxLayout(summary_group)
        
        info_layout = QHBoxLayout()
        
        total_label = QLabel('商品总数:')
        total_label.setFont(QFont('Microsoft YaHei', 12))
        info_layout.addWidget(total_label)
        
        self.total_count_label = QLabel('0')
        self.total_count_label.setFont(QFont('Microsoft YaHei', 14, QFont.Bold))
        self.total_count_label.setStyleSheet('color: #1890ff;')
        info_layout.addWidget(self.total_count_label)
        
        info_layout.addSpacing(30)
        
        amount_label = QLabel('商品金额:')
        amount_label.setFont(QFont('Microsoft YaHei', 12))
        info_layout.addWidget(amount_label)
        
        self.total_amount_label = QLabel('¥0.00')
        self.total_amount_label.setFont(QFont('Microsoft YaHei', 16, QFont.Bold))
        self.total_amount_label.setStyleSheet('color: #ff4d4f;')
        info_layout.addWidget(self.total_amount_label)
        
        info_layout.addStretch()
        
        discount_layout = QHBoxLayout()
        discount_layout.addWidget(QLabel('优惠金额:'))
        
        self.discount_input = QDoubleSpinBox()
        self.discount_input.setRange(0, 999999)
        self.discount_input.setDecimals(2)
        self.discount_input.setPrefix('¥')
        self.discount_input.setMinimumWidth(120)
        self.discount_input.valueChanged.connect(self.update_summary)
        discount_layout.addWidget(self.discount_input)
        
        info_layout.addLayout(discount_layout)
        
        summary_layout.addLayout(info_layout)
        
        actual_layout = QHBoxLayout()
        actual_layout.addSpacing(20)
        
        actual_label = QLabel('应收金额:')
        actual_label.setFont(QFont('Microsoft YaHei', 12))
        actual_layout.addWidget(actual_label)
        
        self.actual_amount_label = QLabel('¥0.00')
        self.actual_amount_label.setFont(QFont('Microsoft YaHei', 20, QFont.Bold))
        self.actual_amount_label.setStyleSheet('color: #ff4d4f;')
        actual_layout.addWidget(self.actual_amount_label)
        
        actual_layout.addStretch()
        
        summary_layout.addLayout(actual_layout)
        
        payment_group = QGroupBox('收款')
        payment_layout = QVBoxLayout(payment_group)
        
        payment_method_layout = QHBoxLayout()
        payment_method_layout.addWidget(QLabel('支付方式:'))
        
        self.payment_method_combo = QComboBox()
        self.payment_method_combo.addItems(['现金', '微信支付', '支付宝', '银行卡', '其他'])
        self.payment_method_combo.setMinimumWidth(150)
        payment_method_layout.addWidget(self.payment_method_combo)
        
        payment_method_layout.addSpacing(20)
        
        payment_method_layout.addWidget(QLabel('收款金额:'))
        
        self.received_input = QDoubleSpinBox()
        self.received_input.setRange(0, 999999)
        self.received_input.setDecimals(2)
        self.received_input.setPrefix('¥')
        self.received_input.setMinimumWidth(150)
        payment_method_layout.addWidget(self.received_input)
        
        payment_method_layout.addSpacing(10)
        
        change_label = QLabel('找零:')
        change_label.setFont(QFont('Microsoft YaHei', 12, QFont.Bold))
        payment_method_layout.addWidget(change_label)
        
        self.change_label = QLabel('¥0.00')
        self.change_label.setFont(QFont('Microsoft YaHei', 14, QFont.Bold))
        self.change_label.setStyleSheet('color: #52c41a;')
        payment_method_layout.addWidget(self.change_label)
        
        payment_method_layout.addStretch()
        
        calc_btn = QPushButton('计算找零')
        calc_btn.clicked.connect(self.calculate_change)
        payment_method_layout.addWidget(calc_btn)
        
        payment_layout.addLayout(payment_method_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        clear_btn = QPushButton('清空购物车')
        clear_btn.setMinimumWidth(120)
        clear_btn.setMinimumHeight(40)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #faad14;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #ffc53d;
            }
        """)
        clear_btn.clicked.connect(self.clear_cart)
        btn_layout.addWidget(clear_btn)
        
        btn_layout.addSpacing(20)
        
        checkout_btn = QPushButton('确认收款')
        checkout_btn.setMinimumWidth(150)
        checkout_btn.setMinimumHeight(40)
        checkout_btn.setStyleSheet("""
            QPushButton {
                background-color: #52c41a;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #73d13d;
            }
        """)
        checkout_btn.clicked.connect(self.checkout)
        btn_layout.addWidget(checkout_btn)
        
        payment_layout.addLayout(btn_layout)
        
        right_layout.addWidget(summary_group)
        right_layout.addWidget(payment_group)
        
        main_layout.addWidget(right_widget, stretch=1)
        
        self.update_summary()
    
    def search_product(self):
        keyword = self.search_input.text().strip()
        if not keyword:
            return
        
        products = product_manager.search_products(keyword)
        self.display_search_results(products)
    
    def search_and_add_product(self):
        keyword = self.search_input.text().strip()
        if not keyword:
            return
        
        product = product_manager.get_product_by_barcode(keyword)
        if product:
            self.add_product_to_cart(product)
            self.search_input.clear()
            self.search_results_table.setRowCount(0)
            return
        
        products = product_manager.search_products(keyword)
        if len(products) == 1:
            self.add_product_to_cart(products[0])
            self.search_input.clear()
            self.search_results_table.setRowCount(0)
        else:
            self.display_search_results(products)
    
    def display_search_results(self, products):
        self.search_results_table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.search_results_table.setItem(row, 0, QTableWidgetItem(product['barcode'] or ''))
            self.search_results_table.setItem(row, 1, QTableWidgetItem(product['name']))
            self.search_results_table.setItem(row, 2, QTableWidgetItem(f'¥{product["price"]:.2f}'))
            self.search_results_table.setItem(row, 3, QTableWidgetItem(str(product['stock'])))
            
            add_btn = QPushButton('添加')
            add_btn.setStyleSheet("""
                QPushButton {
                    background-color: #1890ff;
                    color: white;
                    border: none;
                    padding: 5px 10px;
                    font-size: 12px;
                }
            """)
            add_btn.clicked.connect(lambda checked, p=product: self.add_product_to_cart(p))
            
            widget = QWidget()
            layout = QHBoxLayout(widget)
            layout.setContentsMargins(5, 2, 5, 2)
            layout.addWidget(add_btn)
            layout.addStretch()
            
            self.search_results_table.setCellWidget(row, 4, widget)
    
    def add_product_to_cart(self, product):
        for item in self.cart_items:
            if item['id'] == product['id']:
                if item['quantity'] + 1 > product['stock']:
                    QMessageBox.warning(self, '库存不足', f'商品 {product["name"]} 库存不足！')
                    return
                item['quantity'] += 1
                self.update_cart_display()
                return
        
        if product['stock'] <= 0:
            QMessageBox.warning(self, '库存不足', f'商品 {product["name"]} 库存为0！')
            return
        
        self.cart_items.append({
            'id': product['id'],
            'name': product['name'],
            'price': product['price'],
            'quantity': 1,
            'stock': product['stock']
        })
        
        self.update_cart_display()
    
    def update_cart_display(self):
        self.cart_table.setRowCount(len(self.cart_items))
        
        for row, item in enumerate(self.cart_items):
            self.cart_table.setItem(row, 0, QTableWidgetItem(item['name']))
            self.cart_table.setItem(row, 1, QTableWidgetItem(f'¥{item["price"]:.2f}'))
            self.cart_table.setItem(row, 2, QTableWidgetItem(str(item['quantity'])))
            
            subtotal = item['price'] * item['quantity']
            self.cart_table.setItem(row, 3, QTableWidgetItem(f'¥{subtotal:.2f}'))
            
            self.cart_table.setItem(row, 4, QTableWidgetItem(str(item['stock'])))
            
            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(5, 2, 5, 2)
            
            minus_btn = QPushButton('-')
            minus_btn.setMaximumWidth(30)
            minus_btn.clicked.connect(lambda checked, r=row: self.decrease_quantity(r))
            action_layout.addWidget(minus_btn)
            
            plus_btn = QPushButton('+')
            plus_btn.setMaximumWidth(30)
            plus_btn.clicked.connect(lambda checked, r=row: self.increase_quantity(r))
            action_layout.addWidget(plus_btn)
            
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
            delete_btn.clicked.connect(lambda checked, r=row: self.remove_from_cart(r))
            action_layout.addWidget(delete_btn)
            
            action_layout.addStretch()
            self.cart_table.setCellWidget(row, 5, action_widget)
        
        self.update_summary()
    
    def increase_quantity(self, row):
        item = self.cart_items[row]
        if item['quantity'] + 1 > item['stock']:
            QMessageBox.warning(self, '库存不足', f'商品 {item["name"]} 库存不足！')
            return
        item['quantity'] += 1
        self.update_cart_display()
    
    def decrease_quantity(self, row):
        item = self.cart_items[row]
        if item['quantity'] > 1:
            item['quantity'] -= 1
            self.update_cart_display()
        else:
            self.remove_from_cart(row)
    
    def remove_from_cart(self, row):
        self.cart_items.pop(row)
        self.update_cart_display()
    
    def clear_cart(self):
        if not self.cart_items:
            return
        
        reply = QMessageBox.question(
            self, '确认清空',
            '确定要清空购物车吗？',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.cart_items = []
            self.update_cart_display()
            self.discount_input.setValue(0)
            self.received_input.setValue(0)
            self.change_label.setText('¥0.00')
    
    def update_summary(self):
        total_count = sum(item['quantity'] for item in self.cart_items)
        total_amount = sum(item['price'] * item['quantity'] for item in self.cart_items)
        discount = self.discount_input.value()
        actual_amount = max(0, total_amount - discount)
        
        self.total_count_label.setText(str(total_count))
        self.total_amount_label.setText(f'¥{total_amount:.2f}')
        self.actual_amount_label.setText(f'¥{actual_amount:.2f}')
    
    def calculate_change(self):
        total_amount = sum(item['price'] * item['quantity'] for item in self.cart_items)
        discount = self.discount_input.value()
        actual_amount = max(0, total_amount - discount)
        received = self.received_input.value()
        
        if received < actual_amount:
            QMessageBox.warning(self, '警告', '收款金额不足！')
            return
        
        change = received - actual_amount
        self.change_label.setText(f'¥{change:.2f}')
    
    def checkout(self):
        if not self.cart_items:
            QMessageBox.warning(self, '警告', '购物车为空！')
            return
        
        total_amount = sum(item['price'] * item['quantity'] for item in self.cart_items)
        discount = self.discount_input.value()
        actual_amount = max(0, total_amount - discount)
        received = self.received_input.value()
        
        if received < actual_amount:
            QMessageBox.warning(self, '警告', '收款金额不足！')
            return
        
        items = []
        for item in self.cart_items:
            items.append({
                'product_id': item['id'],
                'price': item['price'],
                'quantity': item['quantity']
            })
        
        payment_method = self.payment_method_combo.currentText()
        
        success, result = sale_manager.create_sale(
            items=items,
            total_amount=total_amount,
            discount=discount,
            actual_amount=actual_amount,
            payment_method=payment_method,
            cashier_id=user_manager.current_user['id'] if user_manager.current_user else None
        )
        
        if success:
            order_no = result['order_no']
            change = received - actual_amount
            
            QMessageBox.information(
                self, '收款成功',
                f'订单号: {order_no}\n'
                f'应收: ¥{actual_amount:.2f}\n'
                f'实收: ¥{received:.2f}\n'
                f'找零: ¥{change:.2f}'
            )
            
            self.cart_items = []
            self.update_cart_display()
            self.discount_input.setValue(0)
            self.received_input.setValue(0)
            self.change_label.setText('¥0.00')
        else:
            QMessageBox.warning(self, '收款失败', result)
