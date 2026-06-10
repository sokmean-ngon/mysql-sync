# Docker Usage

## Build Docker Image

From the project root:

```bash
docker build -t mysql-migration-toolkit:latest .
```

Verify image:

```bash
docker images | grep mysql-migration-toolkit
```

Example:

```bash
docker run -it --rm --env-file .env --name mysql-sync mysql-sync:01 python verify.py
```

---

# Common Environment Variables

```bash
SRC_HOST=10.0.0.10
SRC_PORT=3306
SRC_USER=root
SRC_PASSWORD=password
SRC_DB=source_db

DST_HOST=10.0.0.20
DST_PORT=3306
DST_USER=root
DST_PASSWORD=password
DST_DB=destination_db

THREADS=4
CHUNK_SIZE=10000
INSERT_IGNORE=true
```

---

# Step 1 - Create Schema

Single table:

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e TABLE=report_tickets \
-e ALL_TABLES=false \
mysql-migration-toolkit:latest \
python schema.py
```

All tables:

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e ALL_TABLES=true \
mysql-migration-toolkit:latest \
python schema.py
```

---

# Step 2 - Full Load

Single table:

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e TABLE=report_tickets \
-e THREADS=1 \
-e CHUNK_SIZE=10000 \
-e INSERT_IGNORE=true \
mysql-migration-toolkit:latest \
python full_load.py
```

---

# Step 2A - Full Load With Condition

Example:

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e TABLE=report_tickets \
-e WHERE_CLAUSE="report_in_month=202510" \
-e CHUNK_SIZE=10000 \
mysql-migration-toolkit:latest \
python full_load.py
```

---

# Step 2B - Full Database Load

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e ALL_TABLES=true \
-e THREADS=8 \
-e CHUNK_SIZE=50000 \
mysql-migration-toolkit:latest \
python full_load.py
```

---

# Step 3 - Incremental Sync

## ID Mode (Recommended)

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e TABLE=report_tickets \
-e MODE=id \
-e CHUNK_SIZE=10000 \
mysql-migration-toolkit:latest \
python incremental.py
```

---

## Updated_at Mode

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e TABLE=report_tickets \
-e MODE=updated_at \
-e CHUNK_SIZE=10000 \
mysql-migration-toolkit:latest \
python incremental.py
```

---

# Step 4 - Verify Data

Single table:

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e TABLE=report_tickets \
mysql-migration-toolkit:latest \
python verify.py
```

All tables:

```bash
docker run --rm \
-e SRC_HOST=10.0.0.10 \
-e SRC_PORT=3306 \
-e SRC_USER=root \
-e SRC_PASSWORD=password \
-e SRC_DB=source_db \
-e DST_HOST=10.0.0.20 \
-e DST_PORT=3306 \
-e DST_USER=root \
-e DST_PASSWORD=password \
-e DST_DB=destination_db \
-e ALL_TABLES=true \
-e THREADS=8 \
mysql-migration-toolkit:latest \
python verify.py
```

---

# Run as Background Container

Full load:

```bash
docker run -d \
--name mysql-full-load \
--restart unless-stopped \
-e TABLE=report_tickets \
-e THREADS=4 \
-e CHUNK_SIZE=50000 \
mysql-migration-toolkit:latest \
python full_load.py
```

Check logs:

```bash
docker logs -f mysql-full-load
```

---

# Run Scheduled Incremental Sync

Example: every day at 2:00 AM using host cron:

```bash
0 2 * * * docker run --rm \
-e TABLE=report_tickets \
-e MODE=id \
mysql-migration-toolkit:latest \
python incremental.py
```

---

# Production Recommendations

Large tables:

```bash
THREADS=4
CHUNK_SIZE=50000
MODE=id
INSERT_IGNORE=true
```

Very large tables (>100M rows):

```bash
THREADS=8
CHUNK_SIZE=100000
MODE=id
INSERT_IGNORE=true
```

Avoid using `MODE=updated_at` unless the source table has an index on:

```sql
(updated_at)
```

or preferably:

```sql
(updated_at, id)
```
