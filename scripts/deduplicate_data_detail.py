#!/usr/bin/env python3
"""
Deduplicate data_detail.csv based on the 'id' column
Keeps the last occurrence of each unique ID
"""

import csv
from collections import OrderedDict
from pathlib import Path

# Paths
script_dir = Path(__file__).parent
project_root = script_dir.parent
input_file = project_root / 'data_detail.csv'
output_file = project_root / 'data_detail_unique.csv'

print("=" * 70)
print("🔄 Deduplicating data_detail.csv by 'id' column")
print("=" * 70)

print(f"\n📂 Reading: {input_file}")

# Read and deduplicate by id (keeping last occurrence)
rows = OrderedDict()
total_rows = 0
empty_ids = 0

try:
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        
        for row in reader:
            total_rows += 1
            product_id = row.get('id', '').strip()
            
            if product_id:
                rows[product_id] = row  # Last one wins
            else:
                empty_ids += 1
    
    print(f"✅ Read {total_rows:,} rows from CSV")
    print(f"📊 Found {len(rows):,} unique product IDs")
    print(f"⚠️  Found {empty_ids:,} rows with empty/missing ID")
    print(f"🗑️  Removed {total_rows - len(rows) - empty_ids:,} duplicate rows")
    
    # Write deduplicated data
    print(f"\n💾 Writing deduplicated data to: {output_file}")
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows.values())
    
    print(f"✅ Saved {len(rows):,} unique records")
    
    # Statistics
    print("\n" + "=" * 70)
    print("📈 Summary")
    print("=" * 70)
    print(f"Input rows: {total_rows:,}")
    print(f"Unique IDs: {len(rows):,}")
    print(f"Duplicates removed: {total_rows - len(rows) - empty_ids:,}")
    print(f"Empty IDs skipped: {empty_ids:,}")
    print(f"Output file: {output_file}")
    print("=" * 70)
    print("✅ Complete!")
    
except FileNotFoundError:
    print(f"❌ Error: File not found - {input_file}")
except Exception as e:
    print(f"❌ Error: {e}")

