import pyodbc

server = "sqlsvrccazint01.database.windows.net"
database = "MLCCSMADATA"
username = "SMA_rd_GPConsultores@sqlsvrccazint01"
password = "czp5es?G_Y"
port = 1433

connection_string = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={server},{port};"
    f"DATABASE={database};"
    f"UID={username};"
    f"PWD={password};"
    "Encrypt=yes;"
    "TrustServerCertificate=no;"
    "Connection Timeout=5;"
)

try:
    print("Intentando conectar...")
    conn = pyodbc.connect(connection_string)
    print("✅ CONEXIÓN EXITOSA a SQL Server Azure!")
    
    cursor = conn.cursor()
    cursor.execute("SELECT @@VERSION as version;")
    row = cursor.fetchone()
    print("\nVersión del servidor SQL:")
    print(row.version)

    conn.close()

except Exception as e:
    print("❌ ERROR AL CONECTAR:")
    print(str(e))
