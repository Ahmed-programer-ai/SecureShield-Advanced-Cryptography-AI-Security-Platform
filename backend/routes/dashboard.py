from flask import Blueprint, current_app
from backend.database.db import get_db


dashboard_bp = Blueprint("dashboard", __name__)


def count_operations(conn, operation=None):
    if operation:
        row = conn.execute(
            "SELECT COUNT(*) AS count FROM operations WHERE operation=?",
            (operation,),
        ).fetchone()
    else:
        row = conn.execute("SELECT COUNT(*) AS count FROM operations").fetchone()
    return row["count"]


@dashboard_bp.get("/stats")
def stats():
    with get_db(current_app.config["DATABASE"]) as db:
        encryptions = db.execute(
            "SELECT COUNT(*) AS count FROM operations WHERE operation='encrypt'"
        ).fetchone()["count"]
        decryptions = db.execute(
            "SELECT COUNT(*) AS count FROM operations WHERE operation='decrypt'"
        ).fetchone()["count"]
        hashings = db.execute(
            "SELECT COUNT(*) AS count FROM operations WHERE operation='hash'"
        ).fetchone()["count"]
        files_encrypted = db.execute(
            "SELECT COUNT(*) AS count FROM operations WHERE operation='file_encrypt'"
        ).fetchone()["count"]
        total_operations = db.execute(
            "SELECT COUNT(*) AS count FROM operations"
        ).fetchone()["count"]
        recent = [dict(row) for row in db.execute(
            "SELECT category,algorithm,operation,execution_time,created_at "
            "FROM operations ORDER BY id DESC LIMIT 8"
        )]
        most_used = [dict(row) for row in db.execute(
            "SELECT algorithm,COUNT(*) AS count FROM operations "
            "GROUP BY algorithm ORDER BY count DESC LIMIT 6"
        )]
        ai_scans = db.execute("SELECT COUNT(*) AS count FROM ai_scans").fetchone()["count"]

    return {
        "success": True,
        "stats": {
            "encryptions": encryptions,
            "decryptions": decryptions,
            "hashings": hashings,
            "security_scans": ai_scans,
            "files_encrypted": files_encrypted,
            "algorithms_available": 15,
            "total_operations": total_operations,
        },
        "recent": recent,
        "most_used": most_used,
        "ai": {"scans": ai_scans},
    }


@dashboard_bp.get("/history")
def history():
    with get_db(current_app.config["DATABASE"]) as db:
        rows = [dict(row) for row in db.execute(
            "SELECT id,category,algorithm,operation,success,execution_time,created_at "
            "FROM operations ORDER BY id DESC LIMIT 100"
        )]
    return {"success": True, "history": rows}
