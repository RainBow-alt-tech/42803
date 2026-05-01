from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import db_manager
from modules.user_manager import user_manager

class CategoryManager:
    def __init__(self):
        pass
    
    def get_all_categories(self):
        return db_manager.select_all('categories', order_by='name')
    
    def get_category_by_id(self, category_id):
        return db_manager.select_one('categories', condition='id = ?', condition_params=(category_id,))
    
    def get_category_by_name(self, name):
        return db_manager.select_one('categories', condition='name = ?', condition_params=(name,))
    
    def create_category(self, name, description=None):
        if self.get_category_by_name(name):
            return False, '分类名称已存在'
        
        category_data = {
            'name': name,
            'description': description
        }
        
        category_id = db_manager.insert('categories', category_data)
        self._log_action('创建分类', f'创建分类: {name}')
        return True, category_id
    
    def update_category(self, category_id, name, description=None):
        existing = self.get_category_by_name(name)
        if existing and existing['id'] != category_id:
            return False, '分类名称已存在'
        
        db_manager.update(
            'categories',
            {'name': name, 'description': description},
            'id = ?',
            (category_id,)
        )
        self._log_action('更新分类', f'更新分类 ID: {category_id}')
        return True
    
    def delete_category(self, category_id):
        products = db_manager.select_all('products', condition='category_id = ?', condition_params=(category_id,))
        if products:
            return False, '该分类下还有商品，无法删除'
        
        db_manager.delete('categories', 'id = ?', (category_id,))
        self._log_action('删除分类', f'删除分类 ID: {category_id}')
        return True
    
    def _log_action(self, action, message):
        log_data = {
            'level': 'INFO',
            'module': '分类管理',
            'action': action,
            'user_id': user_manager.current_user['id'] if user_manager.current_user else None,
            'username': user_manager.current_user['username'] if user_manager.current_user else None,
            'message': message
        }
        db_manager.insert('system_logs', log_data)

class ProductManager:
    def __init__(self):
        self.category_manager = CategoryManager()
    
    def get_all_products(self, include_category=True):
        if include_category:
            query = '''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id
            ORDER BY p.updated_at DESC
            '''
            return db_manager.execute_query(query, fetchall=True)
        else:
            return db_manager.select_all('products', order_by='updated_at DESC')
    
    def get_product_by_id(self, product_id, include_category=True):
        if include_category:
            query = '''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.id = ?
            '''
            return db_manager.execute_query(query, (product_id,), fetchone=True)
        else:
            return db_manager.select_one('products', condition='id = ?', condition_params=(product_id,))
    
    def get_product_by_barcode(self, barcode, include_category=True):
        if include_category:
            query = '''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.barcode = ?
            '''
            return db_manager.execute_query(query, (barcode,), fetchone=True)
        else:
            return db_manager.select_one('products', condition='barcode = ?', condition_params=(barcode,))
    
    def search_products(self, keyword, include_category=True):
        keyword = f'%{keyword}%'
        if include_category:
            query = '''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.name LIKE ? OR p.barcode LIKE ? OR p.description LIKE ?
            ORDER BY p.updated_at DESC
            '''
            return db_manager.execute_query(query, (keyword, keyword, keyword), fetchall=True)
        else:
            return db_manager.select_all(
                'products',
                condition='name LIKE ? OR barcode LIKE ? OR description LIKE ?',
                condition_params=(keyword, keyword, keyword),
                order_by='updated_at DESC'
            )
    
    def create_product(self, name, price, category_id=None, barcode=None, 
                      cost=0, stock=0, min_stock=10, unit='个', description=None):
        if barcode:
            existing = self.get_product_by_barcode(barcode, include_category=False)
            if existing:
                return False, '商品条码已存在'
        
        product_data = {
            'name': name,
            'price': price,
            'category_id': category_id,
            'barcode': barcode,
            'cost': cost,
            'stock': stock,
            'min_stock': min_stock,
            'unit': unit,
            'description': description,
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        product_id = db_manager.insert('products', product_data)
        self._log_action('创建商品', f'创建商品: {name} (ID: {product_id})')
        return True, product_id
    
    def update_product(self, product_id, data):
        data['updated_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        db_manager.update('products', data, 'id = ?', (product_id,))
        self._log_action('更新商品', f'更新商品 ID: {product_id}')
        return True
    
    def delete_product(self, product_id):
        sale_items = db_manager.select_all('sale_items', condition='product_id = ?', condition_params=(product_id,))
        if sale_items:
            return False, '该商品已有销售记录，无法删除'
        
        inventory_records = db_manager.select_all('inventory_records', condition='product_id = ?', condition_params=(product_id,))
        if inventory_records:
            db_manager.delete('inventory_records', 'product_id = ?', (product_id,))
        
        db_manager.delete('products', 'id = ?', (product_id,))
        self._log_action('删除商品', f'删除商品 ID: {product_id}')
        return True
    
    def update_stock(self, product_id, quantity, operator_id=None):
        product = self.get_product_by_id(product_id, include_category=False)
        if not product:
            return False, '商品不存在'
        
        before_stock = product['stock']
        after_stock = before_stock + quantity
        
        if after_stock < 0:
            return False, '库存不足'
        
        db_manager.update(
            'products',
            {'stock': after_stock, 'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
            'id = ?',
            (product_id,)
        )
        
        record_type = '入库' if quantity > 0 else '出库'
        self._log_action('库存变更', f'商品 {product["name"]} {record_type}: {abs(quantity)}')
        return True
    
    def get_low_stock_products(self):
        query = '''
        SELECT p.*, c.name as category_name 
        FROM products p 
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE p.stock <= p.min_stock
        ORDER BY p.stock ASC
        '''
        return db_manager.execute_query(query, fetchall=True)
    
    def _log_action(self, action, message):
        log_data = {
            'level': 'INFO',
            'module': '商品管理',
            'action': action,
            'user_id': user_manager.current_user['id'] if user_manager.current_user else None,
            'username': user_manager.current_user['username'] if user_manager.current_user else None,
            'message': message
        }
        db_manager.insert('system_logs', log_data)

category_manager = CategoryManager()
product_manager = ProductManager()
