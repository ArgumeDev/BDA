#Importar librerías
import streamlit as st 
import pandas as pd
import numpy as np
import plotly.express as px
import psycopg2
from datetime import date
import random
from psycopg2 import pool

usuario = []

conexion = psycopg2.connect(
    host="localhost",
    port="5432",
    database="umbrella",
    user="postgres",
    password="1234"
)

pool_conexiones = pool.ThreadedConnectionPool(
    1,
    5,
    host="localhost",
    port="5432",
    database="umbrella",
    user="postgres",
    password="1234"
)

#sp
def RegistrarDespliegue(
    cientifico,
    bow,
    zona,
    codigo_escuadron,
    fecha,
    cantidad
):
    conexion_pool =pool_conexiones.getconn()
    cursor = None
    try:
        cursor = conexion_pool.cursor()
        cursor.execute("""
            CALL RegistrarDespliegue(%s, %s,%s, %s, %s,%s)""",
            (
                cientifico,
                bow,
                zona,
                codigo_escuadron,
                fecha,
                cantidad
            ))
        conexion_pool.commit()

    except Exception:
        conexion_pool.rollback()
        raise

    finally:
        if cursor !=None:
            cursor.close()
        pool_conexiones.putconn(conexion_pool)

#Funciones utilizadas por mi para realizar el CRUD de la bas ede datos
def consultar(sqlsen,parametros=None):#la R
    cursor=conexion.cursor()
    try:
        cursor.execute(sqlsen,parametros)
        datos=cursor.fetchall()
        return datos
    finally:
        cursor.close()

def Cud(sqlsen,parametros=None):#el CUD, ya que es capaz de hacerlas 
    cursor=conexion.cursor()
    try: 
        cursor.execute(sqlsen, parametros) 
        conexion.commit() 
    except Exception: 
        conexion.rollback() 
        raise

    finally:
        cursor.close()


#Configurar la página 
st.set_page_config(
    page_title = "UmbrellaCorp",
    layout = "wide",
    initial_sidebar_state = "expanded"
)

#login
def ventana():
    st.title("Acceso a Umbrella Corporation")
    st.write("Ingresa tu nombre y tu usuario")
    nombre = st.text_input("Nombre:")
    idcient = st.text_input("ID")
    if st.button("Entrar"):
        if (idcient !="" and nombre != ""):  
            usuario=consultar("""select * from cientifico c where CONCAT((c.nombre_cientifico).nombre,' ',(c.nombre_cientifico).appat, ' ',(c.nombre_cientifico).apmat, '') like %s and id_empleado=%s""",(nombre,idcient))

            if usuario:
                st.session_state.id_empleado = usuario[0][0]
                st.session_state.nombre = nombre
                st.session_state.sec_level = usuario[0][2]
                st.rerun()

            else:
                st.error("Científico no encontrado")
        else:
            st.error("por favor, llene todos los campos")
    st.stop()
    
if "nombre" not in st.session_state:
    ventana()
 

if "nombre" in st.session_state:
    st.write("Página principal")
    st.write("Hola!, ", st.session_state.nombre)
    st.write("Nivel de seguridad:", st.session_state.sec_level)


st.subheader("")

#Caso donde el usuario tiene un nivel de seguridad mayor, se muestran todas las columnas pertinentes
if st.session_state.sec_level>=8:
    datos=consultar("""select des.id_despliegue as IDdespliegue,CONCAT((c.nombre_cientifico).nombre,' ',(c.nombre_cientifico).appat, ' ',(c.nombre_cientifico).apmat, '') as NombreCientifico,des.codigo_lote_bow as CodigoBow,bow.nombre_clave as NombreClave, des.id_zona as IdZona, zb.nombre as zona,zb.est_cuarentena as Estado, des.codigo_escuadron as CodigoEscuadron, des.fecha_despliegue as FechaDespliegue, des.cantidad_especimenes as CantEspecimen,cp.nombrecepa
    from despliegue des 
    join bow on bow.cod_lote =des.codigo_lote_bow 
    join zona_brote zb on zb.id_geo=des.id_zona
    join cientifico c on c.id_empleado= des.id_cientifico
    join CepaViral cp on cp.id_cepaviral =bow.cepaviral_fk"""
    )

    df = pd.DataFrame(datos,columns=[
    "ID Despliegue",
    "Nombre Científico",
    "Código BOW",
    "Nombre Clave",
    "ID Zona",
    "Zona",
    "Estado",
    "Código Escuadrón",
    "Fecha Despliegue",
    "Cantidad de Especímenes",
    "Cepa Nombre"
])

else:#Caso contrario, no se muestran aquellas que estan activos, y no se muestra la cepa
    datos=consultar("""select des.id_despliegue as IDdespliegue,CONCAT((c.nombre_cientifico).nombre,' ',(c.nombre_cientifico).appat, ' ',(c.nombre_cientifico).apmat, '') as NombreCientifico,des.codigo_lote_bow as CodigoBow,bow.nombre_clave as NombreClave, des.id_zona as IdZona, zb.nombre as zona,zb.est_cuarentena as Estado, des.codigo_escuadron as CodigoEscuadron, des.fecha_despliegue as FechaDespliegue, des.cantidad_especimenes as CantEspecimen
    from despliegue des 
    join bow on bow.cod_lote =des.codigo_lote_bow 
    join zona_brote zb on zb.id_geo=des.id_zona
    join cientifico c on c.id_empleado= des.id_cientifico
    join CepaViral cp on cp.id_cepaviral =bow.cepaviral_fk
    where zb.est_cuarentena != 'Activa' """)

#Crear dataframe
    df = pd.DataFrame(datos,columns=[
        "ID Despliegue",
        "Nombre Científico",
        "Código BOW",
        "Nombre Clave",
        "ID Zona",
        "Zona",
        "Estado",
        "Código Escuadrón",
        "Fecha Despliegue",
        "Cantidad de Especímenes",
    ])



col_tabla, col_metricas = st.columns([2, 1])

with col_tabla:
    st.dataframe(df, use_container_width = True)

#3 metricas
with col_metricas:
    st.markdown("Resumen Estadístico")
    bow_activos = consultar("""select count(des.codigo_lote_bow) as cantidad 
                                from despliegue des
                                join zona_brote zb on zb.id_geo = des.id_zona
                                where zb.est_cuarentena = 'Activa'""")
    CantZonasCriticas = consultar("""select count(*) from zona_brote where est_cuarentena ='Critica'""")
    EspecimenesDis = consultar("""select sum(cantidad_especimenes) from despliegue""")
    bow_activos = bow_activos[0][0]
    CantZonasCriticas = CantZonasCriticas[0][0]
    EspecimenesDis = EspecimenesDis[0][0]
    st.metric(label = "BOW Activas en campo", value = bow_activos)
    st.metric(label = "Zonas en cuarentena critica  ", value = CantZonasCriticas)
    st.metric(label = "especímenes dispersados", value = EspecimenesDis)

#Implementar gráficos
st.markdown("---")
st.subheader("Gráficos")
if st.button("Especimenes Liberados x Mes"): 
    datos=consultar("""select CONCAT(extract(year from des.fecha_despliegue),' Mes: ', extract(month from des.fecha_despliegue)), sum(des.cantidad_especimenes) as Especimenes_Liberados
                        from despliegue des
                        group by  extract(year from des.fecha_despliegue),extract(month from des.fecha_despliegue)""")
    df_grafica = pd.DataFrame(
        datos,
        columns=["Mes", "Especimenes_Liberados"]
    )
    col_graf1, col_graf2 = st.columns(2)

    with col_graf1:
        fig_hist = px.histogram(
            df_grafica,
            x = "Mes",
            y = "Especimenes_Liberados",
            nbins = 15,
            title = "Especimenes Liberados x Mes"
        )
        st.plotly_chart(fig_hist, use_container_width = True)

if st.button("Especimenes Liberados x Semana"): 
    datos=consultar("""select CONCAT(extract(year from des.fecha_despliegue),' Mes: ', extract(month from des.fecha_despliegue),' Semana: ', extract(week from des.             fecha_despliegue)), sum(des.cantidad_especimenes) as Especimenes_Liberados
                        from despliegue des
                        group by extract(year from des.fecha_despliegue), extract(month from des.fecha_despliegue), extract(week from des.fecha_despliegue)""")
    df_grafica = pd.DataFrame(
        datos,
        columns=["Semana", "Especimenes_Liberados"]
    )
    col_graf1, col_graf2 = st.columns(2)

    with col_graf1:
        fig_hist = px.histogram(
            df_grafica,
            x = "Semana",
            y = "Especimenes_Liberados",
            nbins = 15,
            title = "Especimenes Liberados x Semana"
        )
        st.plotly_chart(fig_hist, use_container_width = True)

if st.button("Especimenes x tipo de mutageno"): 
    datos=consultar("""select cv.nombreCepa as mutageno, count(cod_lote) as especimenes
     from bow
      join CepaViral cv on cv.id_cepaviral = bow.cepaviral_fk
	  group by cv.id_cepaviral""")
    df_grafica = pd.DataFrame(
        datos,
        columns=["Mutageno", "especimenes"]
    )
    col_graf1, col_graf2 = st.columns(2)

    with col_graf1:
        fig_hist = px.histogram(
            df_grafica,
            x = "Mutageno",
            y = "especimenes",
            nbins = 15,
            title = "Especimenes x tipo de mutageno"
        )
        fig_hist.update_yaxes(dtick=1)
        st.plotly_chart(fig_hist, use_container_width = True)

#forms para nuevos despliegues
with st.form("Desplegar"):

    st.subheader("Hacer nuevo despliegue ")

    cientifico = st.session_state.id_empleado
    st.write("Cientifico:", st.session_state.nombre)
    bow = st.text_input("Bow a desplegar:")
    zona = st.text_input("Zona:")
    codigo_escuadron = st.text_input("Escuadron:")
    cantidad_especimenes = st.number_input("Cantidad:", min_value=1, step=1)
    enviar = st.form_submit_button("Registrar")

    if enviar:
        try:
            RegistrarDespliegue(##funcion usando el sp
                cientifico,
                bow,
                zona,
                codigo_escuadron,
                date.today(),
                cantidad_especimenes
            )
            st.success("Despliegue registrado correctamente")
        except Exception as e:
            st.error(e.diag.message_primary)



#Consulta recursiva para explorar la linea de mando: vista en clase
st.markdown("---")
st.subheader("Buscar Linea de mando")
jefazo = st.text_input("ingrese el id de la persona para encontrar a sus jefes:",st.session_state.id_empleado)
if st.button("Buscar"): 
    datos=consultar("""with recursive jerarquia as (
    select c.id_empleado,
            CONCAT((c.nombre_cientifico).nombre,' ',(c.nombre_cientifico).appat, ' ',(c.nombre_cientifico).apmat, '') as NombreCientifico,
            c.sec_level,
            c.id_sup,
            1 as profundidad
        from cientifico c
    where c.id_empleado =%s

    union all

    select
        c.id_empleado,
        CONCAT((c.nombre_cientifico).nombre,' ',(c.nombre_cientifico).appat, ' ',(c.nombre_cientifico).apmat, '') as NombreCientifico,
        c.sec_level,
        c.id_sup,
        j.profundidad +1
        from cientifico c
        join jerarquia j on c.id_empleado = j.id_sup
    )

    SELECT *
        FROM jerarquia
        ORDER BY profundidad;"""
        , (jefazo,))
    
    df_grafica = pd.DataFrame(
            datos,
            columns=["IdEmpleado", "NombreCientifico","sec_level","id_sup","profundidad"]
        )
    
    col_tabla, col_metricas = st.columns([2, 1])


    with col_tabla:
        st.dataframe(df_grafica, use_container_width = True)

#Mapa interactivo
zonas = consultar("""select id_geo, nombre, est_cuarentena
                    from zona_brote
                    order by id_geo """)

st.subheader("Mapa de zonas afectadas")

df_zonas = pd.DataFrame(
    zonas,
    columns=["id_geo", "nombre", "est_cuarentena"]
)

#Ubicaciones aleatorias
df_zonas["latitude"] = [
    random.uniform(18, 22)
    for _ in range(len(df_zonas))
]   

df_zonas["longitude"] = [
    random.uniform(-103, -95)
    for _ in range(len(df_zonas))
]



fig = px.scatter_map(##utilice ia para saber la existencia de esta funcion
    df_zonas,
    lat="latitude",
    lon="longitude",
    hover_name="id_geo",
    hover_data={
        "nombre": True,
        "est_cuarentena": True,
        "latitude": False,
        "longitude": False
    },
    zoom=5,
    height=600
)

st.plotly_chart(fig, use_container_width=True)
