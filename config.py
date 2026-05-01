import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'supermarket.db')
BACKUP_DIR = os.path.join(BASE_DIR, 'backups')
LOG_DIR = os.path.join(BASE_DIR, 'logs')

DEFAULT_ADMIN_USERNAME = 'admin'
DEFAULT_ADMIN_PASSWORD = 'admin123'

INVENTORY_WARNING_THRESHOLD = 10

for directory in [BACKUP_DIR, LOG_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)
