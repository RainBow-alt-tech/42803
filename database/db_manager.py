import sqlite3
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import DB_PATH

class DatabaseManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connection = None
        return cls._instance
    
    def get_connection(self):
        if self._connection is None:
            self._connection = sqlite3.connect(DB_PATH)
            self._connection.row_factory = sqlite3.Row
        return self._connection
    
    def close_connection(self):
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def execute_query(self, query, params=None, fetchone=False, fetchall=False):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            conn.commit()
            
            if fetchone:
                result = cursor.fetchone()
                return dict(result) if result else None
            elif fetchall:
                results = cursor.fetchall()
                return [dict(row) for row in results] if results else []
            else:
                return cursor.lastrowid
        except Exception as e:
            conn.rollback()
            raise e
    
    def insert(self, table, data):
        keys = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        query = f"INSERT INTO {table} ({keys}) VALUES ({placeholders})"
        return self.execute_query(query, tuple(data.values()))
    
    def update(self, table, data, condition, condition_params):
        set_clause = ', '.join([f"{key} = ?" for key in data.keys()])
        query = f"UPDATE {table} SET {set_clause} WHERE {condition}"
        params = tuple(data.values()) + tuple(condition_params)
        return self.execute_query(query, params)
    
    def delete(self, table, condition, condition_params):
        query = f"DELETE FROM {table} WHERE {condition}"
        return self.execute_query(query, condition_params)
    
    def select_one(self, table, columns='*', condition=None, condition_params=None):
        query = f"SELECT {columns} FROM {table}"
        if condition:
            query += f" WHERE {condition}"
        return self.execute_query(query, condition_params, fetchone=True)
    
    def select_all(self, table, columns='*', condition=None, condition_params=None, order_by=None, limit=None):
        query = f"SELECT {columns} FROM {table}"
        if condition:
            query += f" WHERE {condition}"
        if order_by:
            query += f" ORDER BY {order_by}"
        if limit:
            query += f" LIMIT {limit}"
        return self.execute_query(query, condition_params, fetchall=True)
    
    def count(self, table, condition=None, condition_params=None):
        query = f"SELECT COUNT(*) as count FROM {table}"
        if condition:
            query += f" WHERE {condition}"
        result = self.execute_query(query, condition_params, fetchone=True)
        return result['count'] if result else 0

db_manager = DatabaseManager()
