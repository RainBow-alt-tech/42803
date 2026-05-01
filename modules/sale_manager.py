from datetime import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import db_manager
from modules.user_manager import user_manager
from modules.product_manager import product_manager
from modules.inventory_manager import inventory_manager

class SaleManager:
    def __init__(self):
        pass
    
    def generate_order_no(self):
        now = datetime.now()
        date_str = now.strftime('%Y%m%d%H%M%S')
        import random
        random_str = ''.join([str(random.randint(0, 9)) for _ in range(4)])
        return f'XS{date_str}{random_str}'
    
    def create_sale(self, items, total_amount, discount=0, actual_amount=None,
                   payment_method='现金', cashier_id=None, customer_name=None,
                   customer_phone=None, remark=None):
        if actual_amount is None:
            actual_amount = total_amount - discount
        
        if not items:
            return False, '销售商品不能为空'
        
        for item in items:
            product = product_manager.get_product_by_id(item['product_id'], include_category=False)
            if not product:
                return False, f'商品 ID: {item["product_id"]} 不存在'
            
            if product['stock'] < item['quantity']:
                return False, f'商品 {product["name"]} 库存不足'
        
        order_no = self.generate_order_no()
        
        sale_data = {
            'order_no': order_no,
            'total_amount': total_amount,
            'discount': discount,
            'actual_amount': actual_amount,
            'payment_method': payment_method,
            'cashier_id': cashier_id,
            'customer_name': customer_name,
            'customer_phone': customer_phone,
            'remark': remark
        }
        
        sale_id = db_manager.insert('sales', sale_data)
        
        for item in items:
            product = product_manager.get_product_by_id(item['product_id'], include_category=False)
            subtotal = item['price'] * item['quantity']
            
            sale_item_data = {
                'sale_id': sale_id,
                'product_id': item['product_id'],
                'product_name': product['name'],
                'price': item['price'],
                'quantity': item['quantity'],
                'subtotal': subtotal
            }
            db_manager.insert('sale_items', sale_item_data)
            
            inventory_manager.stock_out(
                item['product_id'], 
                item['quantity'], 
                cashier_id, 
                f'销售出库 - 订单号: {order_no}'
            )
        
        self._log_action('创建销售单', f'订单号: {order_no}, 金额: {actual_amount}')
        return True, {'sale_id': sale_id, 'order_no': order_no}
    
    def get_sales(self, start_date=None, end_date=None, cashier_id=None, 
                  payment_method=None, limit=100):
        conditions = []
        params = []
        
        if start_date:
            conditions.append('DATE(s.created_at) >= ?')
            params.append(start_date)
        
        if end_date:
            conditions.append('DATE(s.created_at) <= ?')
            params.append(end_date)
        
        if cashier_id:
            conditions.append('s.cashier_id = ?')
            params.append(cashier_id)
        
        if payment_method:
            conditions.append('s.payment_method = ?')
            params.append(payment_method)
        
        where_clause = ' AND '.join(conditions) if conditions else '1=1'
        
        query = f'''
        SELECT s.*, u.username as cashier_name
        FROM sales s
        LEFT JOIN users u ON s.cashier_id = u.id
        WHERE {where_clause}
        ORDER BY s.created_at DESC
        LIMIT {limit}
        '''
        
        return db_manager.execute_query(query, params if params else None, fetchall=True)
    
    def get_sale_by_id(self, sale_id):
        query = '''
        SELECT s.*, u.username as cashier_name
        FROM sales s
        LEFT JOIN users u ON s.cashier_id = u.id
        WHERE s.id = ?
        '''
        sale = db_manager.execute_query(query, (sale_id,), fetchone=True)
        
        if sale:
            items_query = '''
            SELECT * FROM sale_items WHERE sale_id = ?
            '''
            items = db_manager.execute_query(items_query, (sale_id,), fetchall=True)
            sale['items'] = items
        
        return sale
    
    def get_sale_by_order_no(self, order_no):
        query = '''
        SELECT s.*, u.username as cashier_name
        FROM sales s
        LEFT JOIN users u ON s.cashier_id = u.id
        WHERE s.order_no = ?
        '''
        sale = db_manager.execute_query(query, (order_no,), fetchone=True)
        
        if sale:
            items_query = '''
            SELECT * FROM sale_items WHERE sale_id = ?
            '''
            items = db_manager.execute_query(items_query, (sale['id'],), fetchall=True)
            sale['items'] = items
        
        return sale
    
    def get_sales_statistics(self, start_date=None, end_date=None):
        conditions = []
        params = []
        
        if start_date:
            conditions.append('DATE(created_at) >= ?')
            params.append(start_date)
        
        if end_date:
            conditions.append('DATE(created_at) <= ?')
            params.append(end_date)
        
        where_clause = ' AND '.join(conditions) if conditions else '1=1'
        
        query = f'''
        SELECT 
            COUNT(*) as total_orders,
            SUM(total_amount) as total_amount,
            SUM(discount) as total_discount,
            SUM(actual_amount) as total_actual_amount
        FROM sales
        WHERE {where_clause}
        '''
        
        result = db_manager.execute_query(query, params if params else None, fetchone=True)
        
        return {
            'total_orders': result['total_orders'] if result else 0,
            'total_amount': result['total_amount'] if result else 0,
            'total_discount': result['total_discount'] if result else 0,
            'total_actual_amount': result['total_actual_amount'] if result else 0
        }
    
    def get_hot_products(self, start_date=None, end_date=None, limit=10):
        conditions = []
        params = []
        
        if start_date:
            conditions.append('DATE(s.created_at) >= ?')
            params.append(start_date)
        
        if end_date:
            conditions.append('DATE(s.created_at) <= ?')
            params.append(end_date)
        
        where_clause = ' AND '.join(conditions) if conditions else '1=1'
        
        query = f'''
        SELECT 
            si.product_id,
            si.product_name,
            SUM(si.quantity) as total_quantity,
            SUM(si.subtotal) as total_amount
        FROM sale_items si
        LEFT JOIN sales s ON si.sale_id = s.id
        WHERE {where_clause}
        GROUP BY si.product_id, si.product_name
        ORDER BY total_quantity DESC
        LIMIT {limit}
        '''
        
        return db_manager.execute_query(query, params if params else None, fetchall=True)
    
    def get_daily_sales(self, start_date, end_date):
        query = '''
        SELECT 
            DATE(created_at) as sale_date,
            COUNT(*) as total_orders,
            SUM(total_amount) as total_amount,
            SUM(discount) as total_discount,
            SUM(actual_amount) as total_actual_amount
        FROM sales
        WHERE DATE(created_at) BETWEEN ? AND ?
        GROUP BY DATE(created_at)
        ORDER BY sale_date DESC
        '''
        
        return db_manager.execute_query(query, (start_date, end_date), fetchall=True)
    
    def get_monthly_sales(self, year):
        query = '''
        SELECT 
            strftime('%m', created_at) as month,
            COUNT(*) as total_orders,
            SUM(total_amount) as total_amount,
            SUM(discount) as total_discount,
            SUM(actual_amount) as total_actual_amount
        FROM sales
        WHERE strftime('%Y', created_at) = ?
        GROUP BY strftime('%m', created_at)
        ORDER BY month
        '''
        
        return db_manager.execute_query(query, (str(year),), fetchall=True)
    
    def calculate_change(self, actual_amount, received_amount):
        if received_amount < actual_amount:
            return False, '收款金额不足'
        
        change = received_amount - actual_amount
        return True, change
    
    def _log_action(self, action, message):
        log_data = {
            'level': 'INFO',
            'module': '销售管理',
            'action': action,
            'user_id': user_manager.current_user['id'] if user_manager.current_user else None,
            'username': user_manager.current_user['username'] if user_manager.current_user else None,
            'message': message
        }
        db_manager.insert('system_logs', log_data)

sale_manager = SaleManager()
