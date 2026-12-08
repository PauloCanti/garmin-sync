"""
Garmin Cloud Sync - adaptado para GitHub Actions.
Uso: python garmin_cloud_sync.py [--days N]
"""

import subprocess
import sys
import sqlite3
import argparse
from datetime import datetime, timedelta


def sync(days: int, db_path: str = "garmin_data.db") -> None:
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    print(f"📅 Sincronizando {start_str} → {end_str}  ({days} días)")
    print(f"📦 Base de datos: {db_path}")
    print()

    cmd = [
        sys.executable, "-m", "garmin_health_data.cli", "extract",
        "--start-date", start_str,
        "--end-date", end_str,
        "--db-path", db_path,
    ]

    result = subprocess.run(cmd, check=True)

    # Resumen de actividades
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT start_ts, activity_type_key FROM activity "
            "ORDER BY start_ts DESC LIMIT 10"
        )
        rows = cursor.fetchall()
        conn.close()

        print("\n✅ Últimas actividades sincronizadas:")
        for ts, atype in rows:
            print(f"   {ts}  {atype}")
    except Exception as e:
        print(f"⚠️  No se pudo leer el resumen: {e}")


def main():
    parser = argparse.ArgumentParser(description="Garmin Cloud Sync")
    parser.add_argument(
        "--days", type=int, default=14,
        help="Días hacia atrás a sincronizar (default: 14)"
    )
    parser.add_argument(
        "--db-path", default="garmin_data.db",
        help="Ruta del archivo SQLite (default: garmin_data.db)"
    )
    args = parser.parse_args()
    sync(args.days, args.db_path)


if __name__ == "__main__":
    main()
