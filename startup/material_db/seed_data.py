import sqlite3
import pandas as pd
import os

DB_NAME = r"C:\Users\dynes_a8o3v6h\.antigravity\startup project\materials-DB\startup\material_db\database.db"

def seed():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    # Clear existing data for testing
    cur.execute("DELETE FROM materials")
    
    data = [
        ("Steel A", "Metals", 100, 200, 0.001, 200000),
        ("Steel B", "Metals", 120, 240, 0.0012, 200000),
        ("Aluminum 6061", "Metals", 45, 90, 0.0013, 69000),
        ("Titanium Alloy", "Metals", 150, 300, 0.002, 110000),
        ("Copper", "Metals", 35, 70, 0.003, 117000),
        
        ("HDPE", "Polymers", 10, 20, 0.1, 800),
        ("Polycarbonate", "Polymers", 25, 50, 0.05, 2300),
        ("Nylon 6,6", "Polymers", 30, 60, 0.15, 3000),
        ("PTFE (Teflon)", "Polymers", 8, 16, 0.4, 500),
        ("PVC", "Polymers", 15, 30, 0.2, 3000),
        
        ("Alumina (Al2O3)", "Ceramics", 300, 400, 0.0001, 380000),
        ("Silicon Carbide", "Ceramics", 400, 500, 0.0001, 410000),
        ("Zirconia", "Ceramics", 250, 350, 0.0002, 210000),
        ("Glass (Borosilicate)", "Ceramics", 60, 80, 0.0001, 64000),
        
        ("Carbon Fiber Combo", "Composites", 500, 1000, 0.002, 135000),
        ("Fiberglass", "Composites", 200, 400, 0.005, 72000),
        ("Carbon-Epoxy", "Composites", 600, 1200, 0.003, 150000),
        ("Kevlar Composite", "Composites", 400, 800, 0.01, 80000)
    ]
    
    cur.executemany("""
        INSERT INTO materials (name, category, force, stress, strain, elasticity)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)
    
    conn.commit()
    conn.close()
    print("Seed data inserted successfully.")

if __name__ == "__main__":
    seed()
