#!/usr/bin/env python
import sys
import asyncio
sys.path.insert(0, '/Users/lesaminov/PycharmProjects/diplom/backend')
from src.database import engine
from sqlalchemy import text

async def populate_test_data():
    async with engine.begin() as conn:
        print("=== Adding prices to completed orders ===")
        
        # Update completed orders with some prices
        prices = {
            1: 5000.0,
            2: 3500.0,
            5: 7200.0,
            15: 4800.0,
        }
        
        for order_id, price in prices.items():
            await conn.execute(text(f"UPDATE orders SET total_price = {price} WHERE id = {order_id}"))
            print(f"  Order {order_id}: total_price = {price}")
        
        print("\n=== Verification ===")
        result = await conn.execute(text('''
            SELECT id, title, status, total_price, completed_at
            FROM orders
            WHERE status = 'completed'
            ORDER BY id
        '''))
        rows = result.fetchall()
        print(f"Completed orders:")
        total = 0
        for row in rows:
            total += row[3] or 0
            print(f"  Order {row[0]}: {row[1]}, Price: {row[3]}, Completed: {row[4]}")
        print(f"\nTotal revenue (sum of all completed): {total}")

if __name__ == '__main__':
    asyncio.run(populate_test_data())

