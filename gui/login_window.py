import sys
import os
import logging
from PyQt5.QtWidgets import (QApplication, QWidget, QLabel, QLineEdit, 
                             QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox,
                             QFrame, QCheckBox)
from PyQt5.QtGui import QFont, QFontDatabase
from PyQt5.QtCore import Qt, QSettings

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.user_manager import user_manager

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.main_window = None
        self.settings = QSettings('Supermarket', 'Login')
        
        self._init_constants()
        self._init_ui()
        self._load_saved_credentials()
    
    def _init_constants(self):
        self.WINDOW_WIDTH = 480
        self.WINDOW_HEIGHT = 600
        self.PRIMARY_COLOR = '#1890ff'
        self.SECONDARY_COLOR = '#40a9ff'
        self.BACKGROUND_COLOR = '#f0f2f5'
        self.INPUT_BORDER_COLOR = '#d9d9d9'
        self.TEXT_COLOR = '#333333'
        self.SUBTEXT_COLOR = '#666666'
    
    def _init_ui(self):
        try:
            self.setWindowTitle('超市管理系统 - 登录')
            self.setFixedSize(self.WINDOW_WIDTH, self.WINDOW_HEIGHT)
            self.setStyleSheet(self._get_stylesheet())
            
            main_layout = self._create_main_layout()
            self.setLayout(main_layout)
            
            self._center_window()
            
            logger.info("登录窗口初始化成功")
        except Exception as e:
            logger.error(f"登录窗口初始化失败: {str(e)}", exc_info=True)
            QMessageBox.critical(self, '错误', f'界面初始化失败: {str(e)}')
    
    def _get_stylesheet(self):
        return f"""
            QWidget {{
                background-color: {self.BACKGROUND_COLOR};
            }}
            QLineEdit {{
                padding: 14px 16px;
                border: 2px solid {self.INPUT_BORDER_COLOR};
                border-radius: 10px;
                font-size: 15px;
                background-color: white;
                min-height: 24px;
            }}
            QLineEdit:focus {{
                border: 2px solid {self.PRIMARY_COLOR};
            }}
            QLineEdit:disabled {{
                background-color: #f5f5f5;
                color: #999999;
            }}
            QPushButton {{
                padding: 14px 24px;
                border-radius: 10px;
                font-size: 16px;
                font-weight: bold;
                min-height: 24px;
                border: none;
            }}
            QPushButton:hover {{
                opacity: 0.9;
            }}
            QPushButton:pressed {{
                opacity: 0.7;
            }}
            QPushButton:disabled {{
                background-color: #d9d9d9;
                color: #999999;
            }}
            QCheckBox {{
                font-size: 13px;
                color: {self.SUBTEXT_COLOR};
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 2px solid {self.INPUT_BORDER_COLOR};
            }}
            QCheckBox::indicator:checked {{
                background-color: {self.PRIMARY_COLOR};
                border: 2px solid {self.PRIMARY_COLOR};
            }}
            QLabel {{
                color: {self.TEXT_COLOR};
            }}
        """
    
    def _create_main_layout(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(50, 60, 50, 50)
        main_layout.setSpacing(25)
        
        title_section = self._create_title_section()
        main_layout.addWidget(title_section)
        
        main_layout.addSpacing(40)
        
        form_section = self._create_form_section()
        main_layout.addWidget(form_section)
        
        main_layout.addSpacing(20)
        
        checkbox_section = self._create_checkbox_section()
        main_layout.addWidget(checkbox_section)
        
        main_layout.addSpacing(20)
        
        login_button = self._create_login_button()
        main_layout.addWidget(login_button)
        
        main_layout.addSpacing(15)
        
        tip_label = self._create_tip_label()
        main_layout.addWidget(tip_label)
        
        main_layout.addStretch()
        
        return main_layout
    
    def _create_title_section(self):
        frame = QFrame()
        frame.setStyleSheet('QFrame { background-color: transparent; border: none; }')
        layout = QVBoxLayout(frame)
        layout.setSpacing(12)
        
        title_label = QLabel('超市管理系统')
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setFont(QFont('Microsoft YaHei', 28, QFont.Bold))
        title_label.setStyleSheet(f'color: {self.PRIMARY_COLOR};')
        
        subtitle_label = QLabel('Supermarket Management System')
        subtitle_label.setAlignment(Qt.AlignCenter)
        subtitle_label.setFont(QFont('Arial', 11))
        subtitle_label.setStyleSheet(f'color: {self.SUBTEXT_COLOR};')
        
        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        
        return frame
    
    def _create_form_section(self):
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 16px;
                border: 1px solid #e8e8e8;
            }
        """)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        username_layout = self._create_input_field('用户名', '请输入用户名', 'username')
        layout.addLayout(username_layout)
        
        password_layout = self._create_input_field('密码', '请输入密码', 'password')
        layout.addLayout(password_layout)
        
        return frame
    
    def _create_input_field(self, label_text, placeholder, field_type):
        layout = QVBoxLayout()
        layout.setSpacing(8)
        
        label = QLabel(label_text)
        label.setFont(QFont('Microsoft YaHei', 12, QFont.Bold))
        label.setStyleSheet(f'color: {self.TEXT_COLOR};')
        layout.addWidget(label)
        
        if field_type == 'username':
            self.username_input = QLineEdit()
            self.username_input.setPlaceholderText(placeholder)
            self.username_input.returnPressed.connect(self._on_username_return_pressed)
            layout.addWidget(self.username_input)
        elif field_type == 'password':
            self.password_input = QLineEdit()
            self.password_input.setPlaceholderText(placeholder)
            self.password_input.setEchoMode(QLineEdit.Password)
            self.password_input.returnPressed.connect(self._on_password_return_pressed)
            layout.addWidget(self.password_input)
        
        return layout
    
    def _create_checkbox_section(self):
        frame = QFrame()
        frame.setStyleSheet('QFrame { background-color: transparent; border: none; }')
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(10, 0, 10, 0)
        
        self.remember_checkbox = QCheckBox('记住密码')
        self.remember_checkbox.setFont(QFont('Microsoft YaHei', 11))
        layout.addWidget(self.remember_checkbox)
        
        layout.addStretch()
        
        return frame
    
    def _create_login_button(self):
        button = QPushButton('登 录')
        button.setMinimumHeight(50)
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {self.PRIMARY_COLOR};
                color: white;
                font-size: 17px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.SECONDARY_COLOR};
            }}
        """)
        button.clicked.connect(self._on_login_clicked)
        
        return button
    
    def _create_tip_label(self):
        label = QLabel('首次登录请使用默认账号: admin / admin123')
        label.setAlignment(Qt.AlignCenter)
        label.setFont(QFont('Microsoft YaHei', 10))
        label.setStyleSheet(f'color: {self.SUBTEXT_COLOR};')
        return label
    
    def _center_window(self):
        try:
            screen = QApplication.primaryScreen().geometry()
            size = self.geometry()
            self.move(
                (screen.width() - size.width()) // 2,
                (screen.height() - size.height()) // 2
            )
            logger.info("窗口居中成功")
        except Exception as e:
            logger.warning(f"窗口居中失败: {str(e)}")
    
    def _load_saved_credentials(self):
        try:
            remember = self.settings.value('remember_password', False, type=bool)
            username = self.settings.value('username', '')
            password = self.settings.value('password', '')
            
            if remember and username:
                self.username_input.setText(username)
                self.password_input.setText(password)
                self.remember_checkbox.setChecked(True)
                logger.info("已加载保存的登录凭据")
        except Exception as e:
            logger.warning(f"加载保存的凭据失败: {str(e)}")
    
    def _save_credentials(self):
        try:
            if self.remember_checkbox.isChecked():
                self.settings.setValue('remember_password', True)
                self.settings.setValue('username', self.username_input.text().strip())
                self.settings.setValue('password', self.password_input.text())
                logger.info("已保存登录凭据")
            else:
                self.settings.setValue('remember_password', False)
                self.settings.remove('username')
                self.settings.remove('password')
                logger.info("已清除保存的登录凭据")
        except Exception as e:
            logger.warning(f"保存凭据失败: {str(e)}")
    
    def _on_username_return_pressed(self):
        try:
            username = self.username_input.text().strip()
            if username:
                self.password_input.setFocus()
                logger.info("用户名输入完成，焦点切换到密码框")
            else:
                QMessageBox.warning(self, '提示', '请输入用户名')
        except Exception as e:
            logger.error(f"用户名回车事件处理失败: {str(e)}")
    
    def _on_password_return_pressed(self):
        try:
            password = self.password_input.text()
            if password:
                self._do_login()
            else:
                QMessageBox.warning(self, '提示', '请输入密码')
        except Exception as e:
            logger.error(f"密码回车事件处理失败: {str(e)}")
    
    def _on_login_clicked(self):
        self._do_login()
    
    def _do_login(self):
        try:
            username = self.username_input.text().strip()
            password = self.password_input.text()
            
            if not username:
                QMessageBox.warning(self, '警告', '请输入用户名！')
                self.username_input.setFocus()
                return
            
            if not password:
                QMessageBox.warning(self, '警告', '请输入密码！')
                self.password_input.setFocus()
                return
            
            logger.info(f"尝试登录: 用户名={username}")
            
            success, message = user_manager.login(username, password)
            
            if success:
                self._save_credentials()
                QMessageBox.information(self, '登录成功', message)
                logger.info(f"登录成功: 用户名={username}")
                self._open_main_window()
            else:
                QMessageBox.warning(self, '登录失败', message)
                logger.warning(f"登录失败: 用户名={username}, 原因={message}")
                self.password_input.selectAll()
                self.password_input.setFocus()
                
        except Exception as e:
            logger.error(f"登录过程中发生错误: {str(e)}", exc_info=True)
            QMessageBox.critical(self, '错误', f'登录时发生错误: {str(e)}')
    
    def _open_main_window(self):
        try:
            from gui.main_window import MainWindow
            self.main_window = MainWindow()
            self.main_window.show()
            self.close()
            logger.info("成功打开主窗口")
        except ImportError as e:
            logger.error(f"导入主窗口失败: {str(e)}", exc_info=True)
            QMessageBox.critical(self, '错误', f'无法加载主窗口: {str(e)}')
        except Exception as e:
            logger.error(f"打开主窗口失败: {str(e)}", exc_info=True)
            QMessageBox.critical(self, '错误', f'打开主窗口时发生错误: {str(e)}')
    
    def keyPressEvent(self, event):
        try:
            if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
                if self.username_input.hasFocus():
                    self._on_username_return_pressed()
                elif self.password_input.hasFocus():
                    self._on_password_return_pressed()
            super().keyPressEvent(event)
        except Exception as e:
            logger.error(f"键盘事件处理失败: {str(e)}")
