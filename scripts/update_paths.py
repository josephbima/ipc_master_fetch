#!/usr/bin/env python3
"""
Update file paths in Python scripts after reorganization
"""

import os
import re
from pathlib import Path

# Define path mappings (old -> new)
PATH_MAPPINGS = {
    # Config files
    r"'\.\/cookies\.txt'": "'../config/cookies.txt'",
    r'"\.\/cookies\.txt"': '"../config/cookies.txt"',
    r"cookies\.txt": "../config/cookies.txt",
    r"'\.env'": "'../config/.env'",
    r'"\.env"': '"../config/.env"',
    
    # Data files
    r"'master_alkes_data\.csv'": "'../data/csv/master_alkes_data.csv'",
    r'"master_alkes_data\.csv"': '"../data/csv/master_alkes_data.csv"',
    r"'master_alkes_data2\.csv'": "'../data/csv/master_alkes_data2.csv'",
    r'"master_alkes_data2\.csv"': '"../data/csv/master_alkes_data2.csv"',
    r"'seller_data\.csv'": "'../data/csv/seller_data.csv'",
    r'"seller_data\.csv"': '"../data/csv/seller_data.csv"',
    r"'master_alkes_data\.json'": "'../data/json/master_alkes_data.json'",
    r'"master_alkes_data\.json"': '"../data/json/master_alkes_data.json"',
    r"'updated_tokens\.json'": "'../data/json/updated_tokens.json'",
    r'"updated_tokens\.json"': '"../data/json/updated_tokens.json"',
}

def update_file_paths(file_path):
    """Update paths in a Python file"""
    print(f"Updating {file_path}...")
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Apply all path mappings
    for old_pattern, new_path in PATH_MAPPINGS.items():
        content = re.sub(old_pattern, new_path, content)
    
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  ✓ Updated")
        return True
    else:
        print(f"  - No changes needed")
        return False

def main():
    """Main function"""
    print("=" * 60)
    print("Updating file paths in Python scripts")
    print("=" * 60)
    
    # Get all Python files in scripts directory
    scripts_dir = Path('scripts')
    if not scripts_dir.exists():
        print("❌ Scripts directory not found. Run reorganize.sh first!")
        return
    
    python_files = list(scripts_dir.glob('*.py'))
    
    if not python_files:
        print("❌ No Python files found in scripts directory")
        return
    
    updated_count = 0
    for py_file in python_files:
        if update_file_paths(py_file):
            updated_count += 1
    
    print("\n" + "=" * 60)
    print(f"✅ Updated {updated_count} file(s)")
    print("=" * 60)

if __name__ == '__main__':
    main()

