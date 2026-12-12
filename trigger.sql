drop trigger if exists trigger_ValidarDespliegue ON despliegue;
create or replace function ValidarDespliegue()
returns trigger as $$

declare
    nivel INT;
    clasificacion_bow VARCHAR(50);
	
begin
    select c.sec_level
    into nivel
    from cientifico c
    where c.id_empleado = NEW.id_cientifico;

    select nombre_clave
    into clasificacion_bow
    from bow
    where cod_lote = NEW.codigo_lote_bow;

    if clasificacion_bow in ('Nemesis', 'Tyrant') and nivel < 8 then
        raise exception
        'El científico no tiene autorización suficiente para desplegar este B.O.W. %',
        clasificacion_bow;
    end if;

    return new;
end;
$$ language plpgsql;

create trigger trigger_ValidarDespliegue
before insert or update on despliegue
for each row
execute function ValidarDespliegue();