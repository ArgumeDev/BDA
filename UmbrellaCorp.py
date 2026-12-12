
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
    contraseña = st.text_input("contraseña")
    if st.button("Entrar"):
        if (contraseña !="" and nombre != ""):  
            usuario=consultar("""select * from usuario u where u.nombreusuario = %s and contraseña=%s""",(nombre,contraseña))

            if usuario:
                st.session_state.idusuario = usuario[0][0]
                st.session_state.nombre = nombre
                st.session_state.rol = usuario[0][3]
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


if "nombre" not in st.session_state:
    ventanaLogin()
 

if "nombre" in st.session_state:
    st.write("Página principal")
    st.write("Hola!, ", st.session_state.nombre)
    st.write("Nivel de seguridad:", st.session_state.rol)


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
            "Movimientos"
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


# Pie de pagina
st.markdown("---")
st.caption("APOCALYPSE | Sistema de gestion de supervivencia")
