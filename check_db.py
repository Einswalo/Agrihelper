#!/usr/bin/env python
"""Check database contents"""
import sqlite3
import os

db_path = 'agrihelper.db'
if os.path.exists(db_path):
    print(f'Database found: {db_path}')
    print()
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check farmers table
    try:
        cursor.execute('SELECT id, phone_number, name, location, crops FROM farmers')
        farmers = cursor.fetchall()
        print(f'Total farmers in database: {len(farmers)}')
        print()
        
        if farmers:
            print('Farmers:')
            for farmer in farmers:
                print(f'  ID: {farmer[0]}, Phone: {farmer[1]}, Name: {farmer[2]}, Location: {farmer[3]}, Crops: {farmer[4]}')
        else:
            print('No farmers in database')
    except Exception as e:
        print(f'Error querying farmers: {e}')
    
    conn.close()
else:
    print(f'Database not found at {db_path}')
