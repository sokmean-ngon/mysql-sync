import mysql.connector
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import *

def get_tables():
    src = mysql.connector.connect(**SRC_MYSQL)

    try:
        cur = src.cursor()

        if ALL_TABLES:
            cur.execute("SHOW TABLES")
            tables = [r[0] for r in cur.fetchall()]
        else:
            tables = [TABLE]

        cur.close()

        return tables

    finally:
        src.close()


def verify_table(table):
    src = mysql.connector.connect(**SRC_MYSQL)
    dst = mysql.connector.connect(**DST_MYSQL)

    src_cur = src.cursor()
    dst_cur = dst.cursor()

    try:
        # destination min/max id
        dst_cur.execute(
            f"""
            SELECT
                MIN(id),
                MAX(id),
                COUNT(*)
            FROM `{table}`
            """
        )

        result = dst_cur.fetchone()

        min_id = result[0]
        max_id = result[1]
        dst_count = result[2]

        if min_id is None:
            print(
                f"[EMPTY] {table}: destination empty",
                flush=True
            )
            return

        # source count in same range
        src_cur.execute(
            f"""
            SELECT COUNT(*)
            FROM `{table}`
            WHERE id BETWEEN %s AND %s
            """,
            (min_id, max_id)
        )

        src_count = src_cur.fetchone()[0]

        if src_count == dst_count:

            print(
                f"[OK] {table} "
                f"| min_id={min_id:,} "
                f"| max_id={max_id:,} "
                f"| count={dst_count:,}",
                flush=True
            )

        else:

            diff = src_count - dst_count

            print(
                f"[MISMATCH] {table} "
                f"| source={src_count:,} "
                f"| destination={dst_count:,} "
                f"| diff={diff:,} "
                f"| min_id={min_id:,} "
                f"| max_id={max_id:,}",
                flush=True
            )

    except Exception as e:

        print(
            f"[ERROR] {table}: {e}",
            flush=True
        )

    finally:

        src_cur.close()
        dst_cur.close()

        src.close()
        dst.close()


def main():

    tables = get_tables()

    print(
        f"Verifying {len(tables)} tables "
        f"with {THREADS} threads",
        flush=True
    )

    with ThreadPoolExecutor(
        max_workers=THREADS
    ) as executor:

        futures = [
            executor.submit(
                verify_table,
                table
            )
            for table in tables
        ]

        for future in as_completed(futures):
            future.result()

    print(
        "[DONE] Verification completed",
        flush=True
    )


if __name__ == "__main__":
    main()