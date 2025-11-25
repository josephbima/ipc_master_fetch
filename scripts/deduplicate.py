import csv
from collections import OrderedDict

input_file = '../data/csv/master_alkes_data2.csv'
output_file = '../data/csv/master_alkes_data2_unique.csv'

# Read and deduplicate by external_id (keeping last occurrence)
rows = OrderedDict()
with open(input_file, 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        external_id = row['external_id']
        rows[external_id] = row  # Last one wins

# Write deduplicated data
with open(output_file, 'w', newline='', encoding='utf-8') as f:
    if rows:
        writer = csv.DictWriter(f, fieldnames=rows[next(iter(rows))].keys())
        writer.writeheader()
        writer.writerows(rows.values())

print(f"Deduplicated: {len(rows)} unique records")