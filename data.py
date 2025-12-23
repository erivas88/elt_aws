import pymysql

# ===============================
# DATOS DE CONEXIÓN
# ===============================
HOST = "db-monitoreo-caserones.cn24ekkaknsg.us-east-1.rds.amazonaws.com"
USER = "admin"
PASSWORD = "30cuY2[OAgAr"
PORT = 3306
DATABASE = "mlcc"   # 👈 coloca aquí el nombre real de la BD

try:
    print("🔌 Intentando conectar a MySQL RDS...")

    connection = pymysql.connect(
        host=HOST,
        user=USER,
        password=PASSWORD,
        port=PORT,
        database=DATABASE,
        cursorclass=pymysql.cursors.DictCursor,
        connect_timeout=10
    )

    print("✅ CONEXIÓN EXITOSA")

    query = """
        SELECT estacion, `timestamp`
        FROM ultimas_lecturas
        WHERE `enable` = '1';
    """

    with connection.cursor() as cursor:
        cursor.execute(query)
        rows = cursor.fetchall()

    connection.close()

    # ===============================
    # RESULTADOS
    # ===============================
    print(f"📊 Registros obtenidos: {len(rows)}\n")

    for row in rows:
        print(f"Estación: {row['estacion']} | Timestamp: {row['timestamp']}")

    # Si necesitas la lista como variable
    ultimas_lecturas = rows

except Exception as e:
    print("❌ ERROR AL CONECTAR O CONSULTAR")
    print(e)
