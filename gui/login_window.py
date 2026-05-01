import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QLineEdit, 
                             QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox,
                             QFrame, QGraphicsDropShadowEffect)
from PyQt5.QtGui import QFont, QColor, QIcon
from PyQt5.QtCore import Qt, QSize

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.user_manager import user_manager

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.main_window = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle('超市管理系统 - 登录')
        self.setFixedSize(450, 550)
        self.setStyleSheet("""
            QWidget {
                background-color: #f0f2f5;
            }
            QLineEdit {
                padding: 12px 15px;
                border: 2px solid #e0e0e0;
                border-radius: 8px;
                font-size: 14px;
                background-color: white;
                min-height: 20px;
            }
            QLineEdit:focus {
                border: 2px solid #1890ff;
            }
            QPushButton {
                padding: 12px 20px;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
                min-height: 20px;
            }
            QPushButton:hover {
                opacity: 0.9;
            }
        """)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(40, 50, 40, 40)
        main_layout.setSpacing(20)
        
        title_frame = QFrame()
        title_layout = QVBoxLayout(title_frame)
        title_layout.setSpacing(10)
        
        title_label = QLabel('超市管理系统')
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont('Microsoft YaHei', 24, QFont.Bold))
        title_label.setStyleSheet('color: #1890ff;')
        
        subtitle_label = QLabel('Supermarket Management System')
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFont(QFont('Arial', 10))
        subtitle_label.setStyleSheet('color: #666666;')
        
        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle_label)
        main_layout.addWidget(title_frame)
        
        main_layout.addSpacing(30)
        
        form_frame = QFrame()
        form_layout = QVBoxLayout(form_frame)
        form_layout.setSpacing(15)
        
        username_layout = QVBoxLayout()
        username_label = QLabel('用户名')
        username_label.setFont(QFont('Microsoft YaHei', 11))
        username_label.setStyleSheet('color: #333333;')
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('请输入用户名')
        self.username_input.setText('admin')
        
        username_layout.addWidget(username_label)
        username_layout.addWidget(self.username_input)
        form_layout.addLayout(username_layout)
        
        password_layout = QVBoxLayout()
        password_label = QLabel('密码')
        password_label.setFont(QFont('Microsoft YaHei', 11))
        password_label.setStyleSheet('color: #333333;')
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('请输入密码')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setText('admin123')
        self.password_input.returnPressed.connect(self.do_login)
        
        password_layout.addWidget(password_label)
        password_layout.addWidget(self.password_input)
        form_layout.addLayout(password_layout)
        
        main_layout.addWidget(form_frame)
        
        main_layout.addSpacing(20)
        
        login_btn = QPushButton('登 录')
        login_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                border: none;
            }
            QPushButton:hover {
                background-color: #40a9ff;
            }
            QPushButton:pressed {
                background-color: #096dd9;
            }
        """)
        login_btn.clicked.connect(self.do_login)
        main_layout.addWidget(login_btn)
        
        main_layout.addSpacing(10)
        
        tip_label = QLabel('默认账号: admin  密码: admin123')
        tip_label.setAlignment(Qt.AlignCenter)
        tip_label.setStyleSheet('color: #999999; font-size: 11px;')
        main_layout.addWidget(tip_label)
        
        main_layout.addStretch()
        
        self.setLayout(main_layout)
        
        self.center()
    
    def center(self):
        screen = QApplication.primaryScreen().geometry()
        size = self.geometry()
        self.move((screen.width() - size.width()) // 2,
                  (screen.height() - size.height()) // 2)
    
    def do_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, '警告', '请输入用户名和密码！')
            return
        
        success, message = user_manager.login(username, password)
        
        if success:
            QMessageBox.information(self, '登录成功', message)
            self.open_main_window()
        else:
            QMessageBox.warning(self, '登录失败', message)
    
    def open_main_window(self):
        from gui.main_window import MainWindow
        self.main_window = MainWindow()
        self.main_window.show()
        self.close()
