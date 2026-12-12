create or replace procedure RegistrarDespliegue(
    p_id_cientifico integer,
    p_codigo_lote_bow varchar,
    p_id_zona VARCHAR,
    p_codigo_escuadron VARCHAR,
    p_fecha_despliegue DATE,
    p_cantidad_especimenes integer
)
language plpgsql
as $$
begin
    insert into despliegue (id_cientifico, codigo_lote_bow, id_zona,codigo_escuadron, fecha_despliegue,cantidad_especimenes)
    VALUES (p_id_cientifico,p_codigo_lote_bow,p_id_zona,p_codigo_escuadron,p_fecha_despliegue,p_cantidad_especimenes
    );
END;
$$;