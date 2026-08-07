"""Create or explicitly reset the local PCForge SQLite database."""

import argparse
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_FOLDER = Path(__file__).resolve().parent
DEFAULT_DATABASE = DATABASE_FOLDER / "test.db"
SCHEMA_FILE = DATABASE_FOLDER / "createscript.txt"

sys.path.insert(0, str(PROJECT_ROOT))
from interfaces.hashing import hash_password


def read_users(database_path):
    """Read users from either the lesson schema or the PCForge schema."""
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    table_exists = connection.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'users'"
    ).fetchone()

    if not table_exists:
        connection.close()
        return []

    columns = {
        row["name"] for row in connection.execute("PRAGMA table_info(users)")
    }
    users = []

    for row in connection.execute("SELECT * FROM users ORDER BY userid"):
        permission = row["permission"]
        if permission == "user":
            permission = "client"

        if "passwordhash" in columns:
            password_hash = row["passwordhash"]
        else:
            password_hash = hash_password(row["password"])

        status = row["status"] if "status" in columns else None
        users.append({
            "userid": row["userid"],
            "firstname": row["firstname"],
            "lastname": row["lastname"],
            "email": row["email"],
            "passwordhash": password_hash,
            "permission": permission,
            "status": status if status in ("active", "deactivated") else "active",
            "createdat": (
                row["createdat"] if "createdat" in columns
                else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ),
            "lastaccess": row["lastaccess"] if "lastaccess" in columns else None,
        })

    connection.close()
    return users


def create_backup(database_path):
    """Create a timestamped safety copy before replacing a database."""
    backup_folder = database_path.parent / "backups"
    backup_folder.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_path = backup_folder / f"{database_path.stem}-{timestamp}.db"
    shutil.copy2(database_path, backup_path)
    return backup_path


def create_database(database_path, reset=False, preserve_users=False):
    """Create the schema, optionally replacing an existing database."""
    database_path = database_path.resolve()
    existing_users = []

    if database_path.exists():
        if not reset:
            print(f"Database already exists: {database_path}")
            print("Use --reset to replace it explicitly.")
            return False

        if preserve_users:
            existing_users = read_users(database_path)

        backup_path = create_backup(database_path)
        print(f"Backup created: {backup_path}")
        database_path.unlink()

    database_path.parent.mkdir(parents=True, exist_ok=True)
    schema = SCHEMA_FILE.read_text(encoding="utf-8")
    connection = sqlite3.connect(database_path)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        connection.executescript(schema)
        for user in existing_users:
            connection.execute(
                """INSERT INTO users
                   (userid, firstname, lastname, email, passwordhash,
                    permission, status, createdat, lastaccess)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    user["userid"], user["firstname"], user["lastname"],
                    user["email"], user["passwordhash"], user["permission"],
                    user["status"], user["createdat"], user["lastaccess"],
                ),
            )
        connection.commit()
    except sqlite3.Error:
        connection.close()
        database_path.unlink(missing_ok=True)
        raise

    connection.close()
    print(f"PCForge database created: {database_path}")
    print(f"Users preserved: {len(existing_users)}")
    return True


def main():
    parser = argparse.ArgumentParser(description="Initialise the PCForge database")
    parser.add_argument("--database", type=Path, default=DEFAULT_DATABASE)
    parser.add_argument("--reset", action="store_true", help="replace an existing database")
    parser.add_argument(
        "--preserve-users",
        action="store_true",
        help="copy existing users into the replacement database",
    )
    arguments = parser.parse_args()

    if arguments.preserve_users and not arguments.reset:
        parser.error("--preserve-users requires --reset")

    success = create_database(
        arguments.database,
        reset=arguments.reset,
        preserve_users=arguments.preserve_users,
    )
    raise SystemExit(0 if success else 1)


if __name__ == "__main__":
    main()
