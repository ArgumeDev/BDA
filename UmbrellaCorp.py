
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

# Funcion para consultar datos, R
def consultar(sql, parametros=None):
    cursor = conexion.cursor()
    try:
        cursor.execute(sql, parametros)
        datos = cursor.fetchall()   
        return datos
    finally:
        cursor.close()

def Cud(sqlsen,parametros=None):#el CUD
    cursor=conexion.cursor()
    try: 
        cursor.execute(sqlsen, parametros) 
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

def ventana():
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
                st.session_state.rol = usuario[0][2]
                st.rerun()

            else:
                st.error("Usuario no encontrado")
        else:
            st.error("por favor, llene todos los campos")
    st.stop()
    
if "nombre" not in st.session_state:
    ventana()
 

if "nombre" in st.session_state:
    st.write("Página principal")
    st.write("Hola!, ", st.session_state.nombre)
    st.write("Nivel de seguridad:", st.session_state.rol)


st.subheader("")

# Titulo principal
st.title("APOCALYPSE")
st.subheader("Sistema de gestion de supervivencia y refugios")

st.markdown("---")


# Menu lateral
st.sidebar.title("Menu principal")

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


# INICIO
if opcion == "Inicio":

    st.header("Panel principal")
    st.write("Bienvenido al sistema APOCALYPSE.")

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
elif opcion == "Usuarios":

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
