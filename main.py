import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.init_db import init_database

def main():
    print('正在初始化数据库...')
    try:
        init_database()
    except Exception as e:
        print(f'数据库初始化失败: {e}')
        input('按任意键退出...')
        sys.exit(1)
    
    from PyQt5.QtWidgets import QApplication
    from gui.login_window import LoginWindow
    
    app = QApplication(sys.argv)
    
    login_window = LoginWindow()
    login_window.show()
    
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
