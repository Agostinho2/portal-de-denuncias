import sqlite3
from contextlib import contextmanager
from datetime import datetime
from typing import List, Optional, Tuple, Dict, Any

DEFAULT_DB_PATH = "denuncias.db"

@contextmanager
def connect(db_path: str = DEFAULT_DB_PATH):
    con = sqlite3.connect(db_path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()

def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS denuncias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo TEXT NOT NULL,
            data_hora TEXT NOT NULL,
            descricao TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('pendente','aprovada','rejeitada')),
            criado_em TEXT NOT NULL
        )
        """)
        con.execute("CREATE INDEX IF NOT EXISTS idx_status ON denuncias(status)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_tipo ON denuncias(tipo)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_data_hora ON denuncias(data_hora)")

def add_denuncia(record: Dict[str, Any], db_path: str = DEFAULT_DB_PATH) -> int:
    with connect(db_path) as con:
        cur = con.execute("""
            INSERT INTO denuncias (tipo, data_hora, descricao, latitude, longitude, status, criado_em)
            VALUES (?, ?, ?, ?, ?, 'pendente', ?)
        """, (
            record["tipo"],
            record["data_hora"],
            record["descricao"],
            float(record["latitude"]),
            float(record["longitude"]),
            datetime.utcnow().isoformat()
        ))
        return cur.lastrowid

def list_denuncias(status: Optional[str] = None, db_path: str = DEFAULT_DB_PATH):
    query = "SELECT * FROM denuncias"
    params: Tuple[Any, ...] = ()
    if status:
        query += " WHERE status = ?"
        params = (status,)
    query += " ORDER BY datetime(data_hora) DESC, id DESC"
    with connect(db_path) as con:
        rows = con.execute(query, params)
        return [dict(row) for row in rows]

def set_status(denuncia_id: int, status: str, db_path: str = DEFAULT_DB_PATH) -> None:
    with connect(db_path) as con:
        con.execute("UPDATE denuncias SET status = ? WHERE id = ?", (status, denuncia_id,))

def aprovar(denuncia_id: int, db_path: str = DEFAULT_DB_PATH) -> None:
    set_status(denuncia_id, "aprovada", db_path)

def rejeitar(denuncia_id: int, db_path: str = DEFAULT_DB_PATH) -> None:
    set_status(denuncia_id, "rejeitada", db_path)

def filter_aprovadas(tipo: Optional[str], dt_ini_iso: Optional[str], dt_fim_iso: Optional[str], db_path: str = DEFAULT_DB_PATH):
    clauses = ["status = 'aprovada'"]
    params = []
    if tipo and tipo != "Todos":
        clauses.append("tipo = ?")
        params.append(tipo)
    if dt_ini_iso:
        clauses.append("datetime(data_hora) >= datetime(?)")
        params.append(dt_ini_iso)
    if dt_fim_iso:
        clauses.append("datetime(data_hora) <= datetime(?)")
        params.append(dt_fim_iso)
    where = " WHERE " + " AND ".join(clauses)
    sql = f"SELECT * FROM denuncias {where} ORDER BY datetime(data_hora) DESC, id DESC"
    with connect(db_path) as con:
        rows = con.execute(sql, tuple(params))
        return [dict(row) for row in rows]
def excluir(denuncia_id: int, db_path: str = DEFAULT_DB_PATH) -> bool:
    with connect(db_path) as con:
        cur = con.execute("DELETE FROM denuncias WHERE id = ?", (denuncia_id,))
        return cur.rowcount > 0
    
