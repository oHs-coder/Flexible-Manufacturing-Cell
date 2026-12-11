"""Prueba la conexion Modbus TCP con el PLC de la celda y muestra su estado (Windows, Linux o macOS).

    py probar_conexion.py                 -> PLC del laboratorio (192.168.106.10)
    py probar_conexion.py 127.0.0.1       -> simulador de Unity en esta PC
    py probar_conexion.py 192.168.106.10 --seguir   -> repite cada 2 s (Ctrl+C para salir)

Solo LEE registros (no escribe nada en el PLC). Sin librerias externas: Python 3.8 o superior.
Tambien prueba si la HMI (192.168.106.20) responde en la red cuando se usa la IP del laboratorio.
"""
import socket
import struct
import sys
import time

PUERTO = 502
ESTADOS = {1: "EMERGENCIA", 2: "REPOSO", 3: "REARME (limpieza)", 4: "LISTO", 5: "AUTOMATICO"}
BITS_ESTADO = ["emergencia", "reposo", "rearme", "listo", "automatico", "pedido cargado", "pedido valido",
               "pedido completo", "alarma activa", "en marcha", "limpieza", "tapa lista", "base lista",
               "P&P en reposo", "union fallida", "aviso activo"]  # %M220..%M235
ALARMAS = ["Centro 1 con error", "Centro 2 con error", "pieza perdida", "linea detenida 60 s", "pieza sin clasificar",
           "la limpieza no termino", "la camara no coincide", "falla del Pick & Place / union fallida",
           "estacion sin caja plastica", "pedido invalido"]  # %M240..%M249


class Modbus:
    def __init__(self, ip):
        self.s = socket.create_connection((ip, PUERTO), timeout=3)
        self.tid = 0

    def _pedir(self, funcion, inicio, cantidad):
        self.tid = (self.tid + 1) & 0xFFFF
        self.s.sendall(struct.pack(">HHHBBHH", self.tid, 0, 6, 1, funcion, inicio, cantidad))
        cab = self._leer(9)
        if cab[7] & 0x80:
            raise RuntimeError(f"el PLC respondio con excepcion Modbus {cab[8]}")
        return self._leer(cab[8])

    def _leer(self, n):
        datos = b""
        while len(datos) < n:
            parte = self.s.recv(n - len(datos))
            if not parte:
                raise ConnectionError("el PLC cerro la conexion")
            datos += parte
        return datos

    def palabras(self, inicio, cantidad):
        return list(struct.unpack(f">{cantidad}H", self._pedir(3, inicio, cantidad)))

    def bits(self, inicio, cantidad):
        datos = self._pedir(1, inicio, cantidad)
        return [(datos[i // 8] >> (i % 8)) & 1 for i in range(cantidad)]


def puerto_abierto(ip, puerto, espera=1.5):
    try:
        with socket.create_connection((ip, puerto), timeout=espera):
            return True
    except OSError:
        return False


def mostrar(m):
    est, paso, avance, cpd, chc, kpd, khc, alarma = m.palabras(110, 8)
    aviso = m.palabras(178, 1)[0]
    bits = m.bits(220, 16)
    alarmas = m.bits(240, 10)
    print(f"  Estado de la celda : {ESTADOS.get(est, est)}   (paso de limpieza {paso})")
    print(f"  Avance del pedido  : {avance} %   canastas {chc}/{cpd}   cajas {khc}/{kpd}")
    print("  Banderas           : " + (", ".join(n for n, b in zip(BITS_ESTADO, bits) if b) or "ninguna"))
    activas = [f"A{i + 1} {n}" for i, (n, b) in enumerate(zip(ALARMAS, alarmas)) if b]
    print("  Alarmas activas    : " + ("; ".join(activas) if activas else "ninguna"))
    print(f"  Codigo de aviso    : {aviso}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ip = args[0] if args else "192.168.106.10"
    seguir = "--seguir" in sys.argv
    print(f"PLC {ip}:{PUERTO}")
    try:
        m = Modbus(ip)
    except OSError as e:
        print(f"  NO CONECTA: {e}")
        print("  Revisar: cable/switch, IP del PC en la misma red (192.168.106.30, mascara 255.255.255.0),")
        print("  programa transferido al PLC con la red Ethernet_1 (CeldaFlexible_LAB.stu) y PLC en RUN.")
        print("  En simulacion: Unity transferido y en RUN, panel del simulador visible, 'enforce security' desmarcado.")
        sys.exit(1)
    print("  Conexion Modbus OK")
    if ip.startswith("192.168.106."):
        hmi = "192.168.106.20"
        print(f"  HMI {hmi}: " + ("responde (puerto 8000)" if puerto_abierto(hmi, 8000) else
                                  "no responde en el puerto 8000 (revisar IP de la pantalla; no impide la prueba)"))
    try:
        while True:
            mostrar(m)
            if not seguir:
                break
            time.sleep(2)
            print("-" * 60)
    except KeyboardInterrupt:
        pass
    finally:
        m.s.close()


if __name__ == "__main__":
    main()
