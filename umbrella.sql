create database umbrella;
create type nombre as (
	nombre varchar,
	appat varchar,
	apmat varchar
);

create table laboratorio( 
	id_lab varchar(5), 
	num integer,
	nombre_clave varchar(50) not null, 
	profundidad numeric(10,2) not null check(profundidad>0), 
	primary key(id_lab , num),
	canal_emergency text[] 
	
); 
	
create table proto_auto( 
	lab_id varchar(5) not null, 
	numlab integer  NOT NULL,
	num_secu integer not null, 
	cuenta_reg integer not null check (cuenta_reg > 0), 
	cod_alfa varchar(10) not null, 
	primary key(lab_id , num_secu), 
	foreign key(lab_id,numlab ) references laboratorio(id_lab,num) on delete cascade 
); 	
	
create table cientifico( 
	id_empleado serial primary key, 
	nombre_cientifico nombre not null, 
	sec_level integer not null check(sec_level between 1 and 10), 
	id_sup integer, 
	foreign key (id_sup) references cientifico(id_empleado) on delete set null 
); 

create table CepaViral( 
	id_cepaviral serial primary key, 
	nombreCepa varchar
); 

create table bow( 
	cod_lote varchar(10) primary key, 
	nombre_clave varchar(50) not null, 
	fecha_mutacion date not null, 
	cepaviral_fk integer not null, 
	lab_id varchar(5)not null, 
	numlab integer not null,
	foreign key(lab_id,numlab) references laboratorio(id_lab,num) on update cascade,
	foreign key (cepaviral_fk) references CepaViral(id_cepaviral) on update cascade
 ); 

create table bow_humanoide( 
	id_humanoide serial primary key not null,
	int_level integer not null check(int_level between 1 and 10), 
	resist_level int not null,
	lote_cod varchar(10) not null,
	foreign key (lote_cod) references bow(cod_lote)  on update cascade
); 

create table RazaAnimal(
    id_raza serial primary key not null, 
    Raza varchar null
);

create table bow_zoologicas( 
	id_zoologicas serial primary key not null,
	animal_base integer not null, 
	angry_level integer not null, 
	lote_cod varchar(10) not null,
	foreign key (lote_cod) references bow(cod_lote)  on update cascade,
	foreign key (animal_base) references RazaAnimal(id_raza) on update cascade 
); 



create table zona_brote( 
	id_geo varchar(20) PRIMARY KEY not null, 
	nombre varchar(100) not null, 
	est_cuarentena varchar(20)not null, 
	CHECK(est_cuarentena IN ('Activa', 'Inactiva','Grave','Critica'))
); 
	
create table equipo_contencion(
	cod_squad varchar(20) primary key, 
	armamento varchar(20) not null
); 

create table despliegue ( 
	id_despliegue SERIAL PRIMARY KEY, 
	id_cientifico integer NOT NULL, 
	codigo_lote_bow VARCHAR(10) NOT NULL, 
	id_zona VARCHAR(20) NOT NULL, 
	codigo_escuadron VARCHAR(20) NOT NULL, 
	fecha_despliegue TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, 
	cantidad_especimenes INTEGER NOT NULL CHECK (cantidad_especimenes > 0), 
	FOREIGN KEY (id_cientifico) REFERENCES cientifico(id_empleado), 
	FOREIGN KEY (id_zona) REFERENCES zona_brote(id_geo), 
	FOREIGN KEY (codigo_escuadron) REFERENCES equipo_contencion(cod_squad),
	FOREIGN KEY (codigo_lote_bow) REFERENCES bow(cod_lote)
);

create table auditoria_incidente (
    id_incidente SERIAL PRIMARY KEY,
    id_zona VARCHAR(20),
    fecha_incidente TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    descripcion VARCHAR(200),
	FOREIGN KEY (id_zona) REFERENCES zona_brote(id_geo)
);

drop trigger if exists trigger_ValidarDespliegue on despliegue;
create or replace function ValidarDespliegue()
returns trigger as $$

declare
    nivel INT;
    clasificacion_bow VARCHAR(50);
	
begin
    select c.sec_level
    into nivel
    from cientifico c
    where c.id_empleado =NEW.id_cientifico;

    select nombre_clave
    into clasificacion_bow
    from bow
    where cod_lote =NEW.codigo_lote_bow;

    if clasificacion_bow in ('Nemesis','Tyrant') and nivel <8 then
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

create or replace function PrevenirUDF()
returns trigger as $$
begin
	raise exception
	'No se pueden modificar o eliminar despliegues pasados';
	return old;
end;
$$ language plpgsql; ;

create trigger trigger_PrevenirUDF
before update or delete on despliegue
for each row
execute function PrevenirUDF();

create or replace function ChequearPeople()
returns trigger as $$
declare
	NumEspecimenes integer;
begin
    select SUM(des.cantidad_especimenes)
    into NumEspecimenes
    from despliegue des
    where des.id_zona =NEW.id_zona;
    if NumEspecimenes > 50 then
        update zona_brote
		set est_cuarentena='Critica' -- 4 lo estoy manejando como critica, 1= inactica, 2=activa, 3=grave, 4=critica
		where id_geo=NEW.id_zona;

		insert into auditoria_incidente(id_zona ,descripcion) values(new.id_zona,'mas de 50 especimenes aqui');
    end if;

    return new;
end;
$$ language plpgsql;

create trigger trigger_ChequearPeople
after insert on despliegue
for each row
execute function ChequearPeople();
