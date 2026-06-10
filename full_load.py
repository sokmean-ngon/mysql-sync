import mysql.connector
from concurrent.futures import ThreadPoolExecutor
from config import *

def copy_table(table):

    src = mysql.connector.connect(**SRC_MYSQL)
    dst = mysql.connector.connect(**DST_MYSQL)

    src_cur = src.cursor(dictionary=True)
    dst_cur = dst.cursor()

    last_id = 0

    copied_rows = 0

    while True:

        sql = f"""
        SELECT *
        FROM `{table}`
        WHERE id > %s
        """

        params = [last_id]

        if WHERE_CLAUSE:
            sql += f" AND ({WHERE_CLAUSE})"
        
        sql += f"""
        ORDER BY id
        LIMIT {CHUNK_SIZE}
        """

        src_cur.execute(sql, params)

        rows = src_cur.fetchall()

        if not rows:
            break

        cols = list(rows[0].keys())

        col_sql = ",".join(f"`{c}`" for c in cols)
        placeholder = ",".join(["%s"] * len(cols))

        insert_mode = "INSERT IGNORE" if INSERT_IGNORE else "INSERT"

        insert_sql = f"""
        {insert_mode}
        INTO `{table}`
        ({col_sql})
        VALUES ({placeholder})
        """

        data = [
            tuple(r[c] for c in cols)
            for r in rows
        ]

        dst_cur.executemany(insert_sql, data)
        dst.commit()

        last_id = rows[-1]["id"]

        copied_rows += len(rows)

        print(
            f"{table}: copied {len(rows)} rows "
            f"(last_id={last_id}, total={copied_rows:,})",
            flush=True
        )

    print(
        f"[DONE] {table}: total_rows={copied_rows:,}"
    )
    src_cur.close()
    dst_cur.close()
    src.close()
    dst.close()


src = mysql.connector.connect(**SRC_MYSQL)
cur = src.cursor()

if ALL_TABLES:
    cur.execute("SHOW TABLES")
    tables = [r[0] for r in cur.fetchall()]
else:
    tables = [TABLE]

with ThreadPoolExecutor(max_workers=THREADS) as executor:
    executor.map(copy_table, tables)