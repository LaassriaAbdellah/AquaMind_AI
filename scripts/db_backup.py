"""V09-04: back up the local database and prove the backup restores.

Run (database up): python -X utf8 scripts/db_backup.py
The restore goes into a new temporary database; the working database is only read.
"""

from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BACKUPS = ROOT / "data" / "backups"
COMPOSE = ["docker", "compose", "-f", str(ROOT / "compose.db.yaml"), "exec", "-T", "db"]
TABLES = ["zone", "source", "drought_monthly", "dam_observation", "forecast", "schema_migration"]


def run(*command, **options):
    return subprocess.run([*COMPOSE, *command], check=True, timeout=300, **options)


def fingerprint(database):
    """Row count and content hash of each table."""
    result = {}
    for table in TABLES:
        query = (f"SELECT count(*), md5(coalesce(string_agg(t::text, '|' ORDER BY t::text), '')) "
                 f"FROM {table} t")
        reply = run("psql", "-U", "aquamind", "-d", database, "-At", "-c", query,
                    capture_output=True, text=True)
        result[table] = reply.stdout.strip()
    return result


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    BACKUPS.mkdir(parents=True, exist_ok=True)
    path = BACKUPS / f"aquamind_{stamp}.dump"
    with path.open("xb") as handle:
        run("pg_dump", "-U", "aquamind", "-d", "aquamind", "-Fc", stdout=handle)
    temporary = f"restore_check_{stamp.lower()}"
    run("createdb", "-U", "aquamind", "-T", "template0", temporary)
    try:
        with path.open("rb") as handle:
            run("pg_restore", "-U", "aquamind", "-d", temporary, "--exit-on-error", stdin=handle)
        before, after = fingerprint("aquamind"), fingerprint(temporary)
    finally:
        run("dropdb", "-U", "aquamind", temporary)  # only the database created above
    for table in TABLES:
        print(table, "rows", after[table].split("|")[0], "OK" if before[table] == after[table]
              else "DIFFERENT")
    print(f"backup: {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")
    return 0 if before == after else 1


if __name__ == "__main__":
    sys.exit(main())
