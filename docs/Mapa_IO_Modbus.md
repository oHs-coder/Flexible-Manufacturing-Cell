# Mapa de E/S y registros Modbus — Celda de Manufactura Flexible

PLC M340 BMX P34 2020 = **servidor Modbus TCP** (puerto 502). Factory IO y la HMI son clientes.
En el M340: coil *i* = `%Mi`, holding register *i* = `%MWi`. Los valores analógicos van en **V × 100** (8.0 V = 800).

Factory IO (driver *Modbus TCP/IP Client*): servidor 127.0.0.1 en simulación (en el laboratorio, la IP del PLC), Slave ID 0.
Sensores → coils desde 0 · actuadores ← entradas discretas desde 100 · entradas numéricas → holding desde 0 · salidas numéricas ← holding desde 20.

Los sensores `SR_…` son barreras retrorreflectivas: Factory IO entrega **1 = haz libre**; la sección LD `MODOS` los invierte en `S_…` (1 = hay pieza).

## Sensores de Factory IO (Factory IO escribe, coils 0…)

| Dirección | Variable | Tipo | Descripción |
|---|---|---|---|
| `%M0` | `E_PARO_EMERG` | EBOOL | Paro de emergencia (NC: 1 = liberado) |
| `%M1` | `PB_INICIO` | EBOOL | Pulsador Inicio (tablero) |
| `%M2` | `PB_PARADA` | EBOOL | Pulsador Parada (tablero, NC: 1 = sin pulsar) |
| `%M3` | `PB_REARME` | EBOOL | Pulsador Rearme (tablero) |
| `%M4` | `SEL_DRENAR` | EBOOL | Selector en 1: drenar (no entra mas materia prima) |
| `%M5` | `SEL_NORMAL` | EBOOL | Selector en 0: produccion normal |
| `%M6` | `S_EMITIDO` | EBOOL | Pieza recien emitida en cinta de emisores |
| `%M7` | `SR_ENT_SORTER` | EBOOL | Barrera entrada del sorter (1 = libre) |
| `%M8` | `SR_ENT_MC1` | EBOOL | Barrera entrada Centro 1 (1 = libre) |
| `%M9` | `SR_ENT_MC2` | EBOOL | Barrera entrada Centro 2 (1 = libre) |
| `%M10` | `MC1_OCUPADO` | EBOOL | Centro 1 mecanizando |
| `%M11` | `MC1_ERROR` | EBOOL | Centro 1 con error |
| `%M12` | `MC1_ABIERTO` | EBOOL | Puerta del Centro 1 abierta |
| `%M13` | `MC2_OCUPADO` | EBOOL | Centro 2 mecanizando |
| `%M14` | `MC2_ERROR` | EBOOL | Centro 2 con error |
| `%M15` | `MC2_ABIERTO` | EBOOL | Puerta del Centro 2 abierta |
| `%M16` | `SR_SAL_MC1` | EBOOL | Barrera salida Centro 1 (1 = libre) |
| `%M17` | `SR_SAL_MC2` | EBOOL | Barrera salida Centro 2 (1 = libre) |
| `%M18` | `POS_TAPA_LIM` | EBOOL | Posicionador de tapa: tope arriba |
| `%M19` | `POS_TAPA_SUJ` | EBOOL | Posicionador de tapa: pieza sujeta |
| `%M20` | `POS_BASE_LIM` | EBOOL | Posicionador de base: tope arriba |
| `%M21` | `POS_BASE_SUJ` | EBOOL | Posicionador de base: pieza sujeta |
| `%M22` | `PP_DETECTA` | EBOOL | Pick & Place: pieza bajo la ventosa |
| `%M23` | `PP_C_LIM` | EBOOL | Pick & Place: limite de giro C |
| `%M24` | `S_SAL_ENSAMBLE` | EBOOL | Caja ensamblada saliendo (cinta 2M 6) |
| `%M25` | `S_CUCHILLA` | EBOOL | Caja detenida en la cuchilla bajo la camara |
| `%M26` | `SR_DESC12` | EBOOL | Barrera brazos 1-2 (1 = libre) |
| `%M27` | `SR_DESC34` | EBOOL | Barrera brazos 3-4 (1 = libre) |
| `%M28` | `S_ESTIBA1` | EBOOL | Caja plastica presente en estacion 1 |
| `%M29` | `S_ESTIBA2` | EBOOL | Caja plastica presente en estacion 2 |
| `%M30` | `S_ESTIBA3` | EBOOL | Caja plastica presente en estacion 3 |
| `%M31` | `S_ESTIBA4` | EBOOL | Caja plastica presente en estacion 4 |
| `%M32` | `S_FIN_LINEA` | EBOOL | Pieza llego al final de la linea (no clasificada) |

## Actuadores de Factory IO (Factory IO lee, desde 100)

| Dirección | Variable | Tipo | Descripción |
|---|---|---|---|
| `%M100` | `MC1_TAPAS` | EBOOL | Centro 1: 1 = fabrica tapa |
| `%M101` | `MC1_START` | EBOOL | Centro 1: arranque |
| `%M102` | `MC1_STOP` | EBOOL | Centro 1: parada |
| `%M103` | `MC1_RESET` | EBOOL | Centro 1: reset |
| `%M104` | `MC2_TAPAS` | EBOOL | Centro 2: 1 = tapa, 0 = base |
| `%M105` | `MC2_START` | EBOOL | Centro 2: arranque |
| `%M106` | `MC2_STOP` | EBOOL | Centro 2: parada |
| `%M107` | `MC2_RESET` | EBOOL | Centro 2: reset |
| `%M108` | `EM_VERDE` | EBOOL | Emisor de materia prima verde |
| `%M109` | `EM_AZUL` | EBOOL | Emisor de materia prima azul |
| `%M110` | `C_EMISORES` | EBOOL | Cinta de los emisores |
| `%M111` | `SORT_IZQ` | EBOOL | Sorter: girar a la izquierda (Centro 2) |
| `%M112` | `SORT_DER` | EBOOL | Sorter: girar a la derecha (Centro 1) |
| `%M113` | `SORT_AVANCE` | EBOOL | Sorter: ruedas en marcha |
| `%M114` | `C_ALIM2_A` | EBOOL | Cinta sorter -> Centro 2 (tramo 1) |
| `%M115` | `C_ALIM2_B` | EBOOL | Cinta sorter -> Centro 2 (tramo 2) |
| `%M116` | `C_ALIM1_A` | EBOOL | Cinta sorter -> Centro 1 (tramo 1) |
| `%M117` | `C_ALIM1_B` | EBOOL | Cinta sorter -> Centro 1 (tramo 2) |
| `%M118` | `C_SAL1_A` | EBOOL | Salida Centro 1 (tramo 1) |
| `%M119` | `C_SAL1_B` | EBOOL | Salida Centro 1 (tramo 2, hasta ensamble) |
| `%M120` | `C_SAL2_A` | EBOOL | Salida Centro 2 (tramo 1) |
| `%M121` | `C_SAL2_B` | EBOOL | Salida Centro 2 (tramo 2, hasta ensamble) |
| `%M122` | `POS_TAPA_SUBIR` | EBOOL | Posicionador de tapa: subir tope |
| `%M123` | `POS_TAPA_SUJETAR` | EBOOL | Posicionador de tapa: sujetar |
| `%M124` | `POS_BASE_SUBIR` | EBOOL | Posicionador de base: subir tope |
| `%M125` | `POS_BASE_SUJETAR` | EBOOL | Posicionador de base: sujetar |
| `%M126` | `PP_AGARRAR` | EBOOL | Pick & Place: ventosa |
| `%M127` | `PP_GIRO_C` | EBOOL | Pick & Place: giro C |
| `%M128` | `C_ENSAMBLE` | EBOOL | Cinta de salida del ensamble |
| `%M129` | `C_INCLINADA` | EBOOL | Cinta inclinada |
| `%M130` | `C_CURVA` | EBOOL | Cinta curva |
| `%M131` | `C_ELEVADA` | EBOOL | Cinta elevada |
| `%M132` | `C_VISION` | EBOOL | Cinta de la camara |
| `%M133` | `CUCHILLA` | EBOOL | Cuchilla de parada bajo la camara (1 = arriba) |
| `%M134` | `C_BRAZOS12` | EBOOL | Cinta de brazos 1 y 2 |
| `%M135` | `C_BRAZOS34` | EBOOL | Cinta de brazos 3 y 4 |
| `%M136` | `BR1_GIRO` | EBOOL | Brazo 1 (estacion V-V): girar |
| `%M137` | `BR1_BANDA` | EBOOL | Brazo 1: banda |
| `%M138` | `BR1_BANDA_R` | EBOOL | Brazo 1: banda reversa |
| `%M139` | `BR2_GIRO` | EBOOL | Brazo 2 (estacion A-A): girar |
| `%M140` | `BR2_BANDA` | EBOOL | Brazo 2: banda |
| `%M141` | `BR2_BANDA_R` | EBOOL | Brazo 2: banda reversa |
| `%M142` | `BR3_GIRO` | EBOOL | Brazo 3 (estacion A-V): girar |
| `%M143` | `BR3_BANDA` | EBOOL | Brazo 3: banda |
| `%M144` | `BR3_BANDA_R` | EBOOL | Brazo 3: banda reversa |
| `%M145` | `BR4_GIRO` | EBOOL | Brazo 4 (estacion V-A): girar |
| `%M146` | `BR4_BANDA` | EBOOL | Brazo 4: banda |
| `%M147` | `BR4_BANDA_R` | EBOOL | Brazo 4: banda reversa |
| `%M148` | `C_EST2` | EBOOL | Cinta de la rampa, estacion 2 |
| `%M149` | `C_EST3` | EBOOL | Cinta de la rampa, estacion 3 |
| `%M150` | `C_EST4` | EBOOL | Cinta de la rampa, estacion 4 |
| `%M151` | `EM_CAJA1` | EBOOL | Emisor de caja plastica + estiba, estacion 1 |
| `%M152` | `EM_CAJA2` | EBOOL | Emisor de caja plastica + estiba, estacion 2 |
| `%M153` | `EM_CAJA3` | EBOOL | Emisor de caja plastica + estiba, estacion 3 |
| `%M154` | `EM_CAJA4` | EBOOL | Emisor de caja plastica + estiba, estacion 4 |
| `%M155` | `ROD1` | EBOOL | Rodillos de salida, estacion 1 |
| `%M156` | `ROD2` | EBOOL | Rodillos de salida, estacion 2 |
| `%M157` | `ROD4` | EBOOL | Rodillos de salida, estacion 4 |
| `%M158` | `REM1` | EBOOL | Retira canasta despachada, estacion 1 |
| `%M159` | `REM2` | EBOOL | Retira canasta despachada, estacion 2 |
| `%M160` | `REM3` | EBOOL | Retira canasta despachada, estacion 3 |
| `%M161` | `REM4` | EBOOL | Retira canasta despachada, estacion 4 |
| `%M162` | `L_INICIO` | EBOOL | Luz del pulsador Inicio |
| `%M163` | `L_PARADA` | EBOOL | Luz del pulsador Parada |
| `%M164` | `L_REARME` | EBOOL | Luz del pulsador Rearme |

## Entradas numéricas de Factory IO (holding 0…)

| Dirección | Variable | Tipo | Descripción |
|---|---|---|---|
| `%MW0` | `VIS_SORTER` | INT | Camara de clasificacion (codigo de pieza) |
| `%MW1` | `VIS_TAPA` | INT | Camara sobre el punto de ensamble de la tapa (presencia y color) |
| `%MW2` | `VIS_BASE` | INT | Camara sobre el punto de ensamble de la base (presencia y color) |
| `%MW3` | `MC1_PROGRESO` | INT | Avance del mecanizado Centro 1 (%) |
| `%MW4` | `MC2_PROGRESO` | INT | Avance del mecanizado Centro 2 (%) |
| `%MW5` | `PP_X_POS` | INT | Pick & Place: posicion X (V x 100) |
| `%MW6` | `PP_Y_POS` | INT | Pick & Place: posicion Y (V x 100) |
| `%MW7` | `PP_Z_POS` | INT | Pick & Place: posicion Z (V x 100) |

## Salidas numéricas a Factory IO (holding 20…)

| Dirección | Variable | Tipo | Descripción |
|---|---|---|---|
| `%MW20` | `DSP_TAPAS` | INT | Display junto al Centro 1: tapas fabricadas |
| `%MW21` | `DSP_BASES` | INT | Display junto al Centro 2: bases fabricadas |
| `%MW22` | `DSP_CAJAS` | INT | Display tablero: cajas ensambladas |
| `%MW23` | `DSP_ESTADO` | INT | Display tablero: estado (1..5) o codigo de alarma |
| `%MW24` | `DSP_CANASTAS` | INT | Display tablero: canastas despachadas |
| `%MW25` | `PP_X_SP` | INT | Pick & Place: consigna X (V x 100) |
| `%MW26` | `PP_Y_SP` | INT | Pick & Place: consigna Y (V x 100) |
| `%MW27` | `PP_Z_SP` | INT | Pick & Place: consigna Z (V x 100) |
| `%MW28` | `C_EST1_VEL` | INT | Cinta de la rampa estacion 1 (analogica, V x 100) |
| `%MW29` | `ROD3_VEL` | INT | Rodillos estacion 3 (analogicos, V x 100) |

## HMI: bits (comandos %M200…, estados %M220…, alarmas %M240…)

| Dirección | Variable | Tipo | Descripción |
|---|---|---|---|
| `%M200` | `HMI_INICIO` | EBOOL | HMI: Boton Inicio (momentaneo) |
| `%M201` | `HMI_PARADA` | EBOOL | HMI: Boton Parada (momentaneo) |
| `%M202` | `HMI_REARME` | EBOOL | HMI: Boton Rearme (momentaneo) |
| `%M203` | `HMI_EMERG` | EBOOL | HMI: Emergencia desde HMI (1 = activa) |
| `%M204` | `HMI_RECONOCER` | EBOOL | HMI: Reconocer alarmas (momentaneo) |
| `%M205` | `HMI_CARGAR` | EBOOL | HMI: Cargar pedido (momentaneo) |
| `%M206` | `HMI_BORRAR` | EBOOL | HMI: Borrar pedido (momentaneo) |
| `%M220` | `ST_EMERG` | EBOOL | Estado Emergencia |
| `%M221` | `ST_REPOSO` | EBOOL | Estado Reposo |
| `%M222` | `ST_REARME` | EBOOL | Estado Rearme (limpieza) |
| `%M223` | `ST_LISTO` | EBOOL | Estado Listo |
| `%M224` | `ST_AUTO` | EBOOL | Estado Automatico |
| `%M225` | `PEDIDO_ACTIVO` | EBOOL | Hay pedido cargado |
| `%M226` | `PEDIDO_VALIDO` | EBOOL | Pedido valido para iniciar |
| `%M227` | `PEDIDO_COMPLETO` | EBOOL | Pedido terminado (ultima canasta despachada) |
| `%M228` | `ALARMA_ACTIVA` | EBOOL | Hay alguna alarma |
| `%M229` | `MARCHA` | EBOOL | Planta en movimiento (Auto o Rearme) |
| `%M230` | `PURGA` | EBOOL | Limpieza en curso (accion del Grafcet REARME) |
| `%M231` | `TAPA_LISTA` | EBOOL | Tapa sujeta en el ensamble |
| `%M232` | `BASE_LISTA` | EBOOL | Base sujeta en el ensamble |
| `%M233` | `HMI_E_ESPERA` | EBOOL | Diagnostico: Pick & Place en reposo (paso E_ESPERA) |
| `%M234` | `UNION_FALLIDA` | EBOOL | Union tapa+base fallida: celda detenida, retirar la caja del punto de la base y Rearme |
| `%M235` | `AVISO_ACTIVO` | EBOOL | Hay un aviso para el operador (abre la ventana emergente de la HMI) |
| `%M240` | `AL_MC1_ERROR` | EBOOL | Alarma 1: Centro 1 con error |
| `%M241` | `AL_MC2_ERROR` | EBOOL | Alarma 2: Centro 2 con error |
| `%M242` | `AL_PIEZA_PERDIDA` | EBOOL | Alarma 3: pieza perdida (se vuelve a fabricar) |
| `%M243` | `AL_ESTANCADO` | EBOOL | Alarma 4: linea detenida 60 s, se relanzo lo que falta |
| `%M244` | `AL_NO_CLASIF` | EBOOL | Alarma 5: pieza sin clasificar |
| `%M245` | `AL_LIMPIEZA` | EBOOL | Alarma 6: la limpieza no termino |
| `%M246` | `AL_VISION` | EBOOL | Alarma 7: la camara no coincide con la tapa esperada |
| `%M247` | `AL_PP` | EBOOL | Alarma 8: falla del Pick & Place (union tapa+base fallida o no llega a la posicion) |
| `%M248` | `AL_ESTACION` | EBOOL | Alarma 9: estacion sin caja plastica |
| `%M249` | `AL_PEDIDO_INV` | EBOOL | Alarma 10: pedido invalido |

## HMI: palabras (pedido %MW100…, datos %MW110…, base de datos %MW130…, parámetros del Pick & Place %MW180…)

| Dirección | Variable | Tipo | Descripción |
|---|---|---|---|
| `%MW100` | `HMI_CAN_VV` | INT | HMI pedido: Canastas Verde-Verde (0..20) |
| `%MW101` | `HMI_CAN_AA` | INT | HMI pedido: Canastas Azul-Azul (0..20) |
| `%MW102` | `HMI_CAN_AV` | INT | HMI pedido: Canastas Azul-Verde (0..20) |
| `%MW103` | `HMI_CAN_VA` | INT | HMI pedido: Canastas Verde-Azul (0..20) |
| `%MW104` | `HMI_CXC_VV` | INT | HMI pedido: Cajas por canasta V-V (1..4) |
| `%MW105` | `HMI_CXC_AA` | INT | HMI pedido: Cajas por canasta A-A (1..4) |
| `%MW106` | `HMI_CXC_AV` | INT | HMI pedido: Cajas por canasta A-V (1..4) |
| `%MW107` | `HMI_CXC_VA` | INT | HMI pedido: Cajas por canasta V-A (1..4) |
| `%MW110` | `ESTADO` | INT | 1 Emergencia 2 Reposo 3 Rearme 4 Listo 5 Automatico |
| `%MW111` | `HMI_PASO_REARME` | INT | Rearme: 1 home 2 purga 3 evacuar 4 fin 9 falla |
| `%MW112` | `AVANCE_PCT` | INT | Avance del pedido en % |
| `%MW113` | `CANASTAS_TOTAL` | INT | Canastas pedidas |
| `%MW114` | `CANASTAS_HECHAS` | INT | Canastas despachadas |
| `%MW115` | `CAJAS_TOTAL` | INT | Cajas pedidas |
| `%MW116` | `CAJAS_HECHAS` | INT | Cajas puestas en canastas |
| `%MW117` | `ALARMA_CODIGO` | INT | Codigo de la alarma activa |
| `%MW118` | `DESTINO_HMI` | INT | Estacion a la que va la caja en la camara |
| `%MW119` | `VIS_ULTIMO` | INT | Ultimo codigo de la camara |
| `%MW120` | `HMI_WIP` | INT | Cajas en proceso |
| `%MW121` | `HMI_MC1_PIEZAS` | INT | Piezas hechas por el Centro 1 |
| `%MW122` | `HMI_MC2_PIEZAS` | INT | Piezas hechas por el Centro 2 |
| `%MW123` | `ENSAMBLADAS` | INT | Cajas ensambladas |
| `%MW124` | `HMI_DSP_PASO` | INT | Diagnostico: Paso del despacho |
| `%MW125` | `HMI_ALI_PASO` | INT | Diagnostico: Paso de la alimentacion |
| `%MW126` | `HMI_FD_N` | INT | Diagnostico: Cajas en camino a la camara |
| `%MW127` | `HMI_SORT_PASO` | INT | Diagnostico: Paso del sorter |
| `%MW130` | `HMI_REQ_VV` | INT | VV: cajas pedidas |
| `%MW131` | `HMI_REQ_AA` | INT | AA: cajas pedidas |
| `%MW132` | `HMI_REQ_AV` | INT | AV: cajas pedidas |
| `%MW133` | `HMI_REQ_VA` | INT | VA: cajas pedidas |
| `%MW134` | `HMI_DESP_VV` | INT | VV: cajas despachadas |
| `%MW135` | `HMI_DESP_AA` | INT | AA: cajas despachadas |
| `%MW136` | `HMI_DESP_AV` | INT | AV: cajas despachadas |
| `%MW137` | `HMI_DESP_VA` | INT | VA: cajas despachadas |
| `%MW138` | `HMI_FALTA_VV` | INT | VV: cajas que faltan |
| `%MW139` | `HMI_FALTA_AA` | INT | AA: cajas que faltan |
| `%MW140` | `HMI_FALTA_AV` | INT | AV: cajas que faltan |
| `%MW141` | `HMI_FALTA_VA` | INT | VA: cajas que faltan |
| `%MW142` | `HMI_CANH_VV` | INT | VV: canastas despachadas |
| `%MW143` | `HMI_CANH_AA` | INT | AA: canastas despachadas |
| `%MW144` | `HMI_CANH_AV` | INT | AV: canastas despachadas |
| `%MW145` | `HMI_CANH_VA` | INT | VA: canastas despachadas |
| `%MW146` | `HMI_ENCAN_VV` | INT | VV: cajas en la canasta actual |
| `%MW147` | `HMI_ENCAN_AA` | INT | AA: cajas en la canasta actual |
| `%MW148` | `HMI_ENCAN_AV` | INT | AV: cajas en la canasta actual |
| `%MW149` | `HMI_ENCAN_VA` | INT | VA: cajas en la canasta actual |
| `%MW150` | `PZ_PED_TV` | INT | tapa verde: pedidas |
| `%MW151` | `PZ_PED_TA` | INT | tapa azul: pedidas |
| `%MW152` | `PZ_PED_BV` | INT | base verde: pedidas |
| `%MW153` | `PZ_PED_BA` | INT | base azul: pedidas |
| `%MW154` | `PZ_FAB_TV` | INT | tapa verde: fabricadas |
| `%MW155` | `PZ_FAB_TA` | INT | tapa azul: fabricadas |
| `%MW156` | `PZ_FAB_BV` | INT | base verde: fabricadas |
| `%MW157` | `PZ_FAB_BA` | INT | base azul: fabricadas |
| `%MW158` | `PZ_PROC_TV` | INT | tapa verde: en proceso |
| `%MW159` | `PZ_PROC_TA` | INT | tapa azul: en proceso |
| `%MW160` | `PZ_PROC_BV` | INT | base verde: en proceso |
| `%MW161` | `PZ_PROC_BA` | INT | base azul: en proceso |
| `%MW162` | `PZ_FALTA_TV` | INT | tapa verde: faltan |
| `%MW163` | `PZ_FALTA_TA` | INT | tapa azul: faltan |
| `%MW164` | `PZ_FALTA_BV` | INT | base verde: faltan |
| `%MW165` | `PZ_FALTA_BA` | INT | base azul: faltan |
| `%MW166` | `HMI_EST1` | INT | Diagnostico: estado estacion 1 |
| `%MW167` | `HMI_EST2` | INT | Diagnostico: estado estacion 2 |
| `%MW168` | `HMI_EST3` | INT | Diagnostico: estado estacion 3 |
| `%MW169` | `HMI_EST4` | INT | Diagnostico: estado estacion 4 |
| `%MW170` | `CNT_PV` | INT | Diagnostico: pulsos emisor verde |
| `%MW171` | `CNT_PA` | INT | Diagnostico: pulsos emisor azul |
| `%MW172` | `CNT_EMIT` | INT | Diagnostico: piezas vistas en S_EMITIDO |
| `%MW173` | `CNT_DER` | INT | Diagnostico: piezas desviadas a la derecha (tapas) |
| `%MW174` | `CNT_IZQ` | INT | Diagnostico: piezas desviadas a la izquierda (bases) |
| `%MW175` | `CNT_SINRUTA` | INT | Diagnostico: piezas que llegaron al sorter sin ruta |
| `%MW176` | `CNT_ENT1` | INT | Diagnostico: piezas que entraron al Centro 1 |
| `%MW177` | `CNT_ENT2` | INT | Diagnostico: piezas que entraron al Centro 2 |
| `%MW178` | `AVISO_CODIGO` | INT | Aviso: 1 falta Rearme 2 sin pedido valido 3 pedido ya completo 4 emergencia activa 5 Rearme no necesario 6 union fallida 7 limpieza en curso 8 pedido completado 9 pedido solo en Reposo/Listo 10 pedido invalido 11 pedido cargado |
| `%MW180` | `PP_Z_TRANS` | INT | Pick & Place: Z de transito (2.0) |
| `%MW181` | `PP_TAPA_X` | INT | Pick & Place: Tomar tapa X (8.0) |
| `%MW182` | `PP_TAPA_Y` | INT | Pick & Place: Tomar tapa Y (1.4) |
| `%MW183` | `PP_TAPA_Z` | INT | Pick & Place: Tomar tapa Z (8.0) |
| `%MW184` | `PP_BASE_X` | INT | Pick & Place: Unir en base X (2.7) |
| `%MW185` | `PP_BASE_Y` | INT | Pick & Place: Unir en base Y (1.4) |
| `%MW186` | `PP_BASE_Z` | INT | Pick & Place: Unir en base Z (8.0) |
| `%MW187` | `PP_SAL_X` | INT | Pick & Place: Dejar caja X (5.0) |
| `%MW188` | `PP_SAL_Y` | INT | Pick & Place: Dejar caja Y (10) |
| `%MW189` | `PP_SAL_Z` | INT | Pick & Place: Dejar caja Z (7.0) |
| `%MW190` | `PP_BASE_SOLA_Z` | INT | Pick & Place: Tomar base suelta Z (limpieza) |
| `%MW191` | `PP_TOL` | INT | Pick & Place: Tolerancia de posicion |

## Códigos

- `ESTADO` (%MW110): 1 Emergencia · 2 Reposo · 3 Rearme · 4 Listo · 5 Automático.
- Display del tablero `DSP_ESTADO`: el estado, o 100 + código de alarma.
- `ALARMA_CODIGO` (%MW117): 1 Centro 1 con error · 2 Centro 2 con error · 3 pieza perdida · 4 línea detenida (se relanza lo que falta) · 5 pieza sin clasificar · 6 limpieza no terminó · 7 la cámara no coincide · 8 falla del Pick & Place (unión tapa + base fallida o no llega a la posición) · 9 estación sin caja · 10 pedido inválido.
- Cámaras (`VIS_…`): 1 materia prima azul · 2 tapa azul · 3 base azul · 4 materia prima verde · 5 tapa verde · 6 base verde.
- Combinaciones (base primero): 1 Verde‑Verde (estación 1) · 2 Azul‑Azul (estación 2) · 3 Azul‑Verde (estación 3) · 4 Verde‑Azul (estación 4).
