:- encoding(utf8).
/*  ===================================================================
    PD4 - Prolog frente a un enfoque imperativo
    Programación Declarativa (ICC505) - Universidad del Azuay

    ventas_prolog.pl : base de conocimiento y las 15 reglas de ventas.

    Datos: 210 registros REALES del SRI (Ventas_Compras 2026, Portal de
    Datos Abiertos del Ecuador): ventas mensuales de enero a junio de
    2026 de 5 sectores económicos en 7 cantones de Azuay, Loja y Pichincha.

    Uso rápido (desde la carpeta del proyecto):
        swipl prolog/ventas_prolog.pl
        ?- ventas_canton('Cuenca', T).
        ?- provincia_de(C, 'Azuay').          % backtracking: pulse ;
        ?- imprimir_resultados.               % las 15 reglas de una vez

    Secciones:
        1. Carga de hechos
        2. Tabling
        3. Jerarquía geográfica (recursividad sobre relaciones)
        4. Recursividad sobre listas
        5. Las 15 reglas de ventas
        6. Aprendizaje y persistencia (assertz / retract / archivo)
        7. Puente con Python e interfaz (salida en texto)
        8. Benchmark
    =================================================================== */


/* -------------------------------------------------------------------
   1. CARGA DE HECHOS
   Por defecto se cargan los 210 registros del Excel (hechos_ventas.pl).
   El benchmark define la bandera pd4_hechos para cargar otro archivo
   más grande con la misma estructura.
   ------------------------------------------------------------------- */
:- if(current_prolog_flag(pd4_hechos, _)).
:- current_prolog_flag(pd4_hechos, Archivo), consult(Archivo).
:- else.
:- consult(hechos_ventas).
:- endif.

/* -------------------------------------------------------------------
   2. TABLING
   ':- table' guarda (memoriza) las respuestas de un predicado.
   La segunda vez que se pregunta lo mismo, la respuesta sale de la
   tabla en lugar de recorrer otra vez todas las ventas.
   'as incremental' hace que la tabla se actualice sola cuando se
   aprenden o borran hechos (assertz/retract).
   El benchmark puede desactivarlo con la bandera pd4_sin_tabling.
   ------------------------------------------------------------------- */
:- if(\+ current_prolog_flag(pd4_sin_tabling, true)).
:- table dentro_de/2 as incremental.
:- table ventas_canton/2 as incremental.
:- table ventas_provincia/2 as incremental.
:- table ventas_sector/2 as incremental.
:- table ventas_mes/2 as incremental.
:- endif.

/* -------------------------------------------------------------------
   3. JERARQUÍA GEOGRÁFICA  (cantón -> provincia -> país)
   «Loja» es cantón y también provincia. Por eso cada lugar lleva su
   nivel: canton('Loja') y provincia('Loja') son términos distintos y
   la recursión no entra en un ciclo.
   ------------------------------------------------------------------- */

% ubicado_en(?Lugar, ?Superior): un paso hacia arriba en la jerarquía.
ubicado_en(canton(C), provincia(P)) :- canton_en(C, P).
ubicado_en(provincia(P), pais(X))   :- provincia_en(P, X).

% R2. dentro_de(?Lugar, ?Superior)  -- RECURSIVA sobre relaciones.
% Lectura declarativa: Lugar está dentro de Superior si está ubicado
% directamente en él, o si está ubicado en un Intermedio que a su vez
% está dentro de Superior.
dentro_de(Lugar, Superior) :-                 % caso base
    ubicado_en(Lugar, Superior).
dentro_de(Lugar, Superior) :-                 % caso recursivo
    ubicado_en(Lugar, Intermedio),
    dentro_de(Intermedio, Superior).

% camino_hacia_arriba(+Lugar, -Camino): lista ORDENADA de los lugares
% superiores, p. ej. canton('Paute') -> [provincia('Azuay'), pais('Ecuador')].
% (Las respuestas de una tabla no tienen un orden fijo; este predicado sí.)
camino_hacia_arriba(Lugar, [Sup|Resto]) :-    % caso recursivo
    ubicado_en(Lugar, Sup),
    camino_hacia_arriba(Sup, Resto).
camino_hacia_arriba(Lugar, []) :-             % caso base: nada arriba
    \+ ubicado_en(Lugar, _).                  % negación por fallo

% Catálogos auxiliares (ordenados con setof).
es_canton(C)    :- canton_en(C, _).
es_provincia(P) :- provincia_en(P, _).
cantones(Cs)    :- setof(C, es_canton(C), Cs).
provincias(Ps)  :- setof(P, es_provincia(P), Ps).
sectores(Ss)    :- setof(S, sector(S), Ss).
mes_de_venta(A-M) :- venta(_, fecha(A, M), _, _, _, _, _, _).
meses(Ms)       :- setof(Mes, mes_de_venta(Mes), Ms).

/* -------------------------------------------------------------------
   4. RECURSIVIDAD SOBRE LISTAS
   ------------------------------------------------------------------- */

% suma_lista(+Lista, -Suma): suma de izquierda a derecha con acumulador
% (mismo orden que el 'for' de Python, por eso los decimales coinciden).
suma_lista(Lista, Suma) :- suma_acum(Lista, 0, Suma).
suma_acum([], Acum, Acum).                    % caso base
suma_acum([X|Resto], Acum, Suma) :-           % caso recursivo
    Acum1 is Acum + X,
    suma_acum(Resto, Acum1, Suma).

% contar(+Lista, -N): número de elementos.
contar([], 0).                                % caso base
contar([_|Resto], N) :-                       % caso recursivo
    contar(Resto, N0),
    N is N0 + 1.

% maximo_par(+Pares, -Max): par Clave-Valor con el valor más alto.
% Si hay empate gana el primero de la lista.
maximo_par([Par], Par).                       % caso base
maximo_par([K-V|Resto], Max) :-               % caso recursivo
    Resto \= [],
    maximo_par(Resto, K2-V2),
    (   V >= V2 -> Max = K-V ;   Max = K2-V2 ).

% minimo_par(+Pares, -Min): par con el valor más bajo.
minimo_par([Par], Par).
minimo_par([K-V|Resto], Min) :-
    Resto \= [],
    minimo_par(Resto, K2-V2),
    (   V =< V2 -> Min = K-V ;   Min = K2-V2 ).

/* -------------------------------------------------------------------
   5. LAS 15 REGLAS DE VENTAS
   Hecho: venta(Id, fecha(Anio,Mes), Canton, Provincia, Sector,
                VentasLocales, Exportaciones, Total).
   Cada hecho es el total mensual (USD) de un sector en un cantón.
   ------------------------------------------------------------------- */

% R1. provincia_de(?Canton, ?Provincia)
% Consulta multidireccional: sirve para preguntar la provincia de un
% cantón y también los cantones de una provincia (backtracking).
provincia_de(Canton, Provincia) :-
    canton_en(Canton, Provincia).

% R2. dentro_de/2 está en la sección 3.

% R3. ventas_canton(?Canton, -Total)
ventas_canton(Canton, Total) :-
    es_canton(Canton),
    findall(T, venta(_, _, Canton, _, _, _, _, T), Totales),
    suma_lista(Totales, Total).

% R4. ventas_provincia(?Provincia, -Total)
% «Una venta de un cantón también cuenta para su provincia»: no se usa
% la columna Provincia de la venta, sino la jerarquía (dentro_de/2).
ventas_provincia(Provincia, Total) :-
    es_provincia(Provincia),
    findall(T,
            ( venta(_, _, Canton, _, _, _, _, T),
              dentro_de(canton(Canton), provincia(Provincia)) ),
            Totales),
    suma_lista(Totales, Total).

% R5. ventas_sector(?Sector, -Total)
ventas_sector(Sector, Total) :-
    sector(Sector),
    findall(T, venta(_, _, _, _, Sector, _, _, T), Totales),
    suma_lista(Totales, Total).

% R6. total_general(-Total)
total_general(Total) :-
    findall(T, venta(_, _, _, _, _, _, _, T), Totales),
    suma_lista(Totales, Total).

% numero_registros(-N): cantidad de registros (se muestra junto a R6).
numero_registros(N) :-
    findall(Id, venta(Id, _, _, _, _, _, _, _), Ids),
    contar(Ids, N).

% R7. promedio_venta(-Promedio): promedio por registro (cantón-sector-mes)
promedio_venta(Promedio) :-
    findall(T, venta(_, _, _, _, _, _, _, T), Totales),
    contar(Totales, N),
    N > 0,
    suma_lista(Totales, Suma),
    Promedio is Suma / N.

% R8. meses_con_exportaciones(?Sector, -N): número de registros del sector
% (cantón-mes) que tuvieron exportaciones mayores a cero.
meses_con_exportaciones(Sector, N) :-
    sector(Sector),
    findall(Id, (venta(Id, _, _, _, Sector, _, E, _), E > 0), Ids),
    contar(Ids, N).

% R9. exportaciones_sector(?Sector, -Total): suma de las exportaciones.
exportaciones_sector(Sector, Total) :-
    sector(Sector),
    findall(E, venta(_, _, _, _, Sector, _, E, _), Exportaciones),
    suma_lista(Exportaciones, Total).

% R10. ventas_mes(?Anio-Mes, -Total)
% La unificación con fecha(Anio, Mes) extrae año y mes del registro.
ventas_mes(Anio-Mes, Total) :-
    meses(Meses),
    member(Anio-Mes, Meses),
    findall(T, venta(_, fecha(Anio, Mes), _, _, _, _, _, T), Totales),
    suma_lista(Totales, Total).

% R11. ventas_sector_provincia(?Sector, ?Provincia, -Total)
ventas_sector_provincia(Sector, Provincia, Total) :-
    sector(Sector),
    es_provincia(Provincia),
    findall(T,
            ( venta(_, _, Canton, _, Sector, _, _, T),
              dentro_de(canton(Canton), provincia(Provincia)) ),
            Totales),
    suma_lista(Totales, Total).

% R12. ventas_mayores_a(+Umbral, -Ids) y ventas_menores_a(+Umbral, -Ids)
ventas_mayores_a(Umbral, Ids) :-
    findall(Id, (venta(Id, _, _, _, _, _, _, T), T > Umbral), Ids).
ventas_menores_a(Umbral, Ids) :-
    findall(Id, (venta(Id, _, _, _, _, _, _, T), T < Umbral), Ids).

% R13. sector_mayor_venta(-Sector, -Total)
sector_mayor_venta(Sector, Total) :-
    sectores(Ss),
    findall(S-T, (member(S, Ss), ventas_sector(S, T)), Pares),
    maximo_par(Pares, Sector-Total).

% R14. sector_menor_venta(-Sector, -Total)
sector_menor_venta(Sector, Total) :-
    sectores(Ss),
    findall(S-T, (member(S, Ss), ventas_sector(S, T)), Pares),
    minimo_par(Pares, Sector-Total).

% R15. canton_lider(?Provincia, -Canton, -Total)
% Cantón con más ventas dentro de cada provincia.
canton_lider(Provincia, Canton, Total) :-
    es_provincia(Provincia),
    setof(C, provincia_de(C, Provincia), Cs),
    findall(C-T, (member(C, Cs), ventas_canton(C, T)), Pares),
    maximo_par(Pares, Canton-Total).

% Regla de control (V1): venta cuya columna Provincia no coincide con la
% provincia del catálogo. Usa NEGACIÓN POR FALLO (\+).
venta_inconsistente(Id) :-
    venta(Id, _, Canton, Provincia, _, _, _, _),
    \+ provincia_de(Canton, Provincia).

/* -------------------------------------------------------------------
   6. APRENDIZAJE Y PERSISTENCIA
   El usuario enseña cantones, provincias o registros de ventas nuevos. Se agregan
   con assertz/1, se quitan con retract/1 y se guardan en
   conocimiento_aprendido.pl, que se vuelve a leer al iniciar.
   ------------------------------------------------------------------- */
:- dynamic aprendido/1.          % registro de lo aprendido
:- dynamic archivo_aprendido/1.

:- prolog_load_context(directory, Dir),
   atom_concat(Dir, '/conocimiento_aprendido.pl', Archivo),
   retractall(archivo_aprendido(_)),
   assertz(archivo_aprendido(Archivo)).

% aprender(+Hecho): lo agrega a la base y lo guarda en el archivo.
aprender(Hecho) :-
    assertz(Hecho),
    assertz(aprendido(Hecho)),
    guardar_aprendido.

% olvidar(+Hecho): lo quita de la base y del archivo.
olvidar(Hecho) :-
    retract(aprendido(Hecho)),
    retract(Hecho),
    guardar_aprendido.

guardar_aprendido :-
    archivo_aprendido(F),
    setup_call_cleanup(
        open(F, write, S, [encoding(utf8)]),
        ( format(S, '% Conocimiento aprendido en ejecución (no editar a mano).~n', []),
          forall(aprendido(H), portray_clause(S, H)) ),
        close(S)).

% cargar_aprendido: lee el archivo hecho por hecho (recursivamente).
cargar_aprendido :-
    archivo_aprendido(F),
    (   exists_file(F)
    ->  setup_call_cleanup(open(F, read, S, [encoding(utf8)]),
                           leer_hechos(S),
                           close(S))
    ;   true ).

leer_hechos(S) :-
    read_term(S, Hecho, []),
    (   Hecho == end_of_file
    ->  true                                   % caso base: fin del archivo
    ;   assertz(Hecho),
        assertz(aprendido(Hecho)),
        leer_hechos(S) ).                      % caso recursivo

% aprender_canton(+Canton, +Provincia)
aprender_canton(Canton, _) :-
    provincia_de(Canton, P), !,                % corte verde: ya existe
    format('YA_EXISTE|El cantón ~w ya pertenece a ~w~n', [Canton, P]).
aprender_canton(Canton, Provincia) :-
    (   es_provincia(Provincia)
    ->  true
    ;   aprender(provincia_en(Provincia, 'Ecuador')) ),
    aprender(canton_en(Canton, Provincia)),
    format('OK|Aprendido: ~w pertenece a ~w~n', [Canton, Provincia]).

% aprender_venta(+fecha(A,M), +Canton, +Sector, +VentasLocales, +Exportaciones)
% El total se calcula como ventas locales + exportaciones (en centavos).
aprender_venta(_, Canton, _, _, _) :-
    \+ es_canton(Canton), !,
    format('ERROR|El cantón ~w no existe. Enséñelo primero.~n', [Canton]).
aprender_venta(Fecha, Canton, Sector, Locales, Exportaciones) :-
    provincia_de(Canton, Provincia),
    findall(Id, venta(Id, _, _, _, _, _, _, _), Ids),
    max_list(Ids, Max),
    NuevoId is Max + 1,
    L is float(Locales),
    E is float(Exportaciones),
    Total is floor((L + E) * 100 + 0.5) / 100.0,
    (   sector(Sector) -> true ; aprender(sector(Sector)) ),
    aprender(venta(NuevoId, Fecha, Canton, Provincia, Sector, L, E, Total)),
    format('OK|Registro ~w aprendido (total ~2f)~n', [NuevoId, Total]).

% olvidar_venta(+Id): solo se pueden borrar ventas aprendidas.
olvidar_venta(Id) :-
    aprendido(venta(Id, F, C, P, Pr, Ca, Pu, T)), !,
    olvidar(venta(Id, F, C, P, Pr, Ca, Pu, T)),
    format('OK|Registro ~w eliminado~n', [Id]).
olvidar_venta(Id) :-
    format('ERROR|El registro ~w no es un registro aprendido~n', [Id]).

% olvidar_todo: deja la base como el Excel original.
olvidar_todo :-
    forall(aprendido(H), retract(H)),
    retractall(aprendido(_)),
    guardar_aprendido,
    format('OK|Conocimiento aprendido eliminado~n', []).

/* -------------------------------------------------------------------
   7. PUENTE CON PYTHON E INTERFAZ
   resultado_regla(Regla, Parametro, Clave, Valor) da las respuestas
   una por una (backtracking). Si Parametro es variable, recorre todos
   los valores posibles.
   ------------------------------------------------------------------- */

% clave(+Tipo, ?Valor): si el valor no viene, genera todos (ordenados).
clave(canton, C)    :- ( var(C) -> cantones(Cs),   member(C, Cs) ; true ).
clave(provincia, P) :- ( var(P) -> provincias(Ps), member(P, Ps) ; true ).
clave(sector, S)    :- ( var(S) -> sectores(Ss),   member(S, Ss) ; true ).

% mes_texto(?Anio-Mes, ?Texto): 2026-1 <-> '2026-01'.
% Corte ROJO: elige el modo según venga o no el texto; sin el corte la
% segunda cláusula también se ejecutaría y cambiaría el significado.
mes_texto(A-M, Texto) :-
    nonvar(Texto), !,
    atomic_list_concat([SA, SM], '-', Texto),
    atom_number(SA, A), atom_number(SM, M).
mes_texto(A-M, Texto) :-
    format(atom(Texto), '~d-~|~`0t~d~2+', [A, M]).

resultado_regla(provincia_de, C, C, P) :-
    clave(canton, C), provincia_de(C, P).
resultado_regla(cantones_de, P, C, P) :-          % R1 en sentido inverso
    clave(provincia, P), provincia_de(C, P).
resultado_regla(dentro_de, C, C, Texto) :-
    clave(canton, C),
    camino_hacia_arriba(canton(C), Superiores),
    Superiores \= [],
    findall(N, (member(S, Superiores), arg(1, S, N)), Ns),
    atomic_list_concat(Ns, ' > ', Texto).
resultado_regla(ventas_canton, C, C, T) :-
    clave(canton, C), ventas_canton(C, T).
resultado_regla(ventas_provincia, P, P, T) :-
    clave(provincia, P), ventas_provincia(P, T).
resultado_regla(ventas_sector, S, S, T) :-
    clave(sector, S), ventas_sector(S, T).
resultado_regla(total_general, _, numero_de_registros, N) :- numero_registros(N).
resultado_regla(total_general, _, total_usd, T) :- total_general(T).
resultado_regla(promedio_venta, _, promedio, P) :- promedio_venta(P).
resultado_regla(meses_con_exportaciones, S, S, N) :-
    clave(sector, S), meses_con_exportaciones(S, N).
resultado_regla(exportaciones_sector, S, S, E) :-
    clave(sector, S), exportaciones_sector(S, E).
resultado_regla(ventas_mes, Texto, Texto, T) :-
    (   var(Texto)
    ->  meses(Ms), member(Mes, Ms), mes_texto(Mes, Texto)
    ;   mes_texto(Mes, Texto) ),
    ventas_mes(Mes, T).
resultado_regla(ventas_sector_provincia, Sr, Clave, T) :-
    clave(sector, Sr), provincias(Ps), member(Pv, Ps),
    ventas_sector_provincia(Sr, Pv, T),
    format(atom(Clave), '~w/~w', [Sr, Pv]).
resultado_regla(ventas_mayores_a, U, Clave, Texto) :-
    ventas_mayores_a(U, Ids),
    format(atom(Clave), '> ~w', [U]),
    atomic_list_concat(Ids, ',', Texto).
resultado_regla(ventas_menores_a, U, Clave, Texto) :-
    ventas_menores_a(U, Ids),
    format(atom(Clave), '< ~w', [U]),
    atomic_list_concat(Ids, ',', Texto).
resultado_regla(sector_mayor_venta, _, sector, S) :- sector_mayor_venta(S, _).
resultado_regla(sector_mayor_venta, _, total, T)  :- sector_mayor_venta(_, T).
resultado_regla(sector_menor_venta, _, sector, S) :- sector_menor_venta(S, _).
resultado_regla(sector_menor_venta, _, total, T)  :- sector_menor_venta(_, T).
resultado_regla(canton_lider, P, P, C) :-
    clave(provincia, P), canton_lider(P, C, _).
resultado_regla(venta_inconsistente, _, inconsistentes, N) :-
    findall(Id, venta_inconsistente(Id), Ids), contar(Ids, N).

% regla(Id, Nombre, ParametroFijo): las reglas que se comparan.
regla('R1',  provincia_de, _).
regla('R2',  dentro_de, _).
regla('R3',  ventas_canton, _).
regla('R4',  ventas_provincia, _).
regla('R5',  ventas_sector, _).
regla('R6',  total_general, _).
regla('R7',  promedio_venta, _).
regla('R8',  meses_con_exportaciones, _).
regla('R9',  exportaciones_sector, _).
regla('R10', ventas_mes, _).
regla('R11', ventas_sector_provincia, _).
regla('R12', ventas_mayores_a, 3000000000).
regla('R12', ventas_menores_a, 120000).
regla('R13', sector_mayor_venta, _).
regla('R14', sector_menor_venta, _).
regla('R15', canton_lider, _).
regla('V1',  venta_inconsistente, _).

todos_los_resultados(Rs) :-
    findall(r(Id, Clave, Valor),
            ( regla(Id, Nombre, Param),
              resultado_regla(Nombre, Param, Clave, Valor) ),
            Rs).

% Valores con decimales -> 2 decimales; lo demás tal cual.
formatear(V, Texto) :-
    (   float(V) -> format(atom(Texto), '~2f', [V]) ; Texto = V ).

usar_utf8 :- set_stream(user_output, encoding(utf8)).

% imprimir_resultados: una línea Regla|Clave|Valor por resultado.
imprimir_resultados :-
    usar_utf8,
    todos_los_resultados(Rs),
    forall(member(r(Id, K, V), Rs),
           ( formatear(V, T), format('~w|~w|~w~n', [Id, K, T]) )).

% responder(+Regla, ?Parametro): lo usa la interfaz para una consulta.
responder(Regla, Param) :-
    usar_utf8,
    findall(K-V, resultado_regla(Regla, Param, K, V), Pares),
    (   Pares == []
    ->  format('SIN_RESULTADOS~n')
    ;   forall(member(K-V, Pares),
               ( formatear(V, T), format('~w|~w~n', [K, T]) )) ).

/* -------------------------------------------------------------------
   8. BENCHMARK
   Ejecuta las 15 reglas Repeticiones veces y muestra el tiempo real.
   ------------------------------------------------------------------- */
medir_rendimiento(Repeticiones) :-
    abolish_all_tables,
    get_time(T0),
    forall(between(1, Repeticiones, _), todos_los_resultados(_)),
    get_time(T1),
    Ms is (T1 - T0) * 1000,
    format('TIEMPO_MS|~4f~n', [Ms]).

/* -------------------------------------------------------------------
   Al cargar el archivo se lee lo aprendido en sesiones anteriores
   (no en el benchmark, que debe medir siempre los mismos datos).
   ------------------------------------------------------------------- */
:- initialization(usar_utf8).
:- if(\+ current_prolog_flag(pd4_hechos, _)).
:- initialization(cargar_aprendido).
:- endif.

/* -------------------------------------------------------------------
   CONSULTAS DE EJEMPLO (copiar en la consola de SWI-Prolog)

   ?- provincia_de('Paute', P).                  % P = 'Azuay'
   ?- provincia_de(C, 'Azuay').                  % C = 'Cuenca' ; 'Gualaceo' ; 'Paute'
   ?- dentro_de(canton('Loja'), S).              % S = provincia('Loja') ; pais('Ecuador')
   ?- ventas_canton('Cuenca', T).                % T = 3757847867.34 (USD)
   ?- ventas_provincia('Pichincha', T).          % T = 32314796234.48
   ?- ventas_sector(S, T).                       % todos por backtracking
   ?- total_general(T).                          % 36758282344.33
   ?- promedio_venta(P).                         % 175039439.73...
   ?- meses_con_exportaciones('Manufactura', N). % N = 23
   ?- exportaciones_sector('Comercio', E).       % E = 4298770151.39
   ?- ventas_mes(2026-1, T).                     % 5468431818.88
   ?- ventas_sector_provincia('Manufactura', 'Azuay', T).
   ?- ventas_mayores_a(3000000000, Ids).         % [29,64,99,134,169,204]
   ?- sector_mayor_venta(S, T).                  % Comercio
   ?- sector_menor_venta(S, T).                  % Alojamiento
   ?- canton_lider('Azuay', C, T).               % Cuenca
   ?- venta_inconsistente(Id).                   % false: datos coherentes
   ?- ventas_canton('Machala', T).               % false: no existe
   ?- aprender_canton('Azogues', 'Cañar').
   ?- aprender_venta(fecha(2026,6), 'Azogues', 'Comercio', 250000, 0).
   ?- olvidar_venta(211).
   ?- imprimir_resultados.
   ------------------------------------------------------------------- */
