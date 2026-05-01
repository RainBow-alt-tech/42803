import hashlib
from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import db_manager

def get_password_hash(password):
    return hashlib.sha256(password.encode()).hexdigest()

class UserManager:
    def __init__(self):
        self.current_user = None
    
    def login(self, username, password):
        hashed_password = get_password_hash(password)
        user = db_manager.select_one(
            'users', 
            condition='username = ? AND password = ?',
            condition_params=(username, hashed_password)
        )
        
        if user:
            self.current_user = user
            db_manager.update(
                'users',
                {'last_login': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
                'id = ?',
                (user['id'],)
            )
            self.log_action('登录', f'用户 {username} 登录成功')
            return True, '登录成功'
        else:
            self.log_action('登录失败', f'用户 {username} 登录失败')
            return False, '用户名或密码错误'
    
    def logout(self):
        if self.current_user:
            self.log_action('登出', f'用户 {self.current_user["username"]} 登出')
            self.current_user = None
        return True
    
    def is_admin(self):
        return self.current_user and self.current_user['role'] == 'admin'
    
    def has_permission(self, permission):
        if not self.current_user:
            return False
        
        if self.current_user['role'] == 'admin':
            return True
        
        cashier_permissions = [
            'sale:create', 'sale:view',
            'product:view', 'inventory:view'
        ]
        
        return permission in cashier_permissions
    
    def get_all_users(self):
        return db_manager.select_all('users', order_by='created_at DESC')
    
    def get_user_by_id(self, user_id):
        return db_manager.select_one('users', condition='id = ?', condition_params=(user_id,))
    
    def get_user_by_username(self, username):
        return db_manager.select_one('users', condition='username = ?', condition_params=(username,))
    
    def create_user(self, username, password, role='cashier', real_name=None, phone=None):
        if self.get_user_by_username(username):
            return False, '用户名已存在'
        
        hashed_password = get_password_hash(password)
        user_data = {
            'username': username,
            'password': hashed_password,
            'role': role,
            'real_name': real_name,
            'phone': phone
        }
        
        user_id = db_manager.insert('users', user_data)
        self.log_action('创建用户', f'创建用户 {username} (角色: {role})')
        return True, user_id
    
    def update_user(self, user_id, data):
        if 'password' in data and data['password']:
            data['password'] = get_password_hash(data['password'])
        elif 'password' in data:
            del data['password']
        
        db_manager.update('users', data, 'id = ?', (user_id,))
        self.log_action('更新用户', f'更新用户信息 ID: {user_id}')
        return True
    
    def delete_user(self, user_id):
        if user_id == self.current_user['id']:
            return False, '不能删除当前登录用户'
        
        db_manager.delete('users', 'id = ?', (user_id,))
        self.log_action('删除用户', f'删除用户 ID: {user_id}')
        return True
    
    def log_action(self, action, message):
        log_data = {
            'level': 'INFO',
            'module': '用户管理',
            'action': action,
            'user_id': self.current_user['id'] if self.current_user else None,
            'username': self.current_user['username'] if self.current_user else None,
            'message': message
        }
        db_manager.insert('system_logs', log_data)

user_manager = UserManager()
