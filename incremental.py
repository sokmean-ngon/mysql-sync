import mysql.connector
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

from config import *


def get_last_id(dst_conn, table):
    cursor = dst_conn.cursor()

    try:
        cursor.execute(
            f"SELECT COALESCE(MAX(id), 0) FROM `{table}`"
        )

        return cursor.fetchone()[0] or 0

    finally:
        cursor.close()


def get_last_updated_at(dst_conn, table):
    cursor = dst_conn.cursor()

    try:
        cursor.execute(
            f"SELECT MAX(updated_at) FROM `{table}`"
        )

        value = cursor.fetchone()[0]

        if value is None:
            return datetime(1970, 1, 1)

        return value

    finally:
        cursor.close()


def copy_incremental(table):
    src = mysql.connector.connect(**SRC_MYSQL)
    dst = mysql.connector.connect(**DST_MYSQL)

    src_cur = src.cursor(dictionary=True, buffered=False)
    dst_cur = dst.cursor()

    try:
        copied_rows = 0
        batch_count = 0

        if MODE == "id":

            last_id = get_last_id(dst, table)

            print(
                f"{table}: last_id={last_id}",
                flush=True
            )

        elif MODE == "updated_at":

            last_updated_at = get_last_updated_at(
                dst,
                table
            )

            print(
                f"{table}: last_updated_at={last_updated_at}",
                flush=True
            )

        else:
            raise ValueError(
                f"Unsupported MODE={MODE}"
            )

        while True:

            if MODE == "id":

                sql = f"""
                SELECT *
                FROM `{table}`
                WHERE id > %s
                ORDER BY id
                LIMIT {CHUNK_SIZE}
                """

                src_cur.execute(
                    sql,
                    (last_id,)
                )

            else:

                sql = f"""
                SELECT *
                FROM `{table}`
                WHERE updated_at > %s
                ORDER BY updated_at
                LIMIT {CHUNK_SIZE}
                """

                src_cur.execute(
                    sql,
                    (last_updated_at,)
                )

            rows = src_cur.fetchall()

            if not rows:
                break

            cols = list(rows[0].keys())

            col_sql = ",".join(
                f"`{c}`"
                for c in cols
            )

            placeholders = ",".join(
                ["%s"] * len(cols)
            )

            insert_mode = (
                "INSERT IGNORE"
                if INSERT_IGNORE
                else "INSERT"
            )

            insert_sql = f"""
            {insert_mode}
            INTO `{table}`
            ({col_sql})
            VALUES ({placeholders})
            """

            data = [
                tuple(row[c] for c in cols)
                for row in rows
            ]

            dst_cur.executemany(
                insert_sql,
                data
            )

            batch_count += 1

            if batch_count % COMMIT_EVERY == 0:
                dst.commit()
            # dst.commit()

            copied_rows += len(rows)

            if MODE == "id":

                last_id = rows[-1]["id"]

                print(
                    f"{table}: copied {len(rows):,} rows "
                    f"(last_id={last_id:,}, total={copied_rows:,})",
                    flush=True
                )

            else:

                last_updated_at = rows[-1]["updated_at"]

                print(
                    f"{table}: copied {len(rows):,} rows "
                    f"(updated_at={last_updated_at}, total={copied_rows:,})",
                    flush=True
                )
        dst.commit()
        print(
            f"[DONE] {table}: total_rows={copied_rows:,}",
            flush=True
        )

    except Exception as e:

        print(
            f"[ERROR] {table}: {e}",
            flush=True
        )

        raise

    finally:

        src_cur.close()
        dst_cur.close()

        src.close()
        dst.close()


def get_tables():
    src = mysql.connector.connect(**SRC_MYSQL)

    try:
        cur = src.cursor()

        if ALL_TABLES:
            cur.execute("SHOW TABLES")
            tables = [
                r[0]
                for r in cur.fetchall()
            ]
        else:
            tables = [TABLE]

        cur.close()

        return tables

    finally:
        src.close()


def main():

    tables = get_tables()

    print(
        f"MODE={MODE} "
        f"| TABLES={len(tables)} "
        f"| THREADS={THREADS} "
        f"| CHUNK_SIZE={CHUNK_SIZE}",
        flush=True
    )

    with ThreadPoolExecutor(
        max_workers=THREADS
    ) as executor:

        futures = [
            executor.submit(
                copy_incremental,
                table
            )
            for table in tables
        ]

        for future in as_completed(futures):
            try:
                future.result()
            except Exception as e:
                print(
                    f"[THREAD ERROR] {e}",
                    flush=True
                )


if __name__ == "__main__":
    main()