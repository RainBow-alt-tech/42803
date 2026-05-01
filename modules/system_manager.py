import shutil
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DB_PATH, BACKUP_DIR, LOG_DIR
from database.db_manager import db_manager
from modules.user_manager import user_manager

class SystemManager:
    def __init__(self):
        pass
    
    def backup_database(self):
        if not os.path.exists(BACKUP_DIR):
            os.makedirs(BACKUP_DIR)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_filename = f'supermarket_backup_{timestamp}.db'
        backup_path = os.path.join(BACKUP_DIR, backup_filename)
        
        try:
            shutil.copy2(DB_PATH, backup_path)
            self._log_action('数据库备份', f'备份文件: {backup_filename}')
            return True, backup_path
        except Exception as e:
            return False, str(e)
    
    def restore_database(self, backup_file):
        if not os.path.exists(backup_file):
            return False, '备份文件不存在'
        
        try:
            db_manager.close_connection()
            shutil.copy2(backup_file, DB_PATH)
            self._log_action('数据库恢复', f'从备份文件恢复: {os.path.basename(backup_file)}')
            return True, '数据库恢复成功'
        except Exception as e:
            return False, str(e)
    
    def get_backup_list(self):
        if not os.path.exists(BACKUP_DIR):
            return []
        
        backups = []
        for filename in os.listdir(BACKUP_DIR):
            if filename.startswith('supermarket_backup_') and filename.endswith('.db'):
                filepath = os.path.join(BACKUP_DIR, filename)
                stat = os.stat(filepath)
                backups.append({
                    'filename': filename,
                    'filepath': filepath,
                    'size': stat.st_size,
                    'created_at': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                })
        
        backups.sort(key=lambda x: x['created_at'], reverse=True)
        return backups
    
    def delete_backup(self, filepath):
        try:
            os.remove(filepath)
            self._log_action('删除备份', f'删除备份文件: {os.path.basename(filepath)}')
            return True
        except Exception as e:
            return False, str(e)
    
    def get_system_settings(self):
        settings = db_manager.select_all('system_settings')
        result = {}
        for setting in settings:
            result[setting['key']] = {
                'value': setting['value'],
                'description': setting['description']
            }
        return result
    
    def get_setting(self, key, default_value=None):
        setting = db_manager.select_one('system_settings', condition='key = ?', condition_params=(key,))
        if setting:
            return setting['value']
        return default_value
    
    def update_setting(self, key, value):
        existing = db_manager.select_one('system_settings', condition='key = ?', condition_params=(key,))
        if existing:
            db_manager.update(
                'system_settings',
                {'value': value, 'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
                'key = ?',
                (key,)
            )
        else:
            db_manager.insert('system_settings', {'key': key, 'value': value})
        
        self._log_action('更新设置', f'更新设置项: {key} = {value}')
        return True
    
    def get_logs(self, level=None, module=None, start_date=None, end_date=None, limit=100):
        conditions = []
        params = []
        
        if level:
            conditions.append('level = ?')
            params.append(level)
        
        if module:
            conditions.append('module = ?')
            params.append(module)
        
        if start_date:
            conditions.append('DATE(created_at) >= ?')
            params.append(start_date)
        
        if end_date:
            conditions.append('DATE(created_at) <= ?')
            params.append(end_date)
        
        where_clause = ' AND '.join(conditions) if conditions else '1=1'
        
        query = f'''
        SELECT * FROM system_logs
        WHERE {where_clause}
        ORDER BY created_at DESC
        LIMIT {limit}
        '''
        
        return db_manager.execute_query(query, params if params else None, fetchall=True)
    
    def clear_old_logs(self, days=30):
        cutoff_date = (datetime.now() - datetime.timedelta(days=days)).strftime('%Y-%m-%d')
        deleted_count = db_manager.delete('system_logs', 'DATE(created_at) < ?', (cutoff_date,))
        self._log_action('清理日志', f'清理 {days} 天前的日志')
        return deleted_count
    
    def export_logs_to_file(self, filepath, start_date=None, end_date=None):
        logs = self.get_logs(start_date=start_date, end_date=end_date, limit=10000)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write('日志导出\n')
                f.write('=' * 80 + '\n')
                f.write(f'导出时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n')
                f.write('=' * 80 + '\n\n')
                
                for log in logs:
                    f.write(f"[{log['created_at']}] [{log['level']}] [{log['module']}] ")
                    f.write(f"[{log['action']}] 用户: {log['username'] or '系统'} - {log['message']}\n")
            
            self._log_action('导出日志', f'导出日志到: {filepath}')
            return True
        except Exception as e:
            return False, str(e)
    
    def _log_action(self, action, message):
        log_data = {
            'level': 'INFO',
            'module': '系统管理',
            'action': action,
            'user_id': user_manager.current_user['id'] if user_manager.current_user else None,
            'username': user_manager.current_user['username'] if user_manager.current_user else None,
            'message': message
        }
        db_manager.insert('system_logs', log_data)

system_manager = SystemManager()
