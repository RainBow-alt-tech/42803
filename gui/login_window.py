import sys
import os
import logging
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QLineEdit, 
                             QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox,
                             QFrame, QCheckBox, QSpacerItem, QSizePolicy)
from PyQt5.QtGui import QFont, QColor, QPalette, QLinearGradient, QPainter, QPen
from PyQt5.QtCore import Qt, QSize, QSettings, pyqtSignal, QTimer

logger = logging.getLogger(__name__)

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.user_manager import user_manager

class GradientFrame(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAutoFillBackground(True)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor('#1890ff'))
        gradient.setColorAt(1, QColor('#096dd9'))
        
        painter.fillRect(self.rect(), gradient)
        super().paintEvent(event)

class LoginWindow(QWidget):
    login_successful = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.main_window = None
        self.settings = QSettings('Supermarket', 'Login')
        self.init_ui()
        self.load_saved_credentials()
    
    def init_ui(self):
        self.setWindowTitle('超市管理系统 - 登录')
        self.setFixedSize(480, 600)
        self.setWindowFlags(Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint)
        
        self.setStyleSheet("""
            QWidget {
                background-color: #ffffff;
            }
            QLineEdit {
                padding: 12px 15px;
                border: 1px solid #d9d9d9;
                border-radius: 6px;
                font-size: 14px;
                background-color: white;
                min-height: 24px;
            }
            QLineEdit:focus {
                border-color: #1890ff;
            }
            QLineEdit:hover {
                border-color: #40a9ff;
            }
            QPushButton {
                padding: 12px 20px;
                border-radius: 6px;
                font-size: 15px;
                font-weight: bold;
                min-height: 24px;
                border: none;
            }
            QCheckBox {
                font-size: 13px;
                color: #666666;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 3px;
                border: 1px solid #d9d9d9;
            }
            QCheckBox::indicator:checked {
                background-color: #1890ff;
                border-color: #1890ff;
            }
        """)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header_frame = GradientFrame()
        header_frame.setMinimumHeight(150)
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(0, 30, 0, 0)
        
        title_label = QLabel('超市管理系统')
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont('Microsoft YaHei', 28, QFont.Bold))
        title_label.setStyleSheet('color: white; background-color: transparent;')
        
        subtitle_label = QLabel('Supermarket Management System')
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFont(QFont('Arial', 11))
        subtitle_label.setStyleSheet('color: rgba(255, 255, 255, 0.8); background-color: transparent;')
        
        header_layout.addWidget(title_label)
        header_layout.addWidget(subtitle_label)
        header_layout.addStretch()
        
        main_layout.addWidget(header_frame)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(40, 30, 40, 30)
        content_layout.setSpacing(20)
        
        form_group = QFrame()
        form_group.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 8px;
            }
        """)
        form_layout = QVBoxLayout(form_group)
        form_layout.setContentsMargins(20, 25, 20, 25)
        form_layout.setSpacing(18)
        
        username_container = QVBoxLayout()
        username_container.setSpacing(8)
        
        username_label = QLabel('用户名')
        username_label.setFont(QFont('Microsoft YaHei', 12))
        username_label.setStyleSheet('color: #333333; font-weight: bold;')
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText('请输入用户名')
        self.username_input.setMinimumHeight(40)
        self.username_input.returnPressed.connect(self.on_username_return_pressed)
        
        username_container.addWidget(username_label)
        username_container.addWidget(self.username_input)
        form_layout.addLayout(username_container)
        
        password_container = QVBoxLayout()
        password_container.setSpacing(8)
        
        password_label = QLabel('密码')
        password_label.setFont(QFont('Microsoft YaHei', 12))
        password_label.setStyleSheet('color: #333333; font-weight: bold;')
        
        password_input_layout = QHBoxLayout()
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText('请输入密码')
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(40)
        self.password_input.returnPressed.connect(self.do_login)
        
        self.toggle_password_btn = QPushButton('显示')
        self.toggle_password_btn.setCheckable(True)
        self.toggle_password_btn.setMinimumWidth(60)
        self.toggle_password_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #1890ff;
                font-size: 13px;
                font-weight: normal;
                padding: 5px 10px;
                border: none;
            }
            QPushButton:hover {
                color: #40a9ff;
            }
        """)
        self.toggle_password_btn.clicked.connect(self.toggle_password_visibility)
        
        password_input_layout.addWidget(self.password_input)
        password_input_layout.addWidget(self.toggle_password_btn)
        
        password_container.addWidget(password_label)
        password_container.addLayout(password_input_layout)
        form_layout.addLayout(password_container)
        
        options_layout = QHBoxLayout()
        
        self.remember_checkbox = QCheckBox('记住密码')
        self.remember_checkbox.setStyleSheet("""
            QCheckBox {
                color: #666666;
                font-size: 13px;
            }
        """)
        
        self.auto_login_checkbox = QCheckBox('自动登录')
        self.auto_login_checkbox.setStyleSheet("""
            QCheckBox {
                color: #666666;
                font-size: 13px;
            }
        """)
        
        options_layout.addWidget(self.remember_checkbox)
        options_layout.addWidget(self.auto_login_checkbox)
        options_layout.addStretch()
        
        form_layout.addLayout(options_layout)
        
        content_layout.addWidget(form_group)
        
        self.login_btn = QPushButton('登 录')
        self.login_btn.setMinimumHeight(45)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #1890ff;
                color: white;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #40a9ff;
            }
            QPushButton:pressed {
                background-color: #096dd9;
            }
        """)
        self.login_btn.clicked.connect(self.do_login)
        content_layout.addWidget(self.login_btn)
        
        tip_label = QLabel('首次使用请用默认账号登录：admin / admin123')
        tip_label.setAlignment(Qt.AlignCenter)
        tip_label.setStyleSheet('color: #999999; font-size: 12px;')
        content_layout.addWidget(tip_label)
        
        content_layout.addStretch()
        
        main_layout.addWidget(content_widget)
        
        self.setLayout(main_layout)
        
        self.center()
        
        QTimer.singleShot(100, self.check_auto_login)
    
    def center(self):
        screen = QApplication.primaryScreen().geometry()
        size = self.geometry()
        self.move((screen.width() - size.width()) // 2,
                  (screen.height() - size.height()) // 2)
    
    def load_saved_credentials(self):
        try:
            remember = self.settings.value('remember_password', False, type=bool)
            username = self.settings.value('username', '')
            password = self.settings.value('password', '')
            auto_login = self.settings.value('auto_login', False, type=bool)
            
            self.remember_checkbox.setChecked(remember)
            self.auto_login_checkbox.setChecked(auto_login)
            
            if remember:
                self.username_input.setText(username)
                self.password_input.setText(password)
            
            logger.info("已加载保存的登录凭据")
        except Exception as e:
            logger.warning(f"加载保存的凭据时出错: {e}")
    
    def save_credentials(self):
        try:
            username = self.username_input.text().strip()
            password = self.password_input.text()
            remember = self.remember_checkbox.isChecked()
            auto_login = self.auto_login_checkbox.isChecked()
            
            self.settings.setValue('remember_password', remember)
            self.settings.setValue('auto_login', auto_login)
            
            if remember:
                self.settings.setValue('username', username)
                self.settings.setValue('password', password)
            else:
                self.settings.remove('username')
                self.settings.remove('password')
                self.settings.setValue('auto_login', False)
            
            logger.info("登录凭据已保存")
        except Exception as e:
            logger.error(f"保存凭据时出错: {e}")
    
    def check_auto_login(self):
        if self.auto_login_checkbox.isChecked():
            username = self.username_input.text().strip()
            password = self.password_input.text()
            if username and password:
                self.do_login(silent=True)
    
    def on_username_return_pressed(self):
        if self.password_input.text():
            self.do_login()
        else:
            self.password_input.setFocus()
    
    def toggle_password_visibility(self):
        if self.toggle_password_btn.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.toggle_password_btn.setText('隐藏')
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.toggle_password_btn.setText('显示')
    
    def do_login(self, silent=False):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            if not silent:
                QMessageBox.warning(self, '警告', '请输入用户名和密码！')
            return
        
        try:
            self.login_btn.setEnabled(False)
            self.login_btn.setText('登录中...')
            QApplication.processEvents()
            
            success, message = user_manager.login(username, password)
            
            if success:
                self.save_credentials()
                
                if not silent:
                    QMessageBox.information(self, '登录成功', message)
                
                logger.info(f"用户 {username} 登录成功")
                self.login_successful.emit()
                self.open_main_window()
            else:
                if not silent:
                    QMessageBox.warning(self, '登录失败', message)
                logger.warning(f"用户 {username} 登录失败: {message}")
                
        except Exception as e:
            logger.error(f"登录过程中发生异常: {e}", exc_info=True)
            if not silent:
                QMessageBox.critical(self, '错误', f'登录时发生错误：{str(e)}')
        finally:
            self.login_btn.setEnabled(True)
            self.login_btn.setText('登 录')
    
    def open_main_window(self):
        try:
            from gui.main_window import MainWindow
            self.main_window = MainWindow()
            self.main_window.show()
            self.close()
            logger.info("主窗口已打开")
        except Exception as e:
            logger.error(f"打开主窗口时出错: {e}", exc_info=True)
            QMessageBox.critical(self, '错误', f'打开主窗口时发生错误：{str(e)}')
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            if self.focusWidget() not in [self.username_input, self.password_input]:
                self.do_login()
        super().keyPressEvent(event)
    
    def closeEvent(self, event):
        logger.info("登录窗口关闭")
        event.accept()
