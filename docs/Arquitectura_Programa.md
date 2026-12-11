# Arquitectura del programa — Celda de Manufactura Flexible

PLC Modicon M340 **BMX P34 2020**, Unity Pro XL 13.1. Un solo proyecto (`PLC/CeldaFlexible_final.XEF`, guardado como `.STU`)
con una única tarea **MAST** cíclica. Las secciones se ejecutan en este orden en cada ciclo:

| # | Sección | Lenguaje | Qué resuelve |
|---|---|---|---|
| 1 | `MODOS` | **LD** | Acondiciona entradas (las barreras de Factory IO dan 1 = haz libre y se invierten), órdenes de tablero/HMI, los 5 estados exclusivos, alarmas (reconocer), luces y código de estado |
| 2 | `PEDIDOS` | **ST** | Pedido por combinación (canastas 0–20 × cajas por canasta 1–4), validación, base de datos (pedido / fabricado / en proceso / falta) y totales para HMI y displays |
| 3 | `CONDICIONES` | **ST** | Consignas del Pick & Place (con regla de seguridad: X/Y solo se mueven con Z arriba), combinación de la caja y todas las condiciones de transición de los dos Grafcet |
| 4 | `REARME` | **SFC** | Rutina de limpieza: home simultáneo (divergencia en Y) → purga → evacuar o falla (divergencia en O) → LISTO |
| 5 | `ALIMENTACION` | **ST** | Qué materia prima sale y a qué centro: por cada caja se suelta la tapa (sorter derecha → Centro 1) y luego la base (sorter izquierda → Centro 2) |
| 6 | `SENALES` | **FBD** | Reinicio de los Grafcet (`INITCHART`), presencia y color en los puntos de ensamble a partir de las cámaras, consignas analógicas (0–10 V) |
| 7 | `MECANIZADO` | **FBD** | 2 instancias de `DFB_CENTRO` (centros de mecanizado) y 2 de `DFB_CLAMP` (topes y sujeción del ensamble) |
| 8 | `ENSAMBLE` | **SFC** | Ciclo del Pick & Place: toma la tapa, la pega sobre la base y deja la caja en la cinta; rama alternativa para piezas sueltas durante la limpieza |
| 9 | `DESPACHO` | **ST** | Cola de cajas hacia la cámara, cuchilla, brazos, cajas plásticas por estación (emitir, llenar, evacuar) y relanzamiento si la línea se detiene |
| 10 | `SALIDAS` | **ST** | Va última: enclava alarmas y, si la planta no está en marcha, corta toda potencia (la emergencia siempre gana) |

## Estados (LD `MODOS`)

```
            soltar hongo        Rearme           limpio            Inicio + pedido
EMERGENCIA ─────────────► REPOSO ─────► REARME ─────────► LISTO ─────────────────► AUTOMÁTICO
     ▲  (desde cualquier estado)  ▲  falla / Parada  │           ▲   pedido completo     │
     └────────────────────────────┴──────────────────┘           └───────────────────────┘
                                   ▲                 Parada o falla de máquina            │
                                   └──────────────────────────────────────────────────────┘
```

- En el primer ciclo del PLC (`%S13`) solo queda REPOSO; una vigilancia lo restablece si no hubiera estado activo.
- En EMERGENCIA o REPOSO los dos Grafcet vuelven a su paso inicial (bloques `INITCHART` en FBD).
- **Selector del tablero**: 0 = producción normal; 1 = drenar (no entra más materia prima, se termina lo que está en camino).

## Grafcet REARME (limpieza)

```
R_ESPERA ─ T_R_INICIO ═╦══════════════╦═══════════════╗
                    R_HOME_MC      R_HOME_PP        R_HOME_CLA      (centros terminan su pieza | P&P a reposo | cuchilla, brazos, sorter)
                    T_HOME_MC      T_HOME_PP        T_HOME_CLA
                    R_MC_OK        R_PP_OK          R_CLA_OK
                 ═══╩══════════════╩═══════════════╝ ─ (1)
R_PURGA  (todo lo que hay en la planta termina en una caja plástica de descarte)
   ├─ T_LINEA_VACIA ─ R_EVACUAR (rodillos + removers sacan esa caja) ─ T_EVACUADO ─ R_FIN ─ (a LISTO)
   └─ T_LIMPIEZA_FALLA ─ R_FALLA (alarma 6, vuelve a REPOSO)
```

"Línea vacía" se decide por sensores (ninguno ve piezas durante 10 s y la cola de cajas está vacía, o 40 s sin actividad),
no por un tiempo fijo. Las canastas ya despachadas se conservan; lo que quedó a medias se vuelve a fabricar.

## Grafcet ENSAMBLE (Pick & Place)

Posiciones en V (parámetros `%MW180…`, editables): tránsito Z = 2.0 · tomar tapa 8.0 / 1.4 / 8.0 · sobre base 2.7 / 1.4 / 8.0 · salida 5.0 / 10 / 7.0.

```
E_ESPERA ─┬─ T_ENSAMBLAR (tapa y base sujetas)
          │   E_SUBIR1 → E_IR_TAPA → E_BAJAR_TAPA → E_TOMAR_TAPA (agarra) → E_SUBIR_TAPA → E_IR_BASE
          │   → E_BAJAR_BASE → E_UNIR (suelta la mordaza de la base y presiona la tapa 2,5 s)
          │   → E_SUBIR_CAJA (Z de carga 1.0) → E_CONTROL (5 / 2.5: la cámara de la base mira el punto 1,5 s)
          │        ├─ T_A_SALIDA (punto vacío) → E_IR_SALIDA → E_BAJAR_SALIDA → E_SOLTAR (caja a la cinta, se registra su
          │        │   combinación y se cuentan sus piezas) → E_SUBIR_FIN → E_ESPERA
          │        └─ T_UNION_FALLA (la cámara aún ve la base: la tapa subió sola; solo en AUTOMÁTICO) — "PARAR Y AVISAR"
          │            E_F_IR (sobre la base) → E_F_BAJAR (apoya la tapa) → E_F_SOLTAR (suelta la ventosa 1,5 s)
          │            → E_F_SUBIR (Z de tránsito) → E_F_AVISO (UNION_FALLIDA + alarma 8: MODOS pasa a REPOSO) → E_ESPERA
          │        No se registra nada en la cola del despacho (no hay caja "fantasma"). El operador retira la caja del
          │        punto de la base y presiona Rearme; la base de datos vuelve a fabricar esa caja.
          │        (En la limpieza no se para: la caja sigue a la salida y al descarte.)
          │        Por qué no se reintenta: en las pruebas la ventosa de Factory IO no vuelve a levantar una tapa ya
          │        asentada (se probaron 3 variantes de reagarre); la unión falla en ~1 de cada 5 a 8 cajas en flujo continuo.
          └─ T_SOLA (solo en limpieza: pieza sin pareja 8 s, o cualquier pieza que no forme tapa + base, p. ej. materia prima)
              E_SUBIR_S → E_IR_SOLA → E_BAJAR_SOLA → E_TOMAR_SOLA → … → E_SOLTAR_S (va al descarte) → E_ESPERA
```

## Bloques de función propios (DFB, cuerpo en ST)

- **`DFB_CENTRO`**: la cinta B de alimentación (la que llega a la máquina) solo avanza cuando la máquina lleva 3 s libre y no hay
  otra pieza pendiente; mientras la máquina trabaja, la siguiente pieza espera quieta al principio de esa cinta. La pieza cuenta
  como pasada cuando la barrera de entrada queda libre 0,5 s; entonces la cinta se detiene y 8 s después se da Start, hasta que la
  máquina pasa a ocupada. Conteo de piezas. Produce tapa o base según `TAPAS`.
  En el Rearme, si la máquina quedó a mitad de ciclo (Stop por emergencia), se le da Start para que termine la pieza;
  Reset solo con error o si no termina en 50 s (Reset expulsa la materia prima sin mecanizar).
- **`DFB_CLAMP`**: tope en posición de detener (Raise = 0) todo el tiempo; sujeción cuando la cámara del punto ve la pieza quieta 3 s; sujeción enclavada cuando la cámara del punto
  ve la pieza asentada; `LISTA` habilita el ensamble; `SOLTAR` viene del Grafcet.
- **Salida de cada centro (`DETENER_SAL`)**: el tramo B de la cinta de salida queda quieto mientras el P&P está en ciclo o su punto
  de ensamble tiene una pieza sujeta; así la siguiente tapa/base espera atrás y nunca llegan dos piezas pegadas al punto.

## Datos medidos en Factory IO que condicionan el diseño

- El emisor suelta una pieza con un pulso de 0,3 s; el sorter debe estar girado antes de que llegue la pieza. Factory IO
  capta incluso un pulso de un solo ciclo de scan: el color del emisor se calcula en el mismo ciclo que el paso del Grafcet de
  alimentación (si no, al cambiar de caja salía una pieza de más del color anterior).
- Como máximo 2 cajas en proceso (`WIP_MAX`): con 3, dos piezas quedaban esperando juntas en la misma línea, cruzaban la barrera
  pegadas y la segunda bloqueaba el centro.
- Si la materia prima llega a la mesa del centro mientras está ocupado, el centro la toma pero no arranca nunca (queda ocupado
  sin mecanizar; Reset la expulsa sin mecanizar). Retenerla en la barrera de entrada no basta: al parar la cinta la pieza resbala
  por inercia fuera del haz hasta la mesa (y hace parpadear la barrera). Por eso la cinta B queda parada mientras el centro trabaja.
- La barrera `Retroreflective Sensor 0` está justo después de la cuchilla: indica que la caja salió, no que fue desviada. La barrera de los
  brazos 3-4 pasa por encima de la caja ensamblada.
- Ciclo de cada centro ≈ 32 s; los dos trabajan en paralelo (Centro 1 tapas, Centro 2 bases), una caja ≈ 35–40 s en régimen.
- Posicionadores: Raise = 0 detiene la pieza y deja pasar el cabezal del P&P; Raise = 1 libera la pieza (y choca con el cabezal). Clamp = 1 sujeta sin mover la pieza; Limit y Clamped no indican presencia.
- Machining Center en Stop (emergencia): con Start termina la pieza; con Reset la expulsa sin mecanizar. La materia prima
  que llega al ensamble durante la limpieza se trata como pieza sola: el cabezal baja hasta detectarla y la lleva al descarte.
- La unión tapa + base solo encaja si la base está suelta mientras el cabezal presiona la tapa (con la mordaza cerrada la tapa
  queda montada y el P&P se la vuelve a llevar sola). Se presiona 2,5 s. Aun así, en flujo continuo ~1 de cada 5 a 8 uniones
  falla: el P&P sube con la tapa sola y la base se queda. Por eso se comprueba en el punto de control (5 / 2.5); en Y = 1.4 el
  propio cabezal tapa la cámara de la base. Con cajas sueltas (6 de 6 AV) no falló ninguna. Ir directo de la base a la salida a
  Z = 2 llegó a trabar el brazo en Y ≈ 3,4 con una base a medio levantar; por eso se sube a Z = 1 y se pasa por el punto de control.
- Diagnóstico de la alimentación: contadores `%MW170…177` (pulsos de cada emisor, piezas emitidas, desvíos a cada lado del
  sorter, piezas sin ruta y entradas a cada centro), se ponen a 0 en cada rearme.
- **Tiempos del simulador**: el simulador de PLC de Unity solo lleva bien el tiempo si **su panel (PLC Simulator Panel) está
  visible en pantalla**. Oculto o tapado (Windows 11 baja la resolución del temporizador a los procesos que no se ven), los
  temporizadores corren ~3,1 veces más lento: 24 s del despacho se volvían 75 s y las cajas se juntaban en la cuchilla, se
  desviaban juntas y se mezclaban canastas. Con Unity conectado pasa lo mismo. La MAST queda **cíclica** (periódica de 20 ms
  también atrasaba el bit `%S6`). En el M340 real esto no ocurre; los tiempos del programa están ajustados a tiempo real.
- **Pasillo seguro del Pick & Place**: junto al punto de la base (X < 4,0 V) el brazo choca con la cámara/soporte de ese
  punto si se desplaza en Y (a cualquier altura; quedaba trabado en X 2,7 / Y 3,43). Por eso, cerca de la base nunca se
  mueve en Y: sale primero a X = 5,0, cambia Y ahí y luego entra en X. En producción no cambia nada (de la tapa a la base va
  solo por X, Y = 1,4); afecta al rearme y a la limpieza. En el rearme y la limpieza, además, se desplaza con Z = 0 (tope).
- Los sensores difusos detectan también estructura: en los puntos de ensamble la presencia la dan las cámaras desde arriba.
- Cámaras: 2 tapa azul · 3 base azul · 5 tapa verde · 6 base verde.

## Fallas y recuperación

| Situación | Respuesta |
|---|---|
| Centro con error | Alarma 1/2, AUTOMÁTICO → REPOSO; Rearme hace Reset y la producción sigue con lo que falta |
| Caja que llega al final de la línea en vez de a su canasta | Alarma 3 y se vuelve a fabricar (el brazo queda girado 24 s; la entrega se confirma si en ese tiempo la caja no aparece al final de la línea) |
| Línea detenida 60 s con pedido incompleto (sin piezas en movimiento; las que esperan pareja en el ensamble no cuentan) | Alarma 4 y se relanza lo que falta |
| Pieza al final de la línea / combinación desconocida | Alarma 5 |
| La cámara no coincide con la tapa esperada | Alarma 7 (se despacha según lo ensamblado) |
| Estación sin caja plástica 40 s | Alarma 9 |
| Emergencia con una pieza en la ventosa (la pieza cae y queda suelta) | Rearme: el Pick & Place sube al tope (Z = 0) y vuelve a su reposo por el **pasillo seguro**; la limpieza recoge la pieza suelta y la descarta (probado: limpieza completa en 91 s sin alarmas) |
| Unión tapa + base fallida (la cámara ve la base después de unir) | El P&P devuelve la tapa sobre su base y la suelta; alarma 8, aviso 6 y la celda pasa a REPOSO. Retirar la caja del punto de la base → Rearme → Inicio: se vuelve a fabricar |
| Botón que no se puede aceptar (Inicio sin Rearme o sin pedido, Rearme con emergencia, cargar pedido en Automático…) | Aviso en la HMI (`AVISO_CODIGO` %MW178, `AVISO_ACTIVO` %M235) que explica qué hacer; dura 6 s |
| Emergencia | Corta motores, cintas, brazos y P&P (queda donde está y suelta la ventosa); Stop a los centros. Soltar → REPOSO → Rearme: los centros terminan su pieza, la purga descarta lo que quedó a medias y la producción retoma lo que falta |

## Cómo regenerar

> **Nota:** los scripts de generación y de prueba que cita esta sección (`adecuar_escena.py`, `generar_xef.py`, `generar_docs.py`, `prueba_ciclo.py`) **no forman parte de esta entrega ni de este repositorio**. Se conserva la receta para documentar cómo se obtuvo el proyecto. El programa en sí está en [`PLC/CeldaFlexible_final.XEF`](../PLC/CeldaFlexible_final.XEF).


```
py -I fuentes\adecuar_escena.py proyecto2026-3.factoryio Factory_IO\proyecto2026-3_adecuada.factoryio
py -I fuentes\generar_xef.py
py -I fuentes\generar_docs.py
```

En Unity: Fichero → Abrir → `PLC\CeldaFlexible_final.XEF` → Generar → Regenerar todo el proyecto → PLC → Conectar → Transferir.

## Cómo probar en simulación

1. Unity: PLC → Inicializar → Ejecutar, y después **PLC → Desconectar**. Dejar **visible el panel del simulador**
   (icono del simulador en la bandeja → panel; que no quede tapado por Factory IO), si no el reloj del PLC va ~3 veces lento.
2. Factory IO: recargar la escena (Ctrl+O, miniatura, DISCARD) y Play a velocidad **1x**, sin pausar.
3. `cd fuentes` y `py -u prueba_ciclo.py VV AA AV VA nVV nAA nAV nVA` (canastas y cajas por canasta de cada combinación),
   p. ej. `py -u prueba_ciclo.py 2 2 2 2 1 1 1 1`.
