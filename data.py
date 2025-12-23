import pymysql

# Datos de conexión
HOST = "db-monitoreo-caserones.cn24ekkaknsg.us-east-1.rds.amazonaws.com"
USER = "admin"
PASSWORD = "30cuY2[OAgAr"
PORT = 3306
DATABASE = None   # Puedes poner el nombre de la BD si creaste una, por ejemplo "mlcc"

try:
    print("Intentando conectar...")

    connection = pymysql.connect(
        host=HOST,
        user=USER,
        password=PASSWORD,
        port=PORT,
        database=DATABASE,
        cursorclass=pymysql.cursors.DictCursor
    )

    print("✅ CONEXIÓN EXITOSA a MySQL RDS")

    with connection.cursor() as cursor:
        cursor.execute("SELECT NOW() AS fecha_hora;")
        result = cursor.fetchone()
        print("Fecha/hora del servidor:", result["fecha_hora"])

    connection.close()

except Exception as e:
    print("❌ ERROR AL CONECTAR:")
    print(e)
