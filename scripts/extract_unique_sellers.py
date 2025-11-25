#!/usr/bin/env python3
"""
Extract unique seller IDs from data_detail.csv
"""

import csv
import json
from pathlib import Path
from collections import Counter

# Paths
script_dir = Path(__file__).parent
project_root = script_dir.parent
csv_file = project_root / "data_detail.csv"
output_txt = project_root / "unique_seller_ids.txt"
output_json = project_root / "unique_seller_ids.json"
output_csv = project_root / "unique_seller_ids.csv"

print("="*70)
print("🔍 Extracting Unique Seller IDs from data_detail.csv")
print("="*70)

# Read CSV and extract seller_id column
seller_ids = []
total_rows = 0

print(f"\n📂 Reading: {csv_file}")

try:
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            total_rows += 1
            seller_id = row.get('seller_id', '').strip()
            if seller_id:  # Only add non-empty seller IDs
                seller_ids.append(seller_id)
    
    print(f"✅ Read {total_rows:,} rows from CSV")
    print(f"📊 Found {len(seller_ids):,} non-empty seller IDs")
    
    # Get unique seller IDs
    unique_sellers = sorted(set(seller_ids))
    print(f"✨ Found {len(unique_sellers):,} unique seller IDs")
    
    # Count occurrences
    seller_counts = Counter(seller_ids)
    
    # Display statistics
    print("\n" + "="*70)
    print("📈 Statistics")
    print("="*70)
    print(f"Total rows in CSV: {total_rows:,}")
    print(f"Total seller IDs (non-empty): {len(seller_ids):,}")
    print(f"Unique seller IDs: {len(unique_sellers):,}")
    print(f"Empty/missing seller IDs: {total_rows - len(seller_ids):,}")
    
    # Top 10 sellers by product count
    print("\n📊 Top 10 Sellers by Product Count:")
    print("-" * 70)
    for idx, (seller_id, count) in enumerate(seller_counts.most_common(10), 1):
        print(f"{idx:2d}. {seller_id} - {count:,} products")
    
    # Save to text file (one per line)
    with open(output_txt, 'w', encoding='utf-8') as f:
        for seller_id in unique_sellers:
            f.write(f"{seller_id}\n")
    
    print(f"\n💾 Saved unique seller IDs to: {output_txt}")
    
    # Save to JSON with counts
    seller_data = {
        "total_unique_sellers": len(unique_sellers),
        "total_products": len(seller_ids),
        "seller_ids": unique_sellers,
        "seller_product_counts": {
            seller_id: seller_counts[seller_id] 
            for seller_id in unique_sellers
        }
    }
    
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(seller_data, f, indent=2, ensure_ascii=False)
    
    print(f"💾 Saved detailed data to: {output_json}")
    
    # Save to CSV file with counts and percentages
    with open(output_csv, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['seller_id', 'product_count', 'percentage'])
        total_products = len(seller_ids)
        for seller_id in unique_sellers:
            count = seller_counts[seller_id]
            percentage = (count / total_products * 100) if total_products > 0 else 0
            writer.writerow([seller_id, count, f"{percentage:.2f}%"])
    
    print(f"💾 Saved CSV to: {output_csv}")
    
    # Display first 20 unique seller IDs
    print("\n" + "="*70)
    print("🆔 First 20 Unique Seller IDs:")
    print("="*70)
    for idx, seller_id in enumerate(unique_sellers[:20], 1):
        count = seller_counts[seller_id]
        print(f"{idx:2d}. {seller_id} ({count:,} products)")
    
    if len(unique_sellers) > 20:
        print(f"\n... and {len(unique_sellers) - 20:,} more")
    
    print("\n" + "="*70)
    print("✅ Complete!")
    print("="*70)
    
except FileNotFoundError:
    print(f"❌ Error: File not found - {csv_file}")
    print("   Make sure data_detail.csv exists in the project root")
except Exception as e:
    print(f"❌ Error: {e}")

