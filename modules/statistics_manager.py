from datetime import datetime, timedelta
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import db_manager
from modules.sale_manager import sale_manager
from modules.inventory_manager import inventory_manager
from modules.product_manager import product_manager

class StatisticsManager:
    def __init__(self):
        pass
    
    def get_dashboard_data(self):
        today = datetime.now().strftime('%Y-%m-%d')
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        today_stats = sale_manager.get_sales_statistics(start_date=today, end_date=today)
        yesterday_stats = sale_manager.get_sales_statistics(start_date=yesterday, end_date=yesterday)
        
        inventory_summary = inventory_manager.get_inventory_summary()
        
        return {
            'today': {
                'orders': today_stats['total_orders'],
                'amount': today_stats['total_actual_amount'],
                'discount': today_stats['total_discount']
            },
            'yesterday': {
                'orders': yesterday_stats['total_orders'],
                'amount': yesterday_stats['total_actual_amount'],
                'discount': yesterday_stats['total_discount']
            },
            'inventory': {
                'total_products': inventory_summary['total_products'],
                'total_stock': inventory_summary['total_stock'],
                'total_value': inventory_summary['total_inventory_value'],
                'low_stock': inventory_summary['low_stock_count']
            }
        }
    
    def get_sales_trend(self, days=30):
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=days-1)).strftime('%Y-%m-%d')
        
        daily_sales = sale_manager.get_daily_sales(start_date, end_date)
        
        sales_dict = {}
        for sale in daily_sales:
            sales_dict[sale['sale_date']] = sale
        
        result = []
        current = datetime.strptime(start_date, '%Y-%m-%d')
        while current <= datetime.strptime(end_date, '%Y-%m-%d'):
            date_str = current.strftime('%Y-%m-%d')
            if date_str in sales_dict:
                result.append(sales_dict[date_str])
            else:
                result.append({
                    'sale_date': date_str,
                    'total_orders': 0,
                    'total_amount': 0,
                    'total_discount': 0,
                    'total_actual_amount': 0
                })
            current += timedelta(days=1)
        
        return result
    
    def get_monthly_comparison(self, year=None):
        if year is None:
            year = datetime.now().year
        
        monthly_sales = sale_manager.get_monthly_sales(year)
        
        month_names = ['一月', '二月', '三月', '四月', '五月', '六月', 
                      '七月', '八月', '九月', '十月', '十一月', '十二月']
        
        result = []
        for i in range(12):
            month_num = str(i + 1).zfill(2)
            month_data = next((m for m in monthly_sales if m['month'] == month_num), None)
            
            if month_data:
                result.append({
                    'month': month_names[i],
                    'month_num': month_num,
                    'total_orders': month_data['total_orders'],
                    'total_amount': month_data['total_amount'],
                    'total_actual_amount': month_data['total_actual_amount']
                })
            else:
                result.append({
                    'month': month_names[i],
                    'month_num': month_num,
                    'total_orders': 0,
                    'total_amount': 0,
                    'total_actual_amount': 0
                })
        
        return result
    
    def get_hot_products_ranking(self, days=30, limit=10):
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=days-1)).strftime('%Y-%m-%d')
        
        hot_products = sale_manager.get_hot_products(start_date, end_date, limit)
        
        return hot_products
    
    def get_category_sales(self, start_date=None, end_date=None):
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
            c.id as category_id,
            c.name as category_name,
            COUNT(DISTINCT si.sale_id) as total_orders,
            SUM(si.quantity) as total_quantity,
            SUM(si.subtotal) as total_amount
        FROM sale_items si
        LEFT JOIN sales s ON si.sale_id = s.id
        LEFT JOIN products p ON si.product_id = p.id
        LEFT JOIN categories c ON p.category_id = c.id
        WHERE {where_clause}
        GROUP BY c.id, c.name
        ORDER BY total_amount DESC
        '''
        
        return db_manager.execute_query(query, params if params else None, fetchall=True)
    
    def get_inventory_value_by_category(self):
        query = '''
        SELECT 
            c.id as category_id,
            c.name as category_name,
            COUNT(p.id) as product_count,
            SUM(p.stock) as total_stock,
            SUM(p.stock * p.cost) as total_value
        FROM products p
        LEFT JOIN categories c ON p.category_id = c.id
        GROUP BY c.id, c.name
        ORDER BY total_value DESC
        '''
        
        return db_manager.execute_query(query, fetchall=True)
    
    def get_cashier_performance(self, start_date=None, end_date=None):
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
            u.id as cashier_id,
            u.username,
            u.real_name,
            COUNT(s.id) as total_orders,
            SUM(s.total_amount) as total_amount,
            SUM(s.actual_amount) as total_actual_amount,
            AVG(s.actual_amount) as avg_order_amount
        FROM sales s
        LEFT JOIN users u ON s.cashier_id = u.id
        WHERE {where_clause}
        GROUP BY u.id, u.username, u.real_name
        ORDER BY total_actual_amount DESC
        '''
        
        return db_manager.execute_query(query, params if params else None, fetchall=True)

statistics_manager = StatisticsManager()
