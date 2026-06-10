import re
import mysql.connector
from config import SRC_MYSQL, DST_MYSQL, TABLE, ALL_TABLES


def get_tables(src_cur):
    if ALL_TABLES:
        src_cur.execute("SHOW TABLES")
        return [r[0] for r in src_cur.fetchall()]

    if not TABLE:
        raise ValueError(
            "TABLE is required when ALL_TABLES=false"
        )

    return [TABLE]


def normalize_create_sql(table, create_sql):
    """
    Make source DDL compatible with destination MySQL.
    """

    # Replace double quotes with backticks
    create_sql = create_sql.replace('"', '`')

    # CREATE TABLE -> CREATE TABLE IF NOT EXISTS
    create_sql = re.sub(
        r"CREATE TABLE\s+`?%s`?" % re.escape(table),
        f"CREATE TABLE IF NOT EXISTS `{table}`",
        create_sql,
        flags=re.IGNORECASE
    )

    # Remove AUTO_INCREMENT value
    create_sql = re.sub(
        r"\sAUTO_INCREMENT=\d+",
        "",
        create_sql,
        flags=re.IGNORECASE
    )

    # Remove DEFINER clause
    create_sql = re.sub(
        r"DEFINER=`[^`]+`@`[^`]+`",
        "",
        create_sql,
        flags=re.IGNORECASE
    )

    # Remove SQL SECURITY clause
    create_sql = re.sub(
        r"SQL SECURITY DEFINER",
        "",
        create_sql,
        flags=re.IGNORECASE
    )

    return create_sql


def create_table(src_cur, dst_cur, table):
    src_cur.execute(f"SHOW CREATE TABLE `{table}`")

    row = src_cur.fetchone()

    if not row:
        raise Exception(
            f"Cannot get schema for table {table}"
        )

    create_sql = row[1]

    create_sql = normalize_create_sql(
        table,
        create_sql
    )

    print(f"[CREATE] {table}")

    try:
        dst_cur.execute(create_sql)

    except Exception:
        print("\n========================")
        print(f"FAILED TABLE: {table}")
        print("========================")
        print(create_sql)
        print("========================\n")
        raise


def main():
    src = mysql.connector.connect(**SRC_MYSQL)
    dst = mysql.connector.connect(**DST_MYSQL)

    src_cur = src.cursor()
    dst_cur = dst.cursor()

    tables = get_tables(src_cur)

    print(f"Total tables: {len(tables)}")

    success = 0
    failed = 0

    for table in tables:
        try:
            create_table(
                src_cur,
                dst_cur,
                table
            )

            dst.commit()

            success += 1

        except Exception as e:
            failed += 1

            print(
                f"[ERROR] {table}: {e}"
            )

    print("\n========== SUMMARY ==========")
    print(f"Success : {success}")
    print(f"Failed  : {failed}")
    print("=============================")

    src_cur.close()
    dst_cur.close()

    src.close()
    dst.close()


if __name__ == "__main__":
    main()