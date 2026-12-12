import psycopg2

try:
    conexion = psycopg2.connect(
        host="localhost",
            port="5432",
            database="apocalypse",
            user="postgres",
            password="1234"
    )

    print("si jalo")
    conexion.close()

    print("Conexión cerrada correctamente.")

except Exception as error:
    print("no jalo")
    print(error)