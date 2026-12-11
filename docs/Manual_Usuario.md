# Manual de usuario — Celda de Manufactura Flexible

Proyecto final ELEIN 2026-3 · PLC Schneider Modicon M340 (BMX P34 2020) · HMI Weintek MT8050i · Factory IO · Modbus TCP/IP

Versión 2 (26-11-2026): interfaz nueva de la HMI (portada, ventana de avisos y las cinco pantallas rediseñadas) y red
del grupo 192.168.106.x.

---

## 1. Qué hace la celda

La celda fabrica **cajas** (una base + una tapa) en cuatro combinaciones y las entrega en **cajas plásticas (canastas)** sobre
estivas, de 1 a 4 cajas por canasta, según el pedido que el operador carga en la HMI.

| Combinación (base – tapa) | Estación de despacho |
|---|---|
| Verde – Verde (VV) | 1 |
| Azul – Azul (AA) | 2 |
| Azul – Verde (AV) | 3 |
| Verde – Azul (VA) | 4 |

Recorrido: los emisores sueltan materia prima azul o verde → el sorter la manda al **Centro 1 (tapas)** o al **Centro 2 (bases)**
→ el **Pick & Place** une tapa y base → la cámara verifica la caja → un brazo la desvía a la canasta de su combinación.
La producción es continua: mientras una caja se ensambla, las piezas de la siguiente ya se están mecanizando.

## 2. Equipos y red

Todos los equipos se comunican por **Modbus TCP/IP** (puerto 502). El PLC es el servidor; la HMI y Factory IO son clientes.

| Equipo | IP en el laboratorio | En simulación |
|---|---|---|
| PLC M340 BMX P34 2020 | **192.168.106.10** | 127.0.0.1 (simulador de Unity) |
| HMI Weintek MT8050i | **192.168.106.20** | simulación on-line de EasyBuilder |
| PC con Factory IO y Unity | **192.168.106.30** | la misma PC |

Máscara 255.255.255.0, sin puerta de enlace. El tercer octeto (106) es el asignado a este grupo. Si cambia el grupo o el laboratorio, hay que cambiar las IP del PLC, de la HMI y de la PC.

## 3. Puesta en marcha

1. Encender el PLC (o el simulador de Unity con el programa cargado y en RUN).
2. Abrir la escena en Factory IO, conectar el driver *Modbus TCP/IP Client* a la IP del PLC y pulsar **Play** (velocidad 1×).
3. Encender la HMI (o la simulación on-line). Aparece la **PORTADA**; tocar **ENTRAR >>** para ir a INICIO.
4. La celda arranca en **REPOSO** (o en **EMERGENCIA** si el hongo está pulsado). Antes de producir siempre hay que
   pulsar **REARME**.

## 4. Pantallas de la HMI

### Barras comunes

Todas las pantallas comparten dos barras:

- **Barra superior** (amarilla y animada): título *CELDA FLEXIBLE*, **estado de la celda** (EMERGENCIA, REPOSO, REARME,
  LISTO, AUTOMÁTICO) y, a la derecha, el **indicador de alarmas**: dice *SIN ALARMAS* o parpadea en rojo cuando hay una
  alarma activa. Al tocarlo se abre la pantalla **ALARMAS**.
- **Barra inferior**: cuatro pestañas de neón, **INICIO · PEDIDO · PRODUCCIÓN · PLANTA**.

Los botones son placas con ícono: al pulsarlos se ven hundidos y cambian de brillo, así el operador sabe que el toque
llegó. El código pequeño de la esquina (CMD-01, ORD-01, ACK…) solo identifica el botón.

### 4.0 PORTADA (pantalla de arranque)

![PORTADA](capturas/0_portada.jpg)

Es la primera pantalla al encender la HMI. Muestra una ciudad de noche animada (lluvia, neón, vehículo volador), una
columna de datos y el rótulo *SYSTEM ONLINE*. La barra superior ya muestra el estado real del PLC (en la captura,
EMERGENCIA porque el paro estaba activo). **ENTRAR >>** lleva a INICIO. Todo el arte es original.

### 4.1 INICIO — arranque, parada y emergencia

![INICIO](capturas/1_inicio.jpg)

| Elemento | Qué hace |
|---|---|
| **INICIO** (verde) | Arranca la producción del pedido cargado. Solo funciona en LISTO y con un pedido válido |
| **PARADA** (ámbar) | Detiene la celda y la deja en REPOSO |
| **REARME** (cian) | Hace la limpieza integral y deja la celda en LISTO |
| **PARO EMERG.** (hongo rojo) | Pide confirmación y luego corta toda la potencia. Mientras la emergencia está activa, el botón se anima en rojo. Se vuelve a tocar para soltarlo |
| **RECONOCER** (magenta) | Reconoce las alarmas en el PLC |
| **AVANCE DEL PEDIDO** | Barra en %, canastas hechas / pedidas y cajas hechas / pedidas. El ícono giratorio indica que la celda trabaja |
| **LIMPIEZA (REARME)** | Paso de la limpieza en curso (*En espera* cuando no hay rearme). El ecualizador se mueve durante el rearme |

### 4.2 PEDIDO — terminal de pedido objetivo

![PEDIDO](capturas/2_pedido.jpg)

| Elemento | Qué hace |
|---|---|
| Fila por combinación (VV, AA, AV, VA) | Los dos círculos muestran los colores: base a la izquierda, tapa a la derecha |
| **CANASTAS** | Número de canastas a entregar (0–20). Tocar el campo y escribir con el teclado numérico |
| **CAJAS/CANASTA** | Cajas por canasta (1–4) |
| **CARGAR PEDIDO** | Envía el pedido al PLC. Solo se acepta en REPOSO o LISTO |
| **BORRAR PEDIDO** | Pone el pedido en cero |
| Indicadores | *PEDIDO CARGADO* (verde), *LISTO PARA INICIAR* (azul, el pedido es válido) o *PEDIDO INVÁLIDO* (rojo) |

Ejemplo de la captura: 2 canastas VV de 2 cajas + 1 canasta de 1 caja de AA, AV y VA = 7 cajas.

### 4.3 PRODUCCIÓN — gestión del pedido

![PRODUCCIÓN](capturas/3_produccion.jpg)

- **Tarjeta superior, por combinación**: cajas **PEDIDAS**, **DESPACH.** (despachadas), **FALTAN**, **CANASTAS**
  despachadas y cajas **EN CURSO** en la canasta actual.
- **Tarjeta inferior, por pieza** (tapa verde, tapa azul, base verde, base azul): pedidas, fabricadas, en proceso y faltan.

### 4.4 PLANTA — dashboard de operación

![PLANTA](capturas/4_planta.jpg)

Las lámparas están en gris cuando están apagadas, en verde cuando están en marcha o presentes y en rojo cuando hay error.

| Tarjeta | Qué muestra |
|---|---|
| **CENTRO 1 - TAPAS** / **CENTRO 2 - BASES** | MECANIZANDO, ERROR y piezas hechas por el centro |
| **CINTAS** | Emisores, sorter, alimentación de cada centro, salida de cada centro, ensamble y cámara |
| **PICK & PLACE** | TAPA OK y BASE OK (pieza lista en su punto), P&P EN REPOSO, cajas en proceso y ensambladas |
| **ESTACIONES (CAJA)** | E1 VV, E2 AA, E3 AV, E4 VA: se encienden cuando hay una caja plástica en la estación |

### 4.5 ALARMAS — historial y reconocimiento

![ALARMAS](capturas/5_alarmas.jpg)

Se abre con el indicador de alarmas de la barra superior. El visor de eventos muestra fecha, hora y mensaje de cada alarma:
**rojo** = activa, **ámbar** = reconocida, **verde** = volvió a la normalidad. Tocar una fila la reconoce en la HMI;
**RECONOCER** las reconoce en el PLC. En la captura no hay alarmas.

### 4.6 AVISO — ventana emergente

![AVISO](capturas/6_aviso.jpg)

Aparece sola, en cualquier pantalla, cuando el PLC tiene algo que explicar: por qué un botón no hizo nada, que el pedido
se cargó o que se completó. Se cierra sola a los 6 s o con **CERRAR**. El aviso 6 (unión fallida) se mantiene hasta el
Rearme. En la captura: se pulsó REARME con el paro de emergencia activo. La lista de avisos está en la sección 6.

## 5. Operación paso a paso

**Estados de la celda**

```
EMERGENCIA ──soltar paro──► REPOSO ──REARME──► REARME (limpieza) ──limpio──► LISTO ──INICIO + pedido──► AUTOMÁTICO
   ▲ (desde cualquier estado)   ▲   falla de limpieza o PARADA                      ▲      pedido completo      │
   └────────────────────────────┴──────────────────────────────────────────────────┴──────────────────────────┘
                                ▲            PARADA, falla de un centro o unión fallida                          │
                                └─────────────────────────────────────────────────────────────────────────────────┘
```

**Producir un pedido**

1. **PORTADA → ENTRAR >>.**
2. **INICIO → REARME.** La celda hace la limpieza integral: centros y Pick & Place a Home, purga de cintas, las piezas
   sobrantes van a una caja de descarte y se evacúa. El paso se ve en *LIMPIEZA (REARME)*. Al terminar queda en **LISTO**.
3. **PEDIDO.** Escribir canastas y cajas por canasta de cada combinación y pulsar **CARGAR PEDIDO**. Aparecen el aviso
   *Pedido cargado correctamente*, *PEDIDO CARGADO* y *LISTO PARA INICIAR*. Ejemplo: 2 canastas VV de 3 cajas = 6 cajas VV.
4. **INICIO → INICIO.** La celda pasa a **AUTOMÁTICO** y fabrica sola hasta completar el pedido; luego vuelve a LISTO y
   aparece el aviso *¡Pedido completado!*.
5. Seguir el avance en **PRODUCCIÓN** y el estado de las máquinas en **PLANTA**.

**Detener**

- **PARADA**: detiene la celda (REPOSO). Para continuar: REARME y luego INICIO. Las canastas ya despachadas se
  conservan y se vuelve a fabricar lo que faltaba.
- **PARO DE EMERGENCIA** (hongo del tablero o botón de la HMI): corta en el acto toda la potencia de motores, cintas,
  centros de mecanizado, brazos y Pick & Place. Para volver: soltar el paro → REARME → INICIO.
- **Selector del tablero en 1 (drenar)**: no entra más materia prima y se termina lo que ya está en camino.

## 6. Alarmas y avisos

**Alarmas** (bits `%M240–249`; se reconocen con RECONOCER o con REARME)

| N.º | Alarma | Qué hacer |
|---|---|---|
| 1 / 2 | Centro 1 / Centro 2 con error | La celda pasa a REPOSO. REARME (resetea el centro) e INICIO |
| 3 | Pieza perdida | Automático: la caja se vuelve a fabricar. Revisar la línea |
| 4 | Línea detenida 60 s | Automático: se relanza lo que falta |
| 5 | Pieza sin clasificar (fin de línea) | Revisar qué llegó al final de la línea |
| 6 | La limpieza no terminó | Retirar a mano lo que haya quedado en la línea y repetir REARME |
| 7 | La cámara no coincide con lo esperado | Revisar la caja en la canasta |
| 8 | Falla del Pick & Place o **unión fallida** | La celda se detiene sola: retirar la tapa y la base del punto de ensamble de la base, REARME e INICIO |
| 9 | Estación sin caja plástica | Revisar el emisor de cajas de esa estación |
| 10 | Pedido inválido | Corregir: canastas 0–20, cajas por canasta 1–4, al menos una canasta |

**Avisos** (`%MW178`, ventana AVISO; se cierran a los 6 s o con CERRAR)

| Código | Aviso |
|---|---|
| 1 | No se puede iniciar: primero presione REARME |
| 2 | No se puede iniciar: cargue un pedido válido |
| 3 | El pedido ya está completo: cargue uno nuevo |
| 4 | Emergencia activa: suelte el paro y presione REARME |
| 5 | No hace falta rearmar: la celda ya está lista |
| 6 | Unión fallida: retire la caja del punto de la base y presione REARME (se mantiene hasta el Rearme) |
| 7 | Espere: limpieza en curso |
| 8 | ¡Pedido completado! |
| 9 | El pedido solo se carga o borra en REPOSO o LISTO |
| 10 | Pedido inválido |
| 11 | Pedido cargado correctamente |

## 7. Prueba en el laboratorio

Hay versiones de laboratorio listas: `CeldaFlexible_LAB.stu` (CPU BMX P34 2020 configurada en versión 02.10, que se
acepta en cualquier PLC con firmware 2.10 o superior; red Ethernet_1 con IP 192.168.106.10, máscara 255.255.255.0,
FTP/HTTP habilitados como exige esa versión; modo estándar; generado con 0 errores y 0 advertencias) y
`CeldaFlexible_HMI_LAB` (la HMI ya apunta al PLC 192.168.106.10).

1. Cablear PLC, HMI y PC al mismo switch. Poner la IP del PC en 192.168.106.30 / 255.255.255.0.
2. **Unity**: abrir `CeldaFlexible_LAB.stu`, conectar el PLC por **USB** (PLC › Conectar), Transferir (Ctrl+L) y
   Ejecutar. Con eso la CPU toma la IP 192.168.106.10. Desde ahí también se puede conectar por Ethernet:
   PLC › Establecer dirección › TCPIP 192.168.106.10.
3. Comprobar la red desde el PC: `ping 192.168.106.10` y `python tools/probar_conexion.py` (lee el estado del PLC por
   Modbus).
4. **HMI**: en EasyBuilder abrir `CeldaFlexible_HMI_LAB.mtp` y Descargar (F7) al MT8050i por Ethernet o cable USB
   (el `.xob` compilado ya está junto al `.mtp`; para un pendrive: Herramientas › Compilar todo para Descarga a
   Unidad USB). En la pantalla del MT8050i fijar su IP en 192.168.106.20 (Ajustes del sistema,
   clave 111111).
5. **Factory IO**: Drivers › Modbus TCP/IP Client › Host 192.168.106.10, puerto 502 › CONNECT › Play 1×.
6. Prueba funcional: ENTRAR › REARME (queda LISTO) › PEDIDO 1 canasta de 1 caja de cada combinación › CARGAR PEDIDO ›
   INICIO. Debe terminar con 4/4 canastas, *¡Pedido completado!* y sin alarmas (unos 5,5 min).
7. Probar la emergencia: PARO EMERG. a mitad del pedido (todo se detiene), soltar, REARME, INICIO: termina lo que faltaba.

## 8. Mapa de registros Modbus

Direcciones del PLC M340: bit `%Mn` = coil *n* (0x *n*), palabra `%MWn` = holding register *n* (4x *n*), base 0.
Los valores analógicos van en V × 100 (8,0 V = 800). Mapa completo, variable por variable: `Mapa_IO_Modbus.md`.

**Factory IO ↔ PLC**

| Rango | Contenido | Sentido |
|---|---|---|
| `%M0–%M32` (coils 0–32) | 33 sensores: tablero (`%M0` paro NC, `%M1` inicio, `%M2` parada NC, `%M3` rearme, `%M4` selector), barreras, centros, Pick & Place, estivas `%M28–31` | Factory IO → PLC |
| `%M100–%M164` | 65 actuadores: cintas, emisores, sorter, centros, posicionadores, cuchilla, brazos, cajas plásticas, rodillos, removers, luces | PLC → Factory IO |
| `%MW0–%MW7` | Cámaras (`%MW0` clasificación, `%MW1` punto de la tapa, `%MW2` punto de la base), avance de cada centro (`%MW3–4`) y posición X/Y/Z del Pick & Place (`%MW5–7`) | Factory IO → PLC |
| `%MW20–%MW29` | Displays (`%MW20` tapas, `%MW21` bases, `%MW22` cajas, `%MW23` estado, `%MW24` canastas), consignas X/Y/Z y velocidades | PLC → Factory IO |

**HMI ↔ PLC**

| Dirección | Contenido | Sentido |
|---|---|---|
| `%M200–%M206` | Comandos: 200 Inicio, 201 Parada, 202 Rearme, 203 Emergencia (alterno), 204 Reconocer, 205 Cargar pedido, 206 Borrar pedido | HMI → PLC |
| `%M220–%M232` | Estados: 220 Emergencia, 221 Reposo, 222 Rearme, 223 Listo, 224 Automático, 225 pedido cargado, 226 pedido válido, 227 pedido completo, 228 alarma activa, 229 en marcha, 230 limpieza, 231 tapa lista, 232 base lista | PLC → HMI |
| `%M233–%M235` | 233 Pick & Place en reposo, 234 unión fallida, 235 aviso activo (abre la ventana AVISO) | PLC → HMI |
| `%M240–%M249` | Alarmas 1 a 10 | PLC → HMI |
| `%MW100–%MW103` | Canastas pedidas VV, AA, AV, VA (0–20) | HMI → PLC |
| `%MW104–%MW107` | Cajas por canasta VV, AA, AV, VA (1–4) | HMI → PLC |
| `%MW110–%MW123` | 110 estado (1 Emergencia … 5 Automático), 111 paso de limpieza, 112 avance %, 113/114 canastas pedidas/hechas, 115/116 cajas pedidas/hechas, 117 código de alarma, 118 destino, 119 cámara, 120 cajas en proceso, 121/122 piezas de cada centro, 123 cajas ensambladas | PLC → HMI |
| `%MW130–%MW149` | Base de datos por combinación (VV, AA, AV, VA): 130–133 pedidas, 134–137 despachadas, 138–141 faltan, 142–145 canastas despachadas, 146–149 cajas en la canasta actual | PLC → HMI |
| `%MW150–%MW165` | Por pieza (tapa verde, tapa azul, base verde, base azul): 150–153 pedidas, 154–157 fabricadas, 158–161 en proceso, 162–165 faltan | PLC → HMI |
| `%MW178` | Código de aviso (sección 6) | PLC → HMI |
| `%MW124–127`, `%MW166–177` | Diagnóstico (pasos internos y contadores de la alimentación) | PLC → HMI |
| `%MW180–%MW191` | Posiciones del Pick & Place (editables) | HMI ↔ PLC |
