import os
import sqlite3
import cv2
import numpy as np

# Configuration
DB_PATH = 'signlang.db'
DATASET_DIR = 'asl_dataset'

def compute_phash(image_path):
    """Simplified phash for population"""
    try:
        img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return None
        img = cv2.resize(img, (32, 32))
        img = np.float32(img)
        dct = cv2.dct(img)
        dct_low = dct[:8, :8]
        avg = dct_low.mean()
        diff = dct_low > avg
        return ''.join(['1' if x else '0' for x in diff.flatten()])
    except Exception as e:
        print(f"Error computing phash for {image_path}: {e}")
        return None

def populate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Ensure table exists (though app.py should handle this, let's be safe)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS signs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_path TEXT UNIQUE NOT NULL,
            label TEXT NOT NULL,
            phash TEXT
        )
    ''')
    
    # Get existing labels to avoid duplicates if needed, or just clear and refill?
    # User said "loaded from the databases", let's just add new ones if they don't exist.
    
    for label in os.listdir(DATASET_DIR):
        label_dir = os.path.join(DATASET_DIR, label)
        if not os.path.isdir(label_dir):
            continue
            
        # Get all images in this folder
        images = [f for f in os.listdir(label_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        if not images:
            continue
            
        # For the lookup module, we just need one good image.
        # But for prediction, more is better. Let's add at least the first one for now.
        # Or better: add all of them to the database to improve prediction too?
        # The user's request is specific to "sign of the letter", so let's ensure we have a good one.
        
        # We'll add the first one if it's not already there.
        first_img = images[0]
        relative_path = os.path.join(DATASET_DIR, label, first_img).replace('\\', '/')
        
        cursor.execute("SELECT id FROM signs WHERE label = ?", (label,))
        exists = cursor.fetchone()
        
        if not exists:
            print(f"Adding sign for {label}: {relative_path}")
            phash = compute_phash(relative_path)
            cursor.execute("INSERT INTO signs (image_path, label, phash) VALUES (?, ?, ?)", 
                           (relative_path, label, phash))
        else:
            print(f"Sign for {label} already exists in database.")
            # Optionally update path if it's currently pointing to 'uploads/...'
            cursor.execute("UPDATE signs SET image_path = ? WHERE label = ? AND image_path LIKE 'uploads/%'", 
                           (relative_path, label))

    conn.commit()
    conn.close()
    print("Database population complete.")

if __name__ == '__main__':
    populate()
