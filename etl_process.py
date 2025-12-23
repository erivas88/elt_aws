import pymysql
import pyodbc
import json
import os
from datetime import datetime
from zoneinfo import ZoneInfo

# =====================================================
# CONFIG MYSQL
# =====================================================
MYSQL_CONFIG = {
    "host": "db-monitoreo-caserones.cn24ekkaknsg.us-east-1.rds.amazonaws.com",
    "user": "admin",
    "password": "30cuY2[OAgAr",
    "port": 3306,
    "database": "monitoreo_online",
}

# =====================================================
# CONFIG SQL SERVER
# =====================================================
SQLSERVER_CONN_STR = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=sqlsvrccazint01.database.windows.net,1433;"
    "DATABASE=MLCCSMADATA;"
    "UID=SMA_rd_GPConsultores@sqlsvrccazint01;"
    "PWD=czp5es?G_Y;"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
    "Connection Timeout=5;"
)

# =====================================================
# HORA CHILE
# =====================================================
def now_chile():
    return datetime.now(ZoneInfo("America/Santiago"))

# =====================================================
# LOG SIMPLE
# =====================================================
def log(msg):
    print(f"[{now_chile():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)

# =====================================================
# MYSQL: estaciones activas
# =====================================================
def get_estaciones():
    log("Conectando a MySQL (estaciones activas)...")
    conn = pymysql.connect(
        **MYSQL_CONFIG,
        cursorclass=pymysql.cursors.DictCursor
    )

    with conn.cursor() as cursor:
        cursor.execute("""
            SELECT estacion, `timestamp`
            FROM ultimas_lecturas
            WHERE enable = 1
        """)
        data = cursor.fetchall()

    conn.close()
    log(f"Estaciones obtenidas: {len(data)}")
    return data

# =====================================================
# SQL SERVER: consulta ordenada
# =====================================================
def query_sqlserver(cursor, estacion, ts_desde):
    log(f"SQLServer → consultando {estacion}")

    query = """
        SELECT
            IDEstacion,
            TIMESTAMP,
            PH,
            Conductividad,
            Temperatura,
            Caudal,
            Nivel,
            VA
        FROM dbo.PozosSMA_GPConsultores
        WHERE IDEstacion = ?
          AND TIMESTAMP > ?
          AND TIMESTAMP <= ?
        ORDER BY TIMESTAMP ASC
    """

    cursor.execute(query, estacion, ts_desde, now_chile())
    rows = cursor.fetchall()

    log(f"SQLServer → {len(rows)} registros encontrados para {estacion}")

    if not rows:
        return []

    cols = [c[0] for c in cursor.description]
    return [dict(zip(cols, r)) for r in rows]

# =====================================================
# MYSQL: insertar usando SP
# =====================================================
def insertar_sp(conn, r):
    with conn.cursor() as cursor:
        cursor.callproc(
            "sp_insertar_datos_prueba",
            (
                r["IDEstacion"],
                r["TIMESTAMP"],
                r["PH"],
                r["Conductividad"],
                r["Temperatura"],
                r["Caudal"],
                r["Nivel"],
                r["VA"],
                None
            )
        )

# =====================================================
# GUARDAR JSON
# =====================================================
def guardar_json(data):
    if not data:
        log("JSON vacío, no se genera archivo")
        return

    filename = f"pozos_sma_{now_chile():%Y%m%d_%H%M%S}.json"
    path = os.path.join(os.getcwd(), filename)

    log("Generando archivo JSON...")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False, default=str)

    log(f"JSON guardado en: {path}")

# =====================================================
# MAIN
# =====================================================
def main():
    log("=== INICIO PROCESO ETL ===")

    estaciones = get_estaciones()
    if not estaciones:
        log("No hay estaciones para procesar. Fin.")
        return

    log("Conectando a SQL Server...")
    conn_sql = pyodbc.connect(SQLSERVER_CONN_STR)
    cursor_sql = conn_sql.cursor()
    log("Conexión SQL Server OK")

    log("Conectando a MySQL...")
    conn_mysql = pymysql.connect(
        **MYSQL_CONFIG,
        autocommit=False
    )
    log("Conexión MySQL OK")

    json_out = []
    total = 0

    try:
        for e in estaciones:
            estacion = e["estacion"]
            ts_desde = e["timestamp"]

            log(f"Procesando estación {estacion} | desde {ts_desde}")

            datos = query_sqlserver(cursor_sql, estacion, ts_desde)

            if not datos:
                log(f"{estacion} → sin datos nuevos")
                continue

            json_out.append({
                "estacion": estacion,
                "desde": ts_desde,
                "hasta": now_chile(),
                "registros": datos
            })

            contador_estacion = 0

            for r in datos:
                insertar_sp(conn_mysql, r)

                total += 1
                contador_estacion += 1

                # 🔥 COMMIT CADA 100 REGISTROS
                if total % 100 == 0:
                    conn_mysql.commit()
                    log(f"COMMIT parcial → {total} registros persistidos")

            log(f"FIN estación {estacion} → {contador_estacion} registros procesados")

        # Commit final por seguridad
        log("COMMIT final...")
        conn_mysql.commit()

        guardar_json(json_out)

        log(f"PROCESO FINALIZADO | Total registros procesados: {total}")

    except Exception as e:
        conn_mysql.rollback()
        log("ERROR CRÍTICO — ROLLBACK EJECUTADO")
        log(str(e))

    finally:
        conn_sql.close()
        conn_mysql.close()
        log("Conexiones cerradas")
        log("=== FIN ETL ===")

# =====================================================
# EJECUCIÓN
# =====================================================
if __name__ == "__main__":
    main()
