import os
import sys

# Add project root to path
sys.path.append(os.path.abspath('.'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'waste_analysis_sys.settings')

import django
django.setup()

from dashboard.db.mongo_client import get_waste_data

print("Attempting to get waste data...")
try:
    df = get_waste_data()
    print(f"Success! Loaded {len(df)} records.")
except Exception as e:
    print(f"Error: {e}")
