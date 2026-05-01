import sqlite3
import os
import sys
import threading
import logging
import re
from datetime import datetime
from typing import Optional, Dict, Any, List, Tuple
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DB_PATH

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

VALID_TABLES = {
    'users', 'categories', 'products', 'inventory_records',
    'sales', 'sale_items', 'system_logs', 'system_settings'
}

VALID_COLUMNS = {
    'users': {'id', 'username', 'password', 'role', 'real_name', 'phone', 'created_at', 'last_login'},
    'categories': {'id', 'name', 'description', 'created_at'},
    'products': {'id', 'barcode', 'name', 'category_id', 'price', 'cost', 'stock', 
                 'min_stock', 'unit', 'description', 'created_at', 'updated_at'},
    'inventory_records': {'id', 'product_id', 'type', 'quantity', 'before_stock', 
                          'after_stock', 'operator_id', 'reason', 'created_at'},
    'sales': {'id', 'order_no', 'total_amount', 'discount', 'actual_amount', 
              'payment_method', 'cashier_id', 'customer_name', 'customer_phone', 
              'remark', 'created_at'},
    'sale_items': {'id', 'sale_id', 'product_id', 'product_name', 'price', 'quantity', 'subtotal'},
    'system_logs': {'id', 'level', 'module', 'action', 'user_id', 'username', 'message', 'ip_address', 'created_at'},
    'system_settings': {'id', 'key', 'value', 'description', 'updated_at'}
}

SAFE_SQL_PATTERN = re.compile(r'^[a-zA-Z0-9_\s\.,\(\)\*\=\?\>\<\!\%\'\"]*$')

class DatabaseConnectionError(Exception):
    pass

class DatabaseSecurityError(Exception):
    pass

class DatabaseTransactionError(Exception):
    pass

class ThreadSafeSingleton(type):
    _instances = {}
    _lock = threading.Lock()
    
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            with cls._lock:
                if cls not in cls._instances:
                    cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class DatabaseManager(metaclass=ThreadSafeSingleton):
    _connection_pool: Dict[int, sqlite3.Connection] = {}
    _lock = threading.Lock()
    
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._local = threading.local()
        self._transaction_depth = 0
        self._max_retries = 3
        self._retry_delay = 0.1
        logger.info(f"DatabaseManager 初始化，数据库路径: {db_path}")
    
    def _get_thread_id(self) -> int:
        return threading.get_ident()
    
    def _validate_table_name(self, table: str) -> bool:
        if table not in VALID_TABLES:
            logger.warning(f"无效的表名: {table}")
            raise DatabaseSecurityError(f"无效的表名: {table}")
        return True
    
    def _validate_column_name(self, table: str, column: str) -> bool:
        if table not in VALID_COLUMNS:
            raise DatabaseSecurityError(f"无效的表: {table}")
        
        if column == '*':
            return True
        
        if '.' in column:
            column = column.split('.')[-1]
        
        if column not in VALID_COLUMNS[table]:
            logger.warning(f"无效的列名: {column} (表: {table})")
            raise DatabaseSecurityError(f"无效的列名: {column}")
        return True
    
    def _validate_columns(self, table: str, columns: str) -> bool:
        if columns == '*':
            return True
        
        columns_list = [col.strip() for col in columns.split(',')]
        for col in columns_list:
            col = col.strip()
            if ' AS ' in col.upper():
                col = col.split(' ')[0].strip()
            self._validate_column_name(table, col)
        return True
    
    def _validate_condition(self, condition: str) -> bool:
        if not condition:
            return True
        
        dangerous_patterns = [
            r';\s*DROP', r';\s*DELETE', r';\s*INSERT', r';\s*UPDATE',
            r';\s*CREATE', r';\s*ALTER', r';\s*TRUNCATE',
            r'--', r'/\*', r'\*/', r"' OR '1'='1", r'" OR "1"="1'
        ]
        
        condition_upper = condition.upper()
        for pattern in dangerous_patterns:
            if re.search(pattern, condition_upper, re.IGNORECASE):
                logger.warning(f"检测到潜在的SQL注入: {condition}")
                raise DatabaseSecurityError(f"不安全的查询条件")
        
        return True
    
    def _get_connection(self) -> sqlite3.Connection:
        thread_id = self._get_thread_id()
        
        if thread_id not in self._connection_pool:
            try:
                conn = sqlite3.connect(
                    self.db_path,
                    check_same_thread=False,
                    timeout=30.0,
                    isolation_level=None
                )
                conn.row_factory = sqlite3.Row
                conn.execute('PRAGMA journal_mode=WAL')
                conn.execute('PRAGMA synchronous=NORMAL')
                conn.execute('PRAGMA foreign_keys=ON')
                
                with self._lock:
                    self._connection_pool[thread_id] = conn
                
                logger.info(f"新数据库连接已创建 (线程ID: {thread_id})")
            except sqlite3.Error as e:
                logger.error(f"数据库连接失败: {str(e)}", exc_info=True)
                raise DatabaseConnectionError(f"无法连接到数据库: {str(e)}")
        
        conn = self._connection_pool[thread_id]
        
        try:
            conn.execute('SELECT 1')
        except (sqlite3.ProgrammingError, sqlite3.OperationalError):
            logger.warning(f"数据库连接已失效，正在重新连接 (线程ID: {thread_id})")
            with self._lock:
                if thread_id in self._connection_pool:
                    try:
                        self._connection_pool[thread_id].close()
                    except:
                        pass
                    del self._connection_pool[thread_id]
            return self._get_connection()
        
        return conn
    
    def close_connection(self) -> None:
        thread_id = self._get_thread_id()
        with self._lock:
            if thread_id in self._connection_pool:
                try:
                    self._connection_pool[thread_id].close()
                except Exception as e:
                    logger.warning(f"关闭连接时出错: {str(e)}")
                del self._connection_pool[thread_id]
                logger.info(f"数据库连接已关闭 (线程ID: {thread_id})")
    
    def close_all_connections(self) -> None:
        with self._lock:
            for thread_id, conn in self._connection_pool.items():
                try:
                    conn.close()
                except Exception as e:
                    logger.warning(f"关闭连接时出错 (线程ID: {thread_id}): {str(e)}")
            self._connection_pool.clear()
        logger.info("所有数据库连接已关闭")
    
    @contextmanager
    def transaction(self):
        conn = self._get_connection()
        self._transaction_depth += 1
        
        try:
            if self._transaction_depth == 1:
                conn.execute('BEGIN TRANSACTION')
                logger.debug("事务开始")
            
            yield conn
            
            if self._transaction_depth == 1:
                conn.commit()
                logger.debug("事务提交")
                
        except Exception as e:
            if self._transaction_depth == 1:
                conn.rollback()
                logger.error(f"事务回滚: {str(e)}", exc_info=True)
            raise
        
        finally:
            self._transaction_depth -= 1
    
    def _execute_with_retry(self, query: str, params: Optional[Tuple] = None, 
                            fetchone: bool = False, fetchall: bool = False) -> Any:
        retries = 0
        last_error = None
        
        while retries < self._max_retries:
            try:
                conn = self._get_connection()
                cursor = conn.cursor()
                
                logger.debug(f"执行SQL: {query}, 参数: {params}")
                
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                if fetchone:
                    result = cursor.fetchone()
                    return dict(result) if result else None
                elif fetchall:
                    results = cursor.fetchall()
                    return [dict(row) for row in results] if results else []
                else:
                    conn.commit()
                    return cursor.lastrowid
                    
            except sqlite3.OperationalError as e:
                last_error = e
                if 'database is locked' in str(e) or 'database is busy' in str(e):
                    retries += 1
                    logger.warning(f"数据库锁定，重试 {retries}/{self._max_retries}: {str(e)}")
                    import time
                    time.sleep(self._retry_delay * retries)
                else:
                    logger.error(f"数据库操作错误: {str(e)}", exc_info=True)
                    raise DatabaseConnectionError(f"数据库错误: {str(e)}")
                    
            except sqlite3.IntegrityError as e:
                logger.error(f"数据完整性错误: {str(e)}")
                raise DatabaseTransactionError(f"数据错误: {str(e)}")
                
            except Exception as e:
                logger.error(f"执行查询时出错: {str(e)}", exc_info=True)
                raise
        
        logger.error(f"重试 {self._max_retries} 次后仍然失败: {last_error}")
        raise DatabaseConnectionError(f"数据库操作失败: {last_error}")
    
    def execute_query(self, query: str, params: Optional[Tuple] = None, 
                      fetchone: bool = False, fetchall: bool = False) -> Any:
        try:
            return self._execute_with_retry(query, params, fetchone, fetchall)
        except Exception as e:
            logger.error(f"查询执行失败: {str(e)}", exc_info=True)
            raise
    
    def insert(self, table: str, data: Dict[str, Any]) -> int:
        try:
            self._validate_table_name(table)
            
            if not data:
                raise ValueError("插入数据不能为空")
            
            for key in data.keys():
                self._validate_column_name(table, key)
            
            keys = list(data.keys())
            columns = ', '.join(keys)
            placeholders = ', '.join(['?' for _ in keys])
            values = tuple(data.values())
            
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
            
            logger.info(f"插入数据到表 {table}: {columns}")
            
            result = self.execute_query(query, values)
            logger.info(f"插入成功，最后ID: {result}")
            return result
            
        except DatabaseSecurityError:
            raise
        except Exception as e:
            logger.error(f"插入数据失败 (表: {table}): {str(e)}", exc_info=True)
            raise
    
    def update(self, table: str, data: Dict[str, Any], 
               condition: str, condition_params: Tuple) -> bool:
        try:
            self._validate_table_name(table)
            self._validate_condition(condition)
            
            if not data:
                raise ValueError("更新数据不能为空")
            
            for key in data.keys():
                self._validate_column_name(table, key)
            
            set_clause = ', '.join([f"{key} = ?" for key in data.keys()])
            query = f"UPDATE {table} SET {set_clause} WHERE {condition}"
            
            params = tuple(data.values()) + tuple(condition_params)
            
            logger.info(f"更新表 {table}，条件: {condition}")
            
            self.execute_query(query, params)
            logger.info(f"更新成功")
            return True
            
        except DatabaseSecurityError:
            raise
        except Exception as e:
            logger.error(f"更新数据失败 (表: {table}): {str(e)}", exc_info=True)
            raise
    
    def delete(self, table: str, condition: str, condition_params: Tuple) -> bool:
        try:
            self._validate_table_name(table)
            self._validate_condition(condition)
            
            query = f"DELETE FROM {table} WHERE {condition}"
            
            logger.warning(f"删除表 {table} 中的数据，条件: {condition}")
            
            self.execute_query(query, condition_params)
            logger.info(f"删除成功")
            return True
            
        except DatabaseSecurityError:
            raise
        except Exception as e:
            logger.error(f"删除数据失败 (表: {table}): {str(e)}", exc_info=True)
            raise
    
    def select_one(self, table: str, columns: str = '*', 
                   condition: Optional[str] = None, 
                   condition_params: Optional[Tuple] = None) -> Optional[Dict[str, Any]]:
        try:
            self._validate_table_name(table)
            self._validate_columns(table, columns)
            if condition:
                self._validate_condition(condition)
            
            query = f"SELECT {columns} FROM {table}"
            if condition:
                query += f" WHERE {condition}"
            
            logger.debug(f"查询单行 (表: {table}): {query}")
            
            return self.execute_query(query, condition_params, fetchone=True)
            
        except DatabaseSecurityError:
            raise
        except Exception as e:
            logger.error(f"查询单行失败 (表: {table}): {str(e)}", exc_info=True)
            raise
    
    def select_all(self, table: str, columns: str = '*', 
                   condition: Optional[str] = None, 
                   condition_params: Optional[Tuple] = None,
                   order_by: Optional[str] = None,
                   limit: Optional[int] = None) -> List[Dict[str, Any]]:
        try:
            self._validate_table_name(table)
            self._validate_columns(table, columns)
            if condition:
                self._validate_condition(condition)
            
            query = f"SELECT {columns} FROM {table}"
            if condition:
                query += f" WHERE {condition}"
            if order_by:
                self._validate_condition(order_by)
                query += f" ORDER BY {order_by}"
            if limit is not None:
                if not isinstance(limit, int) or limit < 0:
                    raise DatabaseSecurityError(f"无效的LIMIT值: {limit}")
                query += f" LIMIT {limit}"
            
            logger.debug(f"查询多行 (表: {table}): {query}")
            
            return self.execute_query(query, condition_params, fetchall=True)
            
        except DatabaseSecurityError:
            raise
        except Exception as e:
            logger.error(f"查询多行失败 (表: {table}): {str(e)}", exc_info=True)
            raise
    
    def count(self, table: str, condition: Optional[str] = None, 
              condition_params: Optional[Tuple] = None) -> int:
        try:
            self._validate_table_name(table)
            if condition:
                self._validate_condition(condition)
            
            query = f"SELECT COUNT(*) as count FROM {table}"
            if condition:
                query += f" WHERE {condition}"
            
            logger.debug(f"统计行数 (表: {table}): {query}")
            
            result = self.execute_query(query, condition_params, fetchone=True)
            return result['count'] if result else 0
            
        except DatabaseSecurityError:
            raise
        except Exception as e:
            logger.error(f"统计行数失败 (表: {table}): {str(e)}", exc_info=True)
            raise
    
    def execute_script(self, script: str) -> bool:
        try:
            dangerous_patterns = [
                r'DROP\s+TABLE', r'TRUNCATE\s+TABLE',
                r'ALTER\s+TABLE.*DROP', r'DROP\s+DATABASE'
            ]
            
            for pattern in dangerous_patterns:
                if re.search(pattern, script, re.IGNORECASE):
                    logger.warning(f"检测到危险的SQL脚本: {script[:100]}...")
                    raise DatabaseSecurityError("包含危险操作的SQL脚本被阻止")
            
            conn = self._get_connection()
            conn.executescript(script)
            conn.commit()
            
            logger.info(f"SQL脚本执行成功")
            return True
            
        except DatabaseSecurityError:
            raise
        except Exception as e:
            logger.error(f"执行SQL脚本失败: {str(e)}", exc_info=True)
            raise
    
    def batch_insert(self, table: str, data_list: List[Dict[str, Any]]) -> int:
        if not data_list:
            return 0
        
        try:
            self._validate_table_name(table)
            
            sample_data = data_list[0]
            for key in sample_data.keys():
                self._validate_column_name(table, key)
            
            keys = list(sample_data.keys())
            columns = ', '.join(keys)
            placeholders = ', '.join(['?' for _ in keys])
            
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
            
            values_list = [tuple(item[key] for key in keys) for item in data_list]
            
            with self.transaction():
                conn = self._get_connection()
                cursor = conn.cursor()
                cursor.executemany(query, values_list)
            
            logger.info(f"批量插入成功，行数: {len(data_list)}")
            return len(data_list)
            
        except DatabaseSecurityError:
            raise
        except Exception as e:
            logger.error(f"批量插入失败 (表: {table}): {str(e)}", exc_info=True)
            raise
    
    def get_table_info(self, table: str) -> List[Dict[str, Any]]:
        try:
            self._validate_table_name(table)
            
            query = f"PRAGMA table_info({table})"
            return self.execute_query(query, fetchall=True)
            
        except Exception as e:
            logger.error(f"获取表信息失败 (表: {table}): {str(e)}")
            raise

db_manager = DatabaseManager()
