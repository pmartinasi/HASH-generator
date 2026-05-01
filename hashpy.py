import os
import hashlib
import sys
import time
import mysql.connector
import multiprocessing as mp

# ---------- CONFIG ----------
MYSQL_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "retrohash"
}

BATCH_SIZE = 20000
QUEUE_SIZE = 20000
NUM_WORKERS = 7 * mp.cpu_count() 
#NUM_WORKERS = 32 


# ---------- DB SETUP ----------
def create_database():
    conn = mysql.connector.connect(
        host=MYSQL_CONFIG["host"],
        user=MYSQL_CONFIG["user"],
        password=MYSQL_CONFIG["password"]
    )
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS retrohash;")
    conn.close()


def create_table():
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS hashes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            TEXT TEXT NOT NULL,
            DATA BLOB,
            MD5 VARCHAR(32) NOT NULL,
            SHA1 VARCHAR(40) NOT NULL,
            SHA256 VARCHAR(64) NOT NULL,
            SHA512 VARCHAR(128) NOT NULL,
            SHA3_256 VARCHAR(64) NOT NULL,
            SHA3_512 VARCHAR(128) NOT NULL UNIQUE
        );
    """)

    conn.close()


# ---------- HASH WORKER ----------
def hash_worker(input_q, output_q):
    while True:
        text = input_q.get()
        if text is None:
            break

        data = text.encode("utf-8")

        hashes = (
            text,
            data,
            hashlib.md5(data).hexdigest(),
            hashlib.sha1(data).hexdigest(),
            hashlib.sha256(data).hexdigest(),
            hashlib.sha512(data).hexdigest(),
            hashlib.sha3_256(data).hexdigest(),
            hashlib.sha3_512(data).hexdigest(),
        )

        output_q.put(hashes)


# ---------- DB WRITER ----------
def db_writer(output_q):
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = conn.cursor()

    batch = []
    total = 0

    while True:
        item = output_q.get()
        if item is None:
            break

        batch.append(item)

        if len(batch) >= BATCH_SIZE:
            cursor.executemany("""
                INSERT IGNORE INTO hashes
                (TEXT, DATA, MD5, SHA1, SHA256, SHA512, SHA3_256, SHA3_512)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, batch)

            conn.commit()
            total += len(batch)
            print(f"Inserted {total} rows...")
            batch.clear()

    # Final flush
    if batch:
        cursor.executemany("""
            INSERT IGNORE INTO hashes
            (TEXT, DATA, MD5, SHA1, SHA256, SHA512, SHA3_256, SHA3_512)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, batch)

        conn.commit()
        total += len(batch)

    print(f"Final insert count: {total}")
    conn.close()


# ---------- PIPELINE ----------
def process_files(file_list):
    input_q = mp.Queue(maxsize=QUEUE_SIZE)
    output_q = mp.Queue(maxsize=QUEUE_SIZE)

    # Start hash workers
    workers = []
    for _ in range(NUM_WORKERS):
        p = mp.Process(target=hash_worker, args=(input_q, output_q))
        p.start()
        workers.append(p)

    # Start DB writer
    writer = mp.Process(target=db_writer, args=(output_q,))
    writer.start()

    # Feed all files
    for filepath in file_list:
        print(f"Processing: {filepath}")
        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        input_q.put(line)
        except Exception as e:
            print(f"Error reading {filepath}: {e}")

    # Stop workers
    for _ in workers:
        input_q.put(None)

    for p in workers:
        p.join()

    # Stop writer
    output_q.put(None)
    writer.join()


# ---------- MAIN ----------
def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <directory>")
        sys.exit(1)

    directory = sys.argv[1]

    if not os.path.isdir(directory):
        print(f"Error: '{directory}' is not a valid directory")
        sys.exit(1)

    create_database()
    create_table()

    # Collect all .txt files recursively
    txt_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            extensiones_validas = (".txt", ".csv", ".log", ".c", ".h", ".py", ".sh", ".1linea")
            if file.lower().endswith(extensiones_validas):
                txt_files.append(os.path.join(root, file))

    if not txt_files:
        print("No .txt files found.")
        return

    start = time.time()

    process_files(txt_files)

    end = time.time()
    print(f"Done in {end - start:.2f} seconds")


if __name__ == "__main__":
    mp.set_start_method("spawn")  # safer cross-platform
    main()