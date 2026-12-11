# Celda de manufactura flexible: PLC Modicon M340, HMI Weintek y gemelo digital en Factory I/O

![PLC](https://img.shields.io/badge/PLC-Modicon%20M340%20BMX%20P34%202020-3DCD58) ![Software](https://img.shields.io/badge/Unity%20Pro%20XL-13.1-blue) ![HMI](https://img.shields.io/badge/HMI-Weintek%20MT8050i-orange) ![Sim](https://img.shields.io/badge/Simulaci%C3%B3n-Factory%20I%2FO-lightgrey) ![Protocolo](https://img.shields.io/badge/Modbus-TCP%2FIP-informational) ![License](https://img.shields.io/badge/License-MIT-green)

> *PLC program (Unity Pro, SFC/ST/LD/FBD), Weintek HMI and a Factory I/O digital twin for a flexible cell that assembles two-color boxes (base + lid), checks them with a camera and ships them into baskets by color combination. Everything talks Modbus TCP/IP: the PLC is the server; the HMI and Factory I/O are clients.*

Proyecto final del curso **ELEIN**, periodo 2026-3, Grupo 12 (Ingeniería Electrónica). Una celda automatizada fabrica **cajas** (una base y una tapa) en las cuatro combinaciones de dos colores, las ensambla con un robot *pick & place*, las verifica con una cámara y las entrega en **canastas** según el pedido que el operador carga desde la HMI.

📘 **Manual de usuario:** [`docs/Manual_Usuario.pdf`](docs/Manual_Usuario.pdf) · 🧠 **Arquitectura del programa:** [`docs/Arquitectura_Programa.md`](docs/Arquitectura_Programa.md) · 🔌 **Mapa de E/S y Modbus:** [`docs/Mapa_IO_Modbus.md`](docs/Mapa_IO_Modbus.md) · 🖥️ **Diseño de la HMI:** [`docs/HMI_Diseno.md`](docs/HMI_Diseno.md)

<p align="center">
<img src="docs/capturas/1_inicio.jpg" width="32%" alt="HMI: inicio">
<img src="docs/capturas/4_planta.jpg" width="32%" alt="HMI: planta">
<img src="docs/capturas/2_pedido.jpg" width="32%" alt="HMI: pedido">
</p>

## El proceso

```mermaid
flowchart LR
    E["Emisores<br/>materia prima<br/>azul / verde"] --> S{Sorter}
    S -->|derecha| C1["Centro 1<br/>(tapas)"]
    S -->|izquierda| C2["Centro 2<br/>(bases)"]
    C1 --> PP["Pick & Place<br/>une tapa + base"]
    C2 --> PP
    PP --> CAM["Cámara<br/>verifica la caja"]
    CAM --> B{Brazos}
    B --> E1["Estación 1<br/>VV"]
    B --> E2["Estación 2<br/>AA"]
    B --> E3["Estación 3<br/>AV"]
    B --> E4["Estación 4<br/>VA"]
```

| Combinación (base, tapa) | Estación |
|---|---|
| Verde, Verde (VV) | 1 |
| Azul, Azul (AA) | 2 |
| Azul, Verde (AV) | 3 |
| Verde, Azul (VA) | 4 |

El pedido se define por combinación: de **0 a 20 canastas** y de **1 a 4 cajas por canasta**. La producción es continua: mientras se ensambla una caja, las piezas de la siguiente ya se mecanizan en paralelo (una caja cada ≈ 35 a 40 s en régimen).

## Arquitectura de control

```mermaid
flowchart LR
    FIO["Factory I/O<br/>(gemelo digital)<br/>cliente Modbus"] <-->|"Modbus TCP/IP :502"| PLC["PLC Modicon M340<br/>servidor Modbus"]
    HMI["HMI Weintek MT8050i<br/>cliente Modbus"] <-->|"Modbus TCP/IP :502"| PLC
    PC["tools/probar_conexion.py<br/>(solo lee)"] -.-> PLC
```

El PLC ejecuta una sola tarea cíclica **MAST** con **10 secciones** en este orden:

| # | Sección | Lenguaje | Función |
|---|---|---|---|
| 1 | `MODOS` | LD | Acondiciona entradas, 5 estados exclusivos, alarmas y luces |
| 2 | `PEDIDOS` | ST | Validación del pedido y base de datos de lo pedido, fabricado y faltante |
| 3 | `CONDICIONES` | ST | Consignas del *pick & place* (con regla de seguridad) y condiciones de transición de los Grafcet |
| 4 | `REARME` | SFC | Rutina de limpieza: home simultáneo, purga y evacuación |
| 5 | `ALIMENTACION` | ST | Qué materia prima sale y a qué centro |
| 6 | `SENALES` | FBD | Reinicio de Grafcet, presencia y color desde las cámaras, consignas analógicas |
| 7 | `MECANIZADO` | FBD | 2 instancias de `DFB_CENTRO` y 2 de `DFB_CLAMP` |
| 8 | `ENSAMBLE` | SFC | Ciclo del *pick & place*: toma la tapa, la une a la base y deja la caja |
| 9 | `DESPACHO` | ST | Cola de cajas, cuchilla, brazos y canastas por estación |
| 10 | `SALIDAS` | ST | Va última: si la planta no está en marcha, **corta toda la potencia** |

Comprobado en [`PLC/CeldaFlexible_final.XEF`](PLC/CeldaFlexible_final.XEF) (el programa exportado en XML): 10 secciones, **40 pasos de Grafcet** (11 en `REARME` y 29 en `ENSAMBLE`), 2 bloques de función propios (`DFB_CENTRO` y `DFB_CLAMP`) y **454 variables**.

### Estados

```mermaid
stateDiagram-v2
    [*] --> REPOSO
    EMERGENCIA --> REPOSO: soltar hongo
    REPOSO --> REARME: Rearme
    REARME --> LISTO: planta limpia
    REARME --> REPOSO: falla o Parada
    LISTO --> AUTOMATICO: Inicio + pedido válido
    AUTOMATICO --> LISTO: pedido completo
    AUTOMATICO --> REPOSO: Parada o falla de máquina
    note right of EMERGENCIA: se entra desde cualquier estado
```

Hay **10 alarmas** (centro con error, pieza perdida, línea detenida, cámara que no coincide, estación sin caja, etc.) y la emergencia siempre tiene prioridad, porque la sección `SALIDAS` se ejecuta al final del ciclo.

## Qué lo hace interesante

- **Dos Grafcet reales** (limpieza y ensamble) con divergencias en paralelo, ramas alternativas y recuperación de fallas.
- **Rearme que vacía la planta**: purga todo lo que haya en proceso hacia una caja de descarte y reanuda el pedido con lo que faltó. "Línea vacía" se decide por sensores, no por un tiempo fijo.
- **Seguridad del *pick & place***: X e Y solo se mueven con Z arriba y existe un "pasillo seguro" junto a la base.
- **Diagnóstico de la alimentación** con contadores por emisor, sorter y centro (`%MW170` a `%MW177`).
- **Gemelo digital documentado con datos medidos**: la documentación registra qué comportamientos de Factory I/O condicionaron el diseño (por ejemplo, máximo 2 cajas en proceso porque con 3 se bloqueaba el centro).
- **HMI de 7 pantallas** (portada, inicio, pedido, producción, planta, alarmas y avisos) con historial de alarmas.

## Contenido

| Carpeta | Qué contiene |
|---|---|
| [`PLC/`](PLC/) | Proyecto de Unity Pro: `CeldaFlexible_final.XEF` (código fuente en XML), `CeldaFlexible_final.stu` (simulador) y `CeldaFlexible_LAB.stu` (versión para el laboratorio) |
| [`HMI/`](HMI/) | Proyectos de EasyBuilder8000 (`.mtp`, `.xob`) para simulación y para el laboratorio |
| [`Factory_IO/`](Factory_IO/) | Escena `proyecto2026-3_adecuada.factoryio` |
| [`docs/`](docs/) | Manual de usuario, arquitectura, mapa de E/S y Modbus, diseño de la HMI y capturas |
| [`tools/`](tools/) | `probar_conexion.py`: comprueba la conexión Modbus con el PLC y muestra su estado |

## Cómo reproducirlo en simulación

Herramientas: **Unity Pro XL V13.1**, **Factory I/O** y **EasyBuilder8000** (HMI Weintek). Python 3.8 o superior para la herramienta de prueba.

1. En Unity: abre `PLC/CeldaFlexible_final.stu` (o importa el `.XEF`), conéctate al simulador, **Inicializar → Ejecutar**, y luego **PLC → Desconectar**. Deja **visible** el panel del simulador: si queda oculto, Windows 11 reduce la resolución del temporizador y el reloj del PLC va unas 3 veces más lento, lo que descompone el despacho.
2. En Factory I/O: abre la escena, configura el driver *Modbus TCP/IP Client* (servidor `127.0.0.1`, Slave ID 0) y pulsa **Play** a velocidad **1x**. El mapa de direcciones está en [`docs/Mapa_IO_Modbus.md`](docs/Mapa_IO_Modbus.md).
3. Abre `HMI/CeldaFlexible_HMI.mtp` y usa la simulación en línea de EasyBuilder.
4. Comprueba la conexión con el PLC (solo lectura): `python tools/probar_conexion.py 127.0.0.1`.
5. En la HMI, pulsa **REARME**, carga un pedido y pulsa **INICIO**.

Para el laboratorio se usan las variantes `*_LAB`, que apuntan al PLC físico (`192.168.106.10`); el manual explica la red del laboratorio.

## Limitaciones conocidas

- **La unión tapa + base falla de forma intermitente en Factory I/O**: en flujo continuo falla aproximadamente 1 de cada 5 a 8 uniones (la documentación da cifras en ese rango). El programa lo detecta con la cámara, para la celda y avisa (alarma 8); el operador retira la caja y hace Rearme, y el pedido vuelve a fabricar esa caja. No hay reintento porque en las pruebas la ventosa del simulador no volvía a levantar una tapa ya asentada (se probaron 3 variantes).
- **Las pruebas documentadas son en simulación** (Unity y Factory I/O). La variante `LAB` contiene código compilado para el procesador del PLC físico, pero este repositorio no incluye evidencia de pruebas en el equipo real.
- **Los scripts generadores no están incluidos.** La documentación menciona `generar_xef.py`, `adecuar_escena.py`, `generar_docs.py` y `prueba_ciclo.py`, además de un script de las imágenes de la HMI,, que no forman parte de la entrega. Los proyectos del PLC y la HMI sí están completos y se abren directamente.
- Los proyectos son de software propietario (Unity Pro, EasyBuilder8000 y Factory I/O) y no se pueden abrir sin esas herramientas. Por eso el programa del PLC también se publica en XML legible.

## Autores

- **Hosman Javier Nieto Cruz**
- **Johan Sebastian Caceres Rodriguez**
- **Estefanía Polo Molano**

Grupo 12, curso ELEIN, 2026-3.

## Licencia y atribución

[MIT](LICENSE). **Si usas, adaptas o te basas en este trabajo, menciona a sus autores** ([`CITATION.cff`](CITATION.cff)). Los nombres de productos (Modicon, Unity Pro, Weintek, Factory I/O) pertenecen a sus respectivos dueños.
