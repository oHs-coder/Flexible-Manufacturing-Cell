# HMI Weintek MT8050i / MT6050i (480 × 272) — Celda de Manufactura Flexible

Proyecto EasyBuilder8000: `HMI/CeldaFlexible_HMI.mtp`.

## Conexión

| | Simulación (esta PC) | Laboratorio |
|---|---|---|
| PLC | Simulador de Unity, 127.0.0.1:502 | BMX P34 2020, 192.168.XX.YY:502 |
| Driver del HMI | MODBUS TCP/IP (direcciones base 0) | igual |
| Prueba | Simulación en línea de EasyBuilder8000 | descargar el proyecto al MT8050i por Ethernet o USB |

Para pasar al laboratorio solo se cambia la IP del PLC (Parámetros del sistema → Lista de dispositivos)
y la IP propia del HMI (Parámetros del sistema → Sistema del HMI → Red). XX = tercer octeto de la red del grupo (106 en este proyecto).

Correspondencia de direcciones (driver Modbus base 0): `%Mn` = bit `0x n`, `%MWn` = palabra `4x n`.

## Estilo

La HMI v2 usa un estilo neón: barra superior amarilla y animada, pestañas de neón en la barra inferior, botones como placas con ícono y una portada de ciudad nocturna (ver las capturas en `capturas/` y el `Manual_Usuario.md`). Colores de estado: verde = automático/en marcha, ámbar = rearme/aviso, rojo = emergencia/alarma, gris = reposo. Las combinaciones se muestran con dos círculos de color: base a la izquierda, tapa a la derecha.

> La paleta del primer diseño (fondo azul oscuro y tarjetas gris pizarra) fue reemplazada en la versión 2 y ya no corresponde a las capturas.

## Ventana común (WINDOW_004)

- Barra superior (alto 30): título "CELDA FLEXIBLE", estado del sistema (texto según `%MW110`), campana de alarma
  parpadeante (`%M228`) y hora.
- Barra inferior (alto 34): 4 pestañas — INICIO · PEDIDO · PRODUCCIÓN · PLANTA.

## 10 · INICIO (inicio de proceso y emergencia)

- Indicador grande del estado (`%MW110`: 1 EMERGENCIA, 2 REPOSO, 3 REARME, 4 LISTO, 5 AUTOMÁTICO).
- Paso de la limpieza durante el rearme (`%MW111`).
- Botones: INICIO (`%M200`, momentáneo, verde), PARADA (`%M201`, momentáneo, ámbar), REARME (`%M202`, momentáneo, azul),
  RECONOCER ALARMAS (`%M204`).
- PARO DE EMERGENCIA (`%M203`, alterno, rojo grande, con confirmación).
- Avance del pedido: barra `%MW112` (%), canastas `%MW114`/`%MW113`, cajas `%MW116`/`%MW115`.

## 11 · PEDIDO (terminal de pedido objetivo)

| Combinación | Canastas (0–20) | Cajas por canasta (1–4) |
|---|---|---|
| VV | `%MW100` | `%MW104` |
| AA | `%MW101` | `%MW105` |
| AV | `%MW102` | `%MW106` |
| VA | `%MW103` | `%MW107` |

- CARGAR PEDIDO (`%M205`), BORRAR (`%M206`).
- Indicadores: pedido cargado (`%M225`), pedido válido (`%M226`), pedido inválido (alarma `%M249`).

## 12 · PRODUCCIÓN (gestión de pedido)

- Tabla por combinación: pedidas `%MW130–133`, despachadas `%MW134–137`, faltan `%MW138–141`,
  canastas despachadas `%MW142–145`, cajas en la canasta actual `%MW146–149`.
- Piezas por color y tipo (tapa verde, tapa azul, base verde, base azul): barras fabricadas `%MW154–157`
  sobre pedidas `%MW150–153`, y en proceso `%MW158–161`.

## 13 · PLANTA (dashboard de operación)

Lámparas: gris oscuro = apagado, verde = en marcha / presente, rojo = error.

| Tarjeta | Señal | Dirección |
|---|---|---|
| Centro 1 - tapas | MECANIZANDO · ERROR · piezas hechas | `%M10` · `%M11` · `%MW121` |
| Centro 2 - bases | MECANIZANDO · ERROR · piezas hechas | `%M13` · `%M14` · `%MW122` |
| Cintas | EMISORES · SORTER · ALIM. CENTRO 1 · ALIM. CENTRO 2 | `%M110` · `%M113` · `%M117` · `%M115` |
| | SALIDA CENTRO 1 · SALIDA CENTRO 2 · ENSAMBLE · CÁMARA | `%M119` · `%M121` · `%M128` · `%M132` |
| Pick & Place | TAPA OK · BASE OK · P&P EN REPOSO | `%M231` · `%M232` · `%M233` |
| | En proceso · Ensambladas | `%MW120` · `%MW123` |
| Estaciones (caja) | E1 VV · E2 AA · E3 AV · E4 VA (caja plástica presente) | `%M28` … `%M31` |

## 14 · ALARMAS

- Registro de eventos (categoría 1, se guarda el historial en el HMI) sobre `%M240–249`:
  A1 Centro 1 con error · A2 Centro 2 con error · A3 pieza perdida · A4 línea detenida · A5 pieza sin clasificar ·
  A6 la limpieza no terminó · A7 la cámara no coincide · A8 falla del Pick & Place · A9 estación sin caja ·
  A10 pedido inválido (ámbar).
- Visor de eventos con fecha, hora y mensaje: rojo = activa, ámbar = reconocida, verde = volvió a la normalidad.
  Tocar una fila la reconoce en el HMI; el botón RECONOCER (`%M204`) reconoce las alarmas en el PLC.
- En la barra superior, el aviso de alarma (`%M228`) parpadea en rojo y lleva a esta pantalla al tocarlo.

## Avisos al operador (ventana 15 AVISO, dibujada el 26-11)

Hecho en EasyBuilder: ventana 15 "AVISO" (360 × 120, emergente en 60,76) con fondo `cp_aviso_fondo`, ícono animado
`cp_aviso_icono.gif`, Lámpara de palabra `AVISO_CODIGO` (4x 178, 12 estados con los textos de abajo) y tecla
CERRAR (Cerrar ventana). La abre la Ventana directa `AVISO_ACTIVO` (0x 235) puesta en la ventana común 4, así sale
en cualquier pantalla. Pendiente: la lámpara de `%M234` en INICIO/PLANTA (no hay espacio libre; el aviso 6 ya lo cubre).

## Portada (ventana 16, pantalla de arranque)

Arte original (sin personajes ni logos de terceros), generado con un script (no incluido en este repositorio): ciudad de noche
animada con lluvia, neón y vehículo volador (`cp_ciudad_portada.gif`, 370 × 140), columna de datos hexadecimales
(`cp_datos_portada.gif`, 70 × 140), rótulo `SYSTEM ONLINE` y tecla ENTRAR >> que cambia a la ventana 10 INICIO.
Parámetros del sistema > General > Pantalla de inicio = 16. Biblioteca de imágenes "cyberpunk", ítems 6 a 12.

El PLC explica por qué un botón no hizo nada, avisa cuando se completa el pedido y detiene la celda si falla la unión.

| Dirección | Uso en la HMI |
|---|---|
| `%M235` AVISO_ACTIVO | Objeto **Ventana directa** (Direct Window), dirección de lectura `0x 235`: muestra la ventana emergente 15 "AVISO" mientras está en 1 |
| `%MW178` AVISO_CODIGO | En la ventana 15, **Lámpara de palabra** (Word Lamp) `4x 178` con 12 estados (0–11) y un texto por estado (tabla abajo) |
| `%M234` UNION_FALLIDA | Cubierto por el aviso 6 (ventana emergente "UNIÓN FALLIDA: retire la caja del punto de la base"); la lámpara dedicada en INICIO y PLANTA quedó pendiente por falta de espacio |

| Código | Texto sugerido (estado de la Lámpara de palabra) |
|---|---|
| 0 | (vacío) |
| 1 | No se puede iniciar: primero presione REARME |
| 2 | No se puede iniciar: cargue un pedido válido |
| 3 | El pedido ya está completo: cargue uno nuevo |
| 4 | Emergencia activa: suelte el paro y presione REARME |
| 5 | No hace falta rearmar: la celda ya está lista |
| 6 | UNIÓN FALLIDA: retire la caja del punto de la base y presione REARME |
| 7 | Espere: limpieza (rearme) en curso |
| 8 | ¡Pedido completado! |
| 9 | El pedido solo se carga o borra en REPOSO o LISTO |
| 10 | Pedido inválido: canastas 0–20, cajas por canasta 1–4, al menos una canasta |
| 11 | Pedido cargado correctamente |

Tamaño sugerido de la ventana 15: 360 × 120, centrada, fondo tarjeta (#2A3A4C) con borde ámbar; ícono de advertencia
a la izquierda y botón "Cerrar" (Cerrar ventana). Se cierra sola cuando el aviso termina (6 s), salvo el 6, que queda
hasta el Rearme.

## Manual rápido de operación

1. **INICIO**: si el estado dice EMERGENCIA, soltar el paro (botón rojo PARO EMERG.) y pulsar REARME. La celda limpia
   las líneas (paso visible en "LIMPIEZA (REARME)") y queda en LISTO.
2. **PEDIDO**: escribir canastas (0–20) y cajas por canasta (1–4) de cada combinación y pulsar CARGAR PEDIDO.
   "Pedido cargado" y "Pedido válido" se encienden; si sale "Pedido inválido" (A10) revisar los valores. BORRAR limpia el pedido.
3. **INICIO**: pulsar INICIO. La barra de avance y los contadores de canastas y cajas muestran el progreso.
   PARADA detiene la celda (pasa a REPOSO); para continuar, REARME (limpieza) y luego INICIO: se retoma lo que falta.
4. **PRODUCCIÓN**: seguimiento por combinación (pedidas, despachadas, faltan, canastas despachadas, cajas en curso)
   y por pieza (tapa/base verde/azul: pedidas, fabricadas, en proceso, faltan).
5. **PLANTA**: estado en vivo de centros, cintas, Pick & Place y estaciones.
6. **ALARMAS**: ante una alarma, corregir la causa en la planta, pulsar RECONOCER y, si la celda quedó en REPOSO, REARME e INICIO.
7. **Unión fallida** (alarma 8 + aviso 6): la celda se detiene sola. Retirar la tapa y la base del punto de ensamble de la
   base, pulsar REARME (limpieza) y luego INICIO; la caja se vuelve a fabricar.

## Pasar del simulador al laboratorio

**Versión de laboratorio (26-11):** `HMI/CeldaFlexible_HMI_LAB.mtp/.xob` es la misma HMI con el PLC en 192.168.106.10:502, y `PLC/CeldaFlexible_LAB.stu` es el programa con CPU BMX P34 2020 **V02.10** (la que usó un proyecto que ya funcionó en el laboratorio) y la red `Ethernet_1` (familia CPU 2020 ≥ V02.00, IP 192.168.106.10, máscara 255.255.255.0, FTP/HTTP habilitados porque la 2.10 no admite deshabilitarlos) enlazada al puerto Ethernet de la CPU (ETH TCP IP), modo estándar, dirección USB para la primera transferencia; regenerado con 0 errores y 0 advertencias. La versión con CPU V02.70 es `PLC/CeldaFlexible_final.stu`.
Los pasos de abajo quedan como referencia o para otra red.

1. En EasyBuilder8000: Editar > Parámetros del sistema > Lista de dispositivos > PLC_M340 > Configuración:
   cambiar la IP 127.0.0.1 por la del BMX P34 2020 (192.168.XX.YY), puerto 502, sin cambiar el driver.
2. Parámetros del sistema > Sistema del HMI (o pestaña Red del MT8050i): IP fija del HMI en la misma red
   (192.168.XX.ZZ, máscara 255.255.255.0).
3. Herramientas > Compilar y luego Descargar (F7) al MT8050i por Ethernet o USB.
4. En Unity, la tarjeta Ethernet del M340 debe tener la IP 192.168.XX.YY con el servicio Modbus TCP (puerto 502) habilitado;
   el mapa de direcciones no cambia. Pasos (de la guía "GUIA CONEXIÓN HMI A PLC 340.pdf" del laboratorio):
   - Explorador de proyectos › Comunicación › Redes › Nueva red › **Ethernet** (queda `Ethernet_1`).
   - Doble clic en `Ethernet_1`: en Seguridad dejar habilitadas las dos opciones; en **Configurar IP** poner la IP del
     PLC y la máscara 255.255.255.0.
   - Configuración › **Bus PLC** › slot 0 › doble clic en el puerto **ModbusEthernet** › Función **Eth_TCP_IP** ›
     Conexión **Ethernet_1**. Validar y Regenerar todo.
   - Transferir al PLC real por USB la primera vez; después ya se puede conectar por Ethernet.
5. En el MT8050i: la IP propia se verifica en la pantalla (flecha › Ajustes, clave **111111**). PC, HMI y PLC tienen que
   estar en la misma subred; comprobar con `ping` desde el PC antes de descargar el proyecto.
