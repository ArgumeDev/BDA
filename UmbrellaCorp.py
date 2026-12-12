import streamlit as st
import pandas as pd
import psycopg2

#Conexion a PostgreSQL
conexion = psycopg2.connect(
    host="localhost",
    port="5432",
    database="apocalypse",
    user="postgres",
    password="1234",
    options="-c search_path=apocalypse,public"
)

usuario = []

if "nuevo_movimiento" not in st.session_state:
    st.session_state.nuevo_movimiento = False

# Funcion para consultar datos, R
def consultar(sql, parametros=None,commit=False):
    cursor = conexion.cursor()
    try:
        cursor.execute(sql, parametros)
        datos = cursor.fetchall()   
        if commit:
            conexion.commit()
        return datos
    except Exception:
        conexion.rollback()
        raise
        
    finally:
        cursor.close()

def Cud(sqlsen, parametros=None, commit=True):
    cursor = conexion.cursor()
    try:
        cursor.execute(sqlsen, parametros)

        if commit:
            conexion.commit()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()

def ejecutar(sql, parametros, mensaje):
    try:
        Cud(sql, parametros)
        st.success(mensaje)
    except Exception as e:
        st.error(f"Error: {e}")


# Configuracion de la pagina
st.set_page_config(
    page_title="APOCALYPSE",
    layout="wide",
    initial_sidebar_state="expanded"
)
# INICIO
opcion="inicio"

def ventanaLogin():
    st.title("Acceso a APOCALYPSE")
    st.write("Ingresa tu usuario y tu contraseña")
    nombre = st.text_input("usuario:")
    contraseña = st.text_input("contraseña", type="password")
    if st.button("Entrar"):
        if (contraseña !="" and nombre != ""):  
            usuario=consultar("""select * from usuario u join habitante h on h.UsuarioId = u.IdUsuario where u.nombreusuario = %s and contraseña=%s and u.activo = true""",(nombre,contraseña))

            if usuario:
                st.session_state.idusuario = usuario[0][0]
                st.session_state.nombre = nombre
                st.session_state.rol = usuario[0][3]
                st.session_state.IdHabitante = usuario[0][6] 
                st.session_state.refugioId = usuario[0][7] 
                st.rerun()

            else:
                st.error("Usuario no encontrado")
        else:
            st.error("por favor, llene todos los campos")
    st.stop()

def ventanaNuevoMovimiento():
    st.title("Nuevo Movimiento")

    datosref = consultar("""
        SELECT IdRefugio, nombreRefugio
        FROM refugio
        WHERE estado = 'Activo'
        ORDER BY IdRefugio
    """)

    if not datosref:
        st.warning("No hay refugios activos.")
        return
    
    refugio = st.selectbox(
                "Seleccione el refugio:",
                datosref,
                format_func=lambda x: x[1]
            )

    datosrec = consultar("""
        SELECT i.IdInventario, r.NombreRecurso
        FROM inventario i
        JOIN recurso r ON r.IdRecurso = i.RecursoId
        WHERE i.RefugioId = %s
        ORDER BY r.NombreRecurso
    """, (refugio[0],))

    if not datosrec:
        st.warning("Este refugio no tiene recursos registrados.")
        return
    
    recurso = st.selectbox(
        "Selecciona el recurso:",
        datosrec,
        format_func=lambda x: x[1]
    )

    movimiento = st.selectbox(
        "Selecciona el tipo de movimiento:",
        ["Entrada", "Salida"]
    )

    cantidad = st.number_input(
        "Ingrese la cantidad:",
        min_value=1,
        step=1,
        value=1
    )
    motivo = st.text_input("Ingrese el motivo:")

    if st.button("Registrar movimiento"):
        if cantidad <= 0 or motivo.strip() == "":
            st.error("Ingrese una cantidad y un motivo.")
            
        else:
            cursor = conexion.cursor()
            try:
                # Consultar existencia actual
                existencia = int(consultar("""
                    SELECT cantidad
                    FROM inventario
                    WHERE IdInventario = %s
                """, 
                (recurso[0],))[0][0])
                
                cantidad = int(cantidad)

                
                if movimiento == "Salida" and cantidad > existencia:
                    conexion.rollback()
                    st.error("No hay suficientes existencias.")
                else:
                    # Calcular nueva existencia
                    if movimiento == "Entrada":
                        nueva_cantidad = existencia + cantidad
                    else:
                        nueva_cantidad = existencia - cantidad
                    # Actualizar inventario
                    Cud("""
                        UPDATE inventario
                        SET cantidad = %s,
                            UltimaActu = CURRENT_TIMESTAMP
                        WHERE IdInventario = %s
                    """, (nueva_cantidad, recurso[0]), commit=False)

                    # Registrar movimiento y confirmar
                    Cud("""INSERT INTO MovInventario
                        (InventarioId, UsuarioId, tipo, cantidad, motivo)
                        VALUES (%s, %s, %s, %s, %s)""",
                        ( recurso[0], st.session_state.idusuario, movimiento, cantidad, motivo))
                    st.success("Movimiento registrado correctamente.")
                    st.session_state.nuevo_movimiento = False
                    st.rerun()
            except Exception as e:
                conexion.rollback()
                st.error(f"Error al registrar movimiento: {e}")

            finally:
                cursor.close()

def ventanaInventarioGestor():
    st.title("Inventario")

    if not st.session_state.refugioId:
        st.warning("No hay refugios activos.")
        return
    
    inventario = consultar("""
        SELECT
        i.IdInventario,
        r.nombreRefugio,
        re.NombreRecurso,
        i.cantidad,
        i.cantidadMin,
        re.unidad_medida,
        i.UltimaActu
    FROM inventario i
    JOIN refugio r
        ON r.IdRefugio = i.RefugioId
    JOIN recurso re
        ON re.IdRecurso = i.RecursoId
        WHERE i.RefugioId = %s
        ORDER BY re.NombreRecurso
    """,  (st.session_state.refugioId,))

    if not inventario:
        st.warning("Este refugio no tiene recursos registrados.")
        return
    
    df = pd.DataFrame(
                inventario,
                columns=[
                    "ID",
                    "Refugio",
                    "Recurso",
                    "Cantidad disponible",
                    "Cantidad minima",
                    "Unidad",
                    "Ultima actualizacion"
                ]
            )
    
    st.dataframe(df, use_container_width=True)

    st.markdown("---")

    st.subheader("Recursos por debajo del minimo")

    datos = consultar("""
        SELECT
            r.nombreRefugio,
            re.NombreRecurso,
            i.cantidad,
            i.cantidadMin,
            re.unidad_medida
        FROM inventario i
        JOIN refugio r
            ON r.IdRefugio = i.RefugioId
        JOIN recurso re
            ON re.IdRecurso = i.RecursoId
        WHERE i.cantidad <= i.cantidadMin and i.RefugioId = %s
    """, (st.session_state.refugioId,))

    df = pd.DataFrame(
        datos,
        columns=[
            "Refugio",
            "Recurso",
            "Cantidad",
            "Cantidad minima",
            "Unidad"
        ]
    )
    st.dataframe(df, use_container_width=True)

def ventanaNuevoInventario():
    st.header("Nuevo recurso en inventario")

    if st.session_state.rol == "Administrador":
        datosref = consultar("""
            SELECT IdRefugio, nombreRefugio
            FROM refugio
            WHERE estado = 'Activo'
            ORDER BY IdRefugio
        """)
        if not datosref:
            st.warning("No hay refugios activos.")
            return
        refugio = st.selectbox(
            "Seleccione el refugio:",
            datosref,
            format_func=lambda x: x[1]
        )
        refugioId = refugio[0]
    else:
        refugioId = st.session_state.refugioId

    datosrec = consultar("""
        SELECT IdRecurso, NombreRecurso
        FROM recurso
        WHERE IdRecurso NOT IN (
            SELECT RecursoId FROM inventario WHERE RefugioId = %s
        )
        ORDER BY NombreRecurso
    """, (refugioId,))

    if not datosrec:
        st.warning("Todos los recursos ya estan en el inventario.")
        return

    recurso = st.selectbox(
        "Selecciona el recurso:",
        datosrec,
        format_func=lambda x: x[1]
    )
    cantidad = st.number_input("Cantidad inicial:", min_value=0, step=1, value=0)
    minimo = st.number_input("Cantidad minima:", min_value=0, step=1, value=0)

    if st.button("Agregar al inventario"):
        ejecutar("""
            INSERT INTO inventario (RefugioId, RecursoId, cantidad, cantidadMin)
            VALUES (%s, %s, %s, %s)
        """, (refugioId, recurso[0], int(cantidad), int(minimo)),
        "Recurso agregado al inventario.")

def ventanaEditarInventario(refugioId=None, eliminar=False):
    st.subheader("Modificar inventario")

    sql = """
        SELECT i.IdInventario, r.nombreRefugio || ' - ' || re.NombreRecurso
        FROM inventario i
        JOIN refugio r ON r.IdRefugio = i.RefugioId
        JOIN recurso re ON re.IdRecurso = i.RecursoId
    """
    parametros = None
    if refugioId:
        sql += " WHERE i.RefugioId = %s"
        parametros = (refugioId,)
    sql += " ORDER BY 2"
    filas = consultar(sql, parametros)

    if not filas:
        return

    fila = st.selectbox(
        "Selecciona el registro:",
        filas,
        format_func=lambda x: x[1],
        key="editar_inventario"
    )
    minimo = st.number_input("Nueva cantidad minima:", min_value=0, step=1, value=0)

    if st.button("Actualizar cantidad minima"):
        ejecutar("""
            UPDATE inventario SET cantidadMin = %s, UltimaActu = CURRENT_TIMESTAMP
            WHERE IdInventario = %s
        """, (int(minimo), fila[0]), "Cantidad minima actualizada.")

    if eliminar:
        if st.button("Eliminar del inventario"):
            ejecutar("DELETE FROM inventario WHERE IdInventario = %s",
                     (fila[0],), "Registro eliminado.")

def ventanaNuevoUsuario():
    st.header("Nuevo usuario")

    if st.session_state.rol == "Administrador":
        datosref = consultar("""
            SELECT IdRefugio, nombreRefugio
            FROM refugio
            WHERE estado = 'Activo'
            ORDER BY IdRefugio
        """)
        if not datosref:
            st.warning("No hay refugios activos.")
            return
        refugio = st.selectbox(
            "Seleccione el refugio:",
            datosref,
            format_func=lambda x: x[1]
        )
        refugioId = refugio[0]
        roles = ["Administrador", "Gestor", "Usuario"]
    else:
        refugioId = st.session_state.refugioId
        roles = ["Gestor", "Usuario"]

    nombreUsuario = st.text_input("Nombre de usuario:")
    clave = st.text_input("Contraseña:", type="password")
    rol = st.selectbox("Rol:", roles)
    nombre = st.text_input("Nombre:")
    appat = st.text_input("Apellido paterno:")
    apmat = st.text_input("Apellido materno:")
    edad = st.number_input("Edad:", min_value=0, max_value=120, step=1, value=18)
    ocupacion = st.text_input("Ocupacion:")

    if st.button("Crear usuario"):
        if "" in (nombreUsuario.strip(), clave.strip(), nombre.strip(), appat.strip()):
            st.error("Llene los campos obligatorios.")
            return
        cursor = conexion.cursor()
        try:
            cursor.execute("""
                INSERT INTO usuario (NombreUsuario, contraseña, rol, activo)
                VALUES (%s, %s, %s, true) RETURNING IdUsuario
            """, (nombreUsuario, clave, rol))
            idNuevo = cursor.fetchone()[0]
            cursor.execute("""
                INSERT INTO habitante (nombreHabitante, RefugioId, UsuarioId, edad, ocupacion)
                VALUES (ROW(%s, %s, %s), %s, %s, %s, %s)
            """, (nombre, appat, apmat, refugioId, idNuevo, int(edad), ocupacion))
            conexion.commit()
            st.success("Usuario creado correctamente.")
        except Exception as e:
            conexion.rollback()
            st.error(f"Error al crear usuario: {e}")
        finally:
            cursor.close()

def ventanaNuevoRefugio():
    st.header("Nuevo refugio")
    nombre = st.text_input("Nombre del refugio:")
    descripcion = st.text_input("Descripcion:")
    ubicacion = st.text_input("Ubicacion:")
    capacidad = st.number_input("Capacidad:", min_value=1, step=1, value=10)

    if st.button("Crear refugio"):
        if nombre.strip() == "" or ubicacion.strip() == "":
            st.error("Ingrese el nombre y la ubicacion.")
            return
        ejecutar("""
            INSERT INTO refugio (nombreRefugio, descripcion, ubicacion, capacidad)
            VALUES (%s, %s, %s, %s)
        """, (nombre, descripcion, ubicacion, int(capacidad)),
        "Refugio creado correctamente.")

def ventanaNuevoRecurso():
    st.header("Nuevo recurso")
    nombre = st.text_input("Nombre del recurso:")
    categoria = st.text_input("Categoria:")
    unidad = st.text_input("Unidad de medida:")
    esencial = st.checkbox("Consumo esencial")
    descripcion = st.text_input("Descripcion:")

    if st.button("Crear recurso"):
        if nombre.strip() == "" or unidad.strip() == "" or categoria.strip() == "":
            st.error("Ingrese el nombre, la categoria y la unidad de medida.")
            return
        ejecutar("""
            INSERT INTO recurso (NombreRecurso, categoria, unidad_medida, consumo_esencial, descripcion)
            VALUES (%s, %s, %s, %s, %s)
        """, (nombre, categoria, unidad, esencial, descripcion),
        "Recurso creado correctamente.")

def ventanaCambiarEstadoUsuario():
    st.subheader("Activar o desactivar usuario")
    filas = consultar("""
        SELECT IdUsuario, NombreUsuario || ' (' || rol || ')'
        FROM usuario
        WHERE IdUsuario <> %s
        ORDER BY NombreUsuario
    """, (st.session_state.idusuario,))

    if not filas:
        return

    fila = st.selectbox(
        "Selecciona el usuario:",
        filas,
        format_func=lambda x: x[1]
    )
    if st.button("Cambiar estado"):
        ejecutar("UPDATE usuario SET activo = NOT activo WHERE IdUsuario = %s",
                 (fila[0],), "Estado actualizado.")


if "nombre" not in st.session_state:
    ventanaLogin()
 

if "nombre" in st.session_state:
    st.write("Página principal")
    st.write("Hola!, ", st.session_state.nombre)
    st.write("Nivel de seguridad:", st.session_state.rol)
    st.write("Id Habitante:", st.session_state.IdHabitante)
    st.write("Id Habitante:", st.session_state.refugioId)


st.subheader("")

# Titulo principal
st.title("APOCALYPSE")
st.subheader("Sistema de gestion de supervivencia y refugios")

st.markdown("---")



if opcion == "Inicio":
    st.header("Panel principal")
    st.write("Bienvenido al sistema APOCALYPSE.")


# Menu lateral
st.sidebar.title("Menu principal")
if st.session_state.rol == "Administrador":
    opcion = st.sidebar.selectbox(
        "Selecciona una seccion:",
        [
            "Inicio",
            "Usuarios",
            "Refugios",
            "Habitantes",
            "Recursos",
            "Inventario",
            "Movimientos",
            "Nuevo usuario",
            "Nuevo refugio",
            "Nuevo recurso",
            "Nuevo inventario"
        ]
    )



    # Metricas generales
    col1, col2, col3 = st.columns(3)

    refugios = consultar("SELECT COUNT(*) FROM refugio")[0][0]
    habitantes = consultar("SELECT COUNT(*) FROM habitante")[0][0]
    recursos = consultar("SELECT COUNT(*) FROM recurso")[0][0]

    col1.metric("Refugios registrados", refugios)
    col2.metric("Habitantes registrados", habitantes)
    col3.metric("Tipos de recursos", recursos)

    st.markdown("---")

    st.subheader("Estado de los refugios")

    datos = consultar("""
        SELECT estado, COUNT(*)
        FROM refugio
        GROUP BY estado
    """)

    df = pd.DataFrame(
        datos,
        columns=["Estado", "Cantidad"]
    )

    st.bar_chart(df, x="Estado", y="Cantidad")


# USUARIOS
    if opcion == "Usuarios":

        st.header("Usuarios del sistema")

        datos = consultar("""
            SELECT
                IdUsuario,
                NombreUsuario,
                rol,
                activo,
                FechaCreacion
            FROM usuario
        """)

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Nombre de usuario",
                "Rol",
                "Activo",
                "Fecha de creacion"
            ]
        )

        st.dataframe(df, use_container_width=True)

        st.markdown("---")
        ventanaCambiarEstadoUsuario()


    #REFUGIOS
    elif opcion == "Refugios":
        st.header("Gestion de refugios")

        datos = consultar("""
            SELECT
                IdRefugio,
                nombreRefugio,
                descripcion,
                ubicacion,
                capacidad,
                estado,
                fecha_fundacion
            FROM refugio
        """)

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Nombre",
                "Descripcion",
                "Ubicacion",
                "Capacidad",
                "Estado",
                "Fecha de fundacion"
            ]
        )

        st.dataframe(df, use_container_width=True)


    # HABITANTES
    elif opcion == "Habitantes":

        st.header("Habitantes registrados")

        datos = consultar("""
            SELECT
                h.IdHabitante,
                (h.nombreHabitante).nombre,
                (h.nombreHabitante).appat,
                (h.nombreHabitante).apmat,
                r.nombreRefugio,
                h.edad,
                h.ocupacion,
                h.estado,
                h.fecha_ingreso
            FROM habitante h
            JOIN refugio r
                ON r.IdRefugio = h.RefugioId
        """)

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Nombre",
                "Apellido paterno",
                "Apellido materno",
                "Refugio",
                "Edad",
                "Ocupacion",
                "Estado",
                "Fecha de ingreso"
            ]
        )

        st.dataframe(df, use_container_width=True)


    #RECURSOS
    elif opcion == "Recursos":
        st.header("Catalogo de recursos")

        datos = consultar("""
            SELECT
                IdRecurso,
                NombreRecurso,
                categoria,
                unidad_medida,
                consumo_esencial,
                descripcion
            FROM recurso
        """)

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Recurso",
                "Categoria",
                "Unidad de medida",
                "Consumo esencial",
                "Descripcion"
            ]
        )

        st.dataframe(df, use_container_width=True)


    # INVENTARIO
    elif opcion == "Inventario":
        st.header("Inventario de refugios")

        datos = consultar("""
            SELECT
                i.IdInventario,
                r.nombreRefugio,
                re.NombreRecurso,
                i.cantidad,
                i.cantidadMin,
                re.unidad_medida,
                i.UltimaActu
            FROM inventario i
            JOIN refugio r
                ON r.IdRefugio = i.RefugioId
            JOIN recurso re
                ON re.IdRecurso = i.RecursoId
        """)

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Refugio",
                "Recurso",
                "Cantidad disponible",
                "Cantidad minima",
                "Unidad",
                "Ultima actualizacion"
            ]
        )

        st.dataframe(df, use_container_width=True)

        st.markdown("---")

        st.subheader("Recursos por debajo del minimo")

        datos = consultar("""
            SELECT
                r.nombreRefugio,
                re.NombreRecurso,
                i.cantidad,
                i.cantidadMin,
                re.unidad_medida
            FROM inventario i
            JOIN refugio r
                ON r.IdRefugio = i.RefugioId
            JOIN recurso re
                ON re.IdRecurso = i.RecursoId
            WHERE i.cantidad <= i.cantidadMin
        """)

        df = pd.DataFrame(
            datos,
            columns=[
                "Refugio",
                "Recurso",
                "Cantidad",
                "Cantidad minima",
                "Unidad"
            ]
        )

        st.dataframe(df, use_container_width=True)

        st.markdown("---")
        ventanaEditarInventario(eliminar=True)


    # MOVIMIENTOS
    elif opcion == "Movimientos":

        st.header("Movimientos de inventario")

        if st.session_state.nuevo_movimiento:

            ventanaNuevoMovimiento()

            if st.button("Volver a movimientos"):
                st.session_state.nuevo_movimiento = False
                st.rerun()

        else:
            if st.button("Crear Nuevo Movimiento"):
                st.session_state.nuevo_movimiento = True
                st.rerun()

            datos = consultar("""
                SELECT
                    m.IdMovimiento,
                    r.nombreRefugio,
                    re.NombreRecurso,
                    u.NombreUsuario,
                    m.tipo,
                    m.cantidad,
                    m.motivo,
                    m.fecha
                FROM MovInventario m
                JOIN inventario i
                    ON i.IdInventario = m.InventarioId
                JOIN refugio r
                    ON r.IdRefugio = i.RefugioId
                JOIN recurso re
                    ON re.IdRecurso = i.RecursoId
                LEFT JOIN usuario u
                    ON u.IdUsuario = m.UsuarioId
                ORDER BY m.fecha DESC
            """)

            df = pd.DataFrame(
                datos,
                columns=[
                    "ID",
                    "Refugio",
                    "Recurso",
                    "Usuario",
                    "Tipo de movimiento",
                    "Cantidad",
                    "Motivo",
                    "Fecha"
                ]
            )

            st.dataframe(df, use_container_width=True)

    elif opcion == "Nuevo usuario":
        ventanaNuevoUsuario()

    elif opcion == "Nuevo refugio":
        ventanaNuevoRefugio()

    elif opcion == "Nuevo recurso":
        ventanaNuevoRecurso()

    elif opcion == "Nuevo inventario":
        ventanaNuevoInventario()

if st.session_state.rol == "Gestor":
    opcion = st.sidebar.selectbox(
        "Selecciona una seccion:",
        [
            "Inicio",
            "Usuarios",
            "Habitantes",
            "Inventario",
            "Movimientos",
            "Nuevo usuario",
            "Nuevo inventario"
        ]
    )



    # Metricas generales
    col1, col2, col3 = st.columns(3)

    refugios = consultar("SELECT COUNT(*) FROM refugio")[0][0]
    habitantes = consultar("SELECT COUNT(*) FROM habitante")[0][0]
    recursos = consultar("SELECT COUNT(*) FROM recurso")[0][0]

    col1.metric("Refugios registrados", refugios)
    col2.metric("Habitantes registrados", habitantes)
    col3.metric("Tipos de recursos", recursos)

    st.markdown("---")

    st.subheader("Estado de los refugios")

    datos = consultar("""
        SELECT estado, COUNT(*)
        FROM refugio
        GROUP BY estado
    """)

    df = pd.DataFrame(
        datos,
        columns=["Estado", "Cantidad"]
    )

    st.bar_chart(df, x="Estado", y="Cantidad")


# USUARIOS
    if opcion == "Usuarios":

        st.header("Usuarios del sistema")

        datos = consultar("""
            SELECT
                IdUsuario,
                NombreUsuario,
                rol,
                activo,
                FechaCreacion
            FROM usuario u
            join habitante h on h.UsuarioId=u.IdUsuario
            WHERE h.RefugioId = %s and u.rol IN ('Gestor', 'Usuario')
        """,(st.session_state.refugioId,))

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Nombre de usuario",
                "Rol",
                "Activo",
                "Fecha de creacion"
            ]
        )

        st.dataframe(df, use_container_width=True)

    # HABITANTES
    elif opcion == "Habitantes":

        st.header("Habitantes registrados")

        datos = consultar("""
            SELECT
                h.IdHabitante,
                (h.nombreHabitante).nombre,
                (h.nombreHabitante).appat,
                (h.nombreHabitante).apmat,
                r.nombreRefugio,
                h.edad,
                h.ocupacion,
                h.estado,
                h.fecha_ingreso
            FROM habitante h
            JOIN refugio r
                ON r.IdRefugio = h.RefugioId
            WHERE h.RefugioId = %s
        """, (st.session_state.refugioId,))

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Nombre",
                "Apellido paterno",
                "Apellido materno",
                "Refugio",
                "Edad",
                "Ocupacion",
                "Estado",
                "Fecha de ingreso"
            ]
        )

        st.dataframe(df, use_container_width=True)

    # INVENTARIO
    elif opcion == "Inventario":
        st.header("Inventario de refugios")

        datos = consultar("""
        SELECT
        i.IdInventario,
        re.NombreRecurso,
        i.cantidad,
        i.cantidadMin,
        re.unidad_medida,
        i.UltimaActu
    FROM inventario i
    JOIN refugio r
        ON r.IdRefugio = i.RefugioId
    JOIN recurso re
        ON re.IdRecurso = i.RecursoId
        WHERE i.RefugioId = %s
        ORDER BY re.NombreRecurso
    """,  (st.session_state.refugioId,))

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Recurso",
                "Cantidad disponible",
                "Cantidad minima",
                "Unidad",
                "Ultima actualizacion"
            ]
        )

        st.dataframe(df, use_container_width=True)

        st.markdown("---")

        st.subheader("Recursos por debajo del minimo")

        datos = consultar("""
            SELECT
                r.nombreRefugio,
                re.NombreRecurso,
                i.cantidad,
                i.cantidadMin,
                re.unidad_medida
            FROM inventario i
            JOIN refugio r
                ON r.IdRefugio = i.RefugioId
            JOIN recurso re
                ON re.IdRecurso = i.RecursoId
            WHERE i.cantidad <= i.cantidadMin and i.RefugioId = %s
        """, (st.session_state.refugioId,))

        df = pd.DataFrame(
            datos,
            columns=[
                "Refugio",
                "Recurso",
                "Cantidad",
                "Cantidad minima",
                "Unidad"
            ]
        )

        st.dataframe(df, use_container_width=True)

        st.markdown("---")
        ventanaEditarInventario(refugioId=st.session_state.refugioId)


    # MOVIMIENTOS
    elif opcion == "Movimientos":

        st.header("Movimientos de inventario")

        if st.session_state.nuevo_movimiento:

            ventanaNuevoMovimiento()

            if st.button("Volver a movimientos"):
                st.session_state.nuevo_movimiento = False
                st.rerun()

        else:
            if st.button("Crear Nuevo Movimiento"):
                st.session_state.nuevo_movimiento = True
                st.rerun()

            datos = consultar("""
                SELECT
                    m.IdMovimiento,
                    re.NombreRecurso,
                    u.NombreUsuario,
                    m.tipo,
                    m.cantidad,
                    m.motivo,
                    m.fecha
                FROM MovInventario m
                JOIN inventario i
                    ON i.IdInventario = m.InventarioId
                JOIN refugio r
                    ON r.IdRefugio = i.RefugioId
                JOIN recurso re
                    ON re.IdRecurso = i.RecursoId
                LEFT JOIN usuario u
                    ON u.IdUsuario = m.UsuarioId
                WHERE i.RefugioId = %s
                ORDER BY m.fecha DESC
            """, (st.session_state.refugioId,))

            df = pd.DataFrame(
                datos,
                columns=[
                    "ID",
                    "Recurso",
                    "Usuario",
                    "Tipo de movimiento",
                    "Cantidad",
                    "Motivo",
                    "Fecha"
                ]
            )

            st.dataframe(df, use_container_width=True)

    elif opcion == "Nuevo usuario":
        ventanaNuevoUsuario()

    elif opcion == "Nuevo inventario":
        ventanaNuevoInventario()

if st.session_state.rol == "Usuario":
    opcion = st.sidebar.selectbox(
        "Selecciona una seccion:",
        [
            "Mi informacion",
            "Nuevo inventario"
        ]
    )

    if opcion == "Mi informacion":
        st.header("Mi informacion")

        datos = consultar("""
            SELECT
                u.IdUsuario,
                u.NombreUsuario,
                u.rol,
                u.FechaCreacion,
                (h.nombreHabitante).nombre,
                (h.nombreHabitante).appat,
                (h.nombreHabitante).apmat,
                r.nombreRefugio,
                h.edad,
                h.ocupacion,
                h.estado,
                h.fecha_ingreso
            FROM usuario u
            JOIN habitante h
                ON h.UsuarioId = u.IdUsuario
            JOIN refugio r
                ON r.IdRefugio = h.RefugioId
            WHERE u.IdUsuario = %s
        """, (st.session_state.idusuario,))

        df = pd.DataFrame(
            datos,
            columns=[
                "ID",
                "Usuario",
                "Rol",
                "Fecha de creacion",
                "Nombre",
                "Apellido paterno",
                "Apellido materno",
                "Refugio",
                "Edad",
                "Ocupacion",
                "Estado",
                "Fecha de ingreso"
            ]
        )

        st.dataframe(df, use_container_width=True)

    elif opcion == "Nuevo inventario":
        ventanaNuevoInventario()


# Pie de pagina
st.markdown("---")
st.caption("APOCALYPSE | Sistema de gestion de supervivencia")