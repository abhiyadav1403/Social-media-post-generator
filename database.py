import sqlite3
import csv
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "social_media.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT NOT NULL,
            platform TEXT NOT NULL,
            tone TEXT NOT NULL,
            hook TEXT,
            caption TEXT NOT NULL,
            hashtags TEXT,
            cta TEXT,
            image_prompt TEXT,
            is_favorite INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_post(topic, platform, tone, hook, caption, hashtags, cta, image_prompt):
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO posts (topic, platform, tone, hook, caption, hashtags, cta, image_prompt)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (topic, platform, tone, hook, caption, hashtags, cta, image_prompt))
    conn.commit()
    post_id = cursor.lastrowid
    conn.close()
    return post_id

def get_posts(search_query="", platform_filter="All", favorites_only=False, limit=50):
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM posts WHERE 1=1"
    params = []
    
    if search_query and search_query.strip():
        query += " AND (topic LIKE ? OR caption LIKE ? OR hashtags LIKE ?)"
        pattern = f"%{search_query.strip()}%"
        params.extend([pattern, pattern, pattern])
        
    if platform_filter and platform_filter != "All":
        query += " AND platform = ?"
        params.append(platform_filter)
        
    if favorites_only:
        query += " AND is_favorite = 1"
        
    query += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    posts = [dict(row) for row in rows]
    conn.close()
    return posts

def get_post_by_id(post_id):
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM posts WHERE id = ?", (post_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def toggle_favorite(post_id):
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT is_favorite FROM posts WHERE id = ?", (post_id,))
    row = cursor.fetchone()
    if row:
        new_val = 0 if row["is_favorite"] == 1 else 1
        cursor.execute("UPDATE posts SET is_favorite = ? WHERE id = ?", (new_val, post_id))
        conn.commit()
        conn.close()
        return new_val
    conn.close()
    return 0

def delete_post(post_id):
    init_db()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM posts WHERE id = ?", (post_id,))
    conn.commit()
    conn.close()
    return True

def export_to_csv(filepath=None):
    init_db()
    if not filepath:
        filepath = os.path.join(os.path.dirname(__file__), "exported_social_posts.csv")
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, topic, platform, tone, hook, caption, hashtags, cta, image_prompt, is_favorite, created_at FROM posts ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Topic", "Platform", "Tone", "Hook", "Caption", "Hashtags", "CTA", "Image Prompt", "Is Favorite", "Created At"])
        for r in rows:
            writer.writerow([r["id"], r["topic"], r["platform"], r["tone"], r["hook"], r["caption"], r["hashtags"], r["cta"], r["image_prompt"], "Yes" if r["is_favorite"] else "No", r["created_at"]])
            
    return filepath

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")
