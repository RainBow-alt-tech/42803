import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import db_manager, DatabaseManager, DatabaseSecurityError

def test_singleton():
    print('\n=== 测试单例模式 ===')
    db1 = DatabaseManager()
    db2 = DatabaseManager()
    print(f'   db1 is db2: {db1 is db2}')
    if db1 is db2:
        print('   单例模式测试通过!')
    else:
        print('   单例模式测试失败!')
    return db1 is db2

def test_connection():
    print('\n=== 测试连接池和自动重连 ===')
    try:
        conn1 = db_manager._get_connection()
        print(f'   连接获取成功: {conn1}')
        print('   连接测试通过!')
        return True
    except Exception as e:
        print(f'   连接测试失败: {e}')
        return False

def test_table_validation():
    print('\n=== 测试表名验证 ===')
    all_passed = True
    
    try:
        db_manager._validate_table_name('users')
        print('   有效表名验证通过')
    except DatabaseSecurityError:
        print('   有效表名验证失败')
        all_passed = False
    
    try:
        db_manager._validate_table_name('invalid_table')
        print('   无效表名验证失败 - 应该抛出异常')
        all_passed = False
    except DatabaseSecurityError as e:
        print(f'   无效表名验证通过 - 正确抛出异常')
    
    return all_passed

def test_column_validation():
    print('\n=== 测试列名验证 ===')
    all_passed = True
    
    try:
        db_manager._validate_column_name('users', 'username')
        print('   有效列名验证通过')
    except DatabaseSecurityError:
        print('   有效列名验证失败')
        all_passed = False
    
    try:
        db_manager._validate_column_name('users', 'invalid_column')
        print('   无效列名验证失败 - 应该抛出异常')
        all_passed = False
    except DatabaseSecurityError as e:
        print(f'   无效列名验证通过 - 正确抛出异常')
    
    return all_passed

def test_condition_validation():
    print('\n=== 测试条件验证 ===')
    all_passed = True
    
    try:
        db_manager._validate_condition("username = 'admin'")
        print('   有效条件验证通过')
    except DatabaseSecurityError:
        print('   有效条件验证失败')
        all_passed = False
    
    try:
        db_manager._validate_condition("' OR '1'='1")
        print('   SQL注入条件验证失败 - 应该抛出异常')
        all_passed = False
    except DatabaseSecurityError as e:
        print(f'   SQL注入条件验证通过 - 正确抛出异常')
    
    try:
        db_manager._validate_condition("username = ?")
        print('   参数化条件验证通过')
    except DatabaseSecurityError:
        print('   参数化条件验证失败')
        all_passed = False
    
    return all_passed

def test_basic_query():
    print('\n=== 测试基本查询 ===')
    try:
        users = db_manager.select_all('users')
        print(f'   查询到 {len(users)} 个用户')
        for user in users:
            print(f'      - {user["username"]} ({user["role"]})')
        print('   基本查询测试通过!')
        return True
    except Exception as e:
        print(f'   基本查询测试失败: {e}')
        return False

def test_transaction():
    print('\n=== 测试事务管理 ===')
    try:
        with db_manager.transaction() as conn:
            print('   事务开始成功')
            print('   事务测试通过!')
        return True
    except Exception as e:
        print(f'   事务测试失败: {e}')
        return False

def main():
    print('=== 数据库管理器测试 ===')
    
    results = []
    
    results.append(('单例模式', test_singleton()))
    results.append(('连接测试', test_connection()))
    results.append(('表名验证', test_table_validation()))
    results.append(('列名验证', test_column_validation()))
    results.append(('条件验证', test_condition_validation()))
    results.append(('基本查询', test_basic_query()))
    results.append(('事务管理', test_transaction()))
    
    print('\n' + '='*50)
    print('测试结果汇总:')
    print('='*50)
    
    all_passed = True
    for name, passed in results:
        status = '通过' if passed else '失败'
        print(f'   {name}: {status}')
        if not passed:
            all_passed = False
    
    print('='*50)
    if all_passed:
        print('所有测试通过!')
    else:
        print('部分测试失败!')
    
    return all_passed

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
