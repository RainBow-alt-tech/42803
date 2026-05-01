from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import db_manager
from modules.user_manager import user_manager
from modules.product_manager import product_manager

class InventoryManager:
    def __init__(self):
        pass
    
    def stock_in(self, product_id, quantity, operator_id=None, reason='商品入库'):
        product = product_manager.get_product_by_id(product_id, include_category=False)
        if not product:
            return False, '商品不存在'
        
        if quantity <= 0:
            return False, '入库数量必须大于0'
        
        before_stock = product['stock']
        after_stock = before_stock + quantity
        
        db_manager.update(
            'products',
            {'stock': after_stock, 'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
            'id = ?',
            (product_id,)
        )
        
        self._create_inventory_record(
            product_id, '入库', quantity, before_stock, after_stock,
            operator_id, reason
        )
        
        self._log_action('入库', f'商品 {product["name"]} 入库: {quantity} {product["unit"]}')
        return True, after_stock
    
    def stock_out(self, product_id, quantity, operator_id=None, reason='商品出库'):
        product = product_manager.get_product_by_id(product_id, include_category=False)
        if not product:
            return False, '商品不存在'
        
        if quantity <= 0:
            return False, '出库数量必须大于0'
        
        before_stock = product['stock']
        after_stock = before_stock - quantity
        
        if after_stock < 0:
            return False, '库存不足'
        
        db_manager.update(
            'products',
            {'stock': after_stock, 'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
            'id = ?',
            (product_id,)
        )
        
        self._create_inventory_record(
            product_id, '出库', quantity, before_stock, after_stock,
            operator_id, reason
        )
        
        self._log_action('出库', f'商品 {product["name"]} 出库: {quantity} {product["unit"]}')
        return True, after_stock
    
    def _create_inventory_record(self, product_id, record_type, quantity, 
                                 before_stock, after_stock, operator_id, reason):
        record_data = {
            'product_id': product_id,
            'type': record_type,
            'quantity': quantity,
            'before_stock': before_stock,
            'after_stock': after_stock,
            'operator_id': operator_id,
            'reason': reason
        }
        db_manager.insert('inventory_records', record_data)
    
    def get_inventory_records(self, product_id=None, record_type=None, 
                               start_date=None, end_date=None, limit=100):
        conditions = []
        params = []
        
        if product_id:
            conditions.append('ir.product_id = ?')
            params.append(product_id)
        
        if record_type:
            conditions.append('ir.type = ?')
            params.append(record_type)
        
        if start_date:
            conditions.append('DATE(ir.created_at) >= ?')
            params.append(start_date)
        
        if end_date:
            conditions.append('DATE(ir.created_at) <= ?')
            params.append(end_date)
        
        where_clause = ' AND '.join(conditions) if conditions else '1=1'
        
        query = f'''
        SELECT ir.*, p.name as product_name, p.unit, u.username as operator_name
        FROM inventory_records ir
        LEFT JOIN products p ON ir.product_id = p.id
        LEFT JOIN users u ON ir.operator_id = u.id
        WHERE {where_clause}
        ORDER BY ir.created_at DESC
        LIMIT {limit}
        '''
        
        return db_manager.execute_query(query, params if params else None, fetchall=True)
    
    def get_inventory_summary(self):
        query = '''
        SELECT 
            COUNT(*) as total_products,
            SUM(stock) as total_stock,
            SUM(stock * cost) as total_inventory_value
        FROM products
        '''
        result = db_manager.execute_query(query, fetchone=True)
        
        low_stock_query = '''
        SELECT COUNT(*) as count
        FROM products
        WHERE stock <= min_stock
        '''
        low_stock_result = db_manager.execute_query(low_stock_query, fetchone=True)
        
        return {
            'total_products': result['total_products'] if result else 0,
            'total_stock': result['total_stock'] if result else 0,
            'total_inventory_value': result['total_inventory_value'] if result else 0,
            'low_stock_count': low_stock_result['count'] if low_stock_result else 0
        }
    
    def get_low_stock_products(self):
        return product_manager.get_low_stock_products()
    
    def stock_taking(self, product_id, actual_stock, operator_id=None):
        product = product_manager.get_product_by_id(product_id, include_category=False)
        if not product:
            return False, '商品不存在'
        
        before_stock = product['stock']
        diff = actual_stock - before_stock
        
        if diff == 0:
            return True, '库存无变化'
        
        after_stock = actual_stock
        
        db_manager.update(
            'products',
            {'stock': after_stock, 'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
            'id = ?',
            (product_id,)
        )
        
        record_type = '盘点入库' if diff > 0 else '盘点出库'
        reason = f'库存盘点调整: {before_stock} -> {actual_stock}'
        
        self._create_inventory_record(
            product_id, record_type, abs(diff), before_stock, after_stock,
            operator_id, reason
        )
        
        self._log_action('盘点', f'商品 {product["name"]} 盘点: {before_stock} -> {actual_stock}')
        return True, after_stock
    
    def _log_action(self, action, message):
        log_data = {
            'level': 'INFO',
            'module': '库存管理',
            'action': action,
            'user_id': user_manager.current_user['id'] if user_manager.current_user else None,
            'username': user_manager.current_user['username'] if user_manager.current_user else None,
            'message': message
        }
        db_manager.insert('system_logs', log_data)

inventory_manager = InventoryManager()
