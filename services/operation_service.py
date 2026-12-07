import uuid
from uuid import uuid4
import itertools
import base64
import binascii
import re
from pathlib import Path
from datetime import date, datetime
from spyne import ServiceBase, srpc, Unicode, Float, Integer, Date, Boolean, Array
from spyne.error import Fault
from models.operation_models import Operation02Output, Operation06Input, Operation06Output

JPEG_MAGIC = b"\xff\xd8\xff"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
STORAGE_DIR = Path("storage/fotos_clientes")

class Operation01Service(ServiceBase):
	@srpc(Unicode(nullable=False), _returns=Unicode)
	def operation01(sucursal_code_name):
		"""
        Operación 1: Verificación de Conectividad (Texto -> Texto)
		- Objetivo: Verificar la comunicación inicial de red.
		- Entrada: Nombre/Código de la sucursal (String).
		- Salida: Mensaje de bienvenida con marca de tiempo del servidor (String).
		"""
		serverTime = datetime.now()
		return f"Bienvenidos a la Sucursal {sucursal_code_name}. {serverTime}"

class Operation02Service(ServiceBase):
    @srpc(Unicode(min_len=3, max_len=3, nullable=False), _returns=Operation02Output)
    def operation02(currency_type):
        """
        Operación 2: Consulta de Tipo de Cambio (Texto -> Decimal)
        - Objetivo: Obtener la cotización actual para compra/venta.
        - Entrada: Código de moneda (ej. "USD", "EUR") (String).
        - Salida: Valor del tipo de cambio con precisión decimal (Float).
        """
        match currency_type:
            case "USD":
                return Operation02Output(purchase = 3.474, sale = 3.578)
            case "EUR":
                return Operation02Output(purchase = 3.616, sale = 3.924)
            case "GBP":
                return Operation02Output(purchase = 4.092, sale = 4.676)
            case "CHF":
                return Operation02Output(purchase = 4.095, sale = 4.092)
            case "CAD":
                return Operation02Output(purchase = 2.449, sale = 2.449)
            case "MXN":
                return Operation02Output(purchase = 0.176, sale = 0.176)
            case "JPY":
                return Operation02Output(purchase = 0.022, sale = 0.022)
            case _:
                return Operation02Output(purchase = 0.000, sale = 0.000)

class Operation03Service(ServiceBase):
    @srpc(Integer(nullable=False), _returns=Integer)
    def operation03(counter_id):
        """
        Operación 3: Generación de Ticket de Turno (Entero -> Entero)
        - Objetivo: Registrar la llegada de un cliente a la sucursal.
        - Entrada: ID único de ventanilla (Integer).
        - Salida: Número correlativo de turno asignado (Integer).
        """
        generator = itertools.count(start=100, step=1)
        numTicket = next(generator) + counter_id
        return next(generator) + counter_id

class Operation04Service(ServiceBase):
    @srpc(Date(nullable=False), _returns=Boolean)
    def operation04(expired_at):
        """
        Operación 4: Validación de Fecha de Vencimiento (Fecha -> Booleano)
        - Objetivo: Verificar si la tarjeta o pagaré presentado en la sucursal sigue vigente.
        - Entrada: Fecha de vencimiento (Date o String en formato ISO YYYY-MM-DD).
        - Salida: True si está vigente a la fecha actual, False si está vencida (Boolean).
        """
        limit_at = date(2026, 12, 3)
        if expired_at > limit_at:
            return False
        else:
            return True

class Operation05Service(ServiceBase):
    @srpc(Array(Unicode(min_len=5, max_len=5, nullable=False)), _returns=Array(Unicode))
    def operation05(codes: list[str] | None) -> list[str]:
        """
        Operación 5: Resumen de Transacciones (Array de Textos -> Array de Textos / Cadena Formateada)
        - Objetivo: Procesar un lote de códigos de transacción enviados por la sucursal.
        - Entrada: Lista/Arreglo de códigos de transacción (Array of String).
        - Salida: Lista con el estado de cada transacción individualmente
            + (ejemplo. ["TX001: PROCESADO", "TX002: RECHAZADO"]).
        """
        status = True
        transactionList : list[str] = []
        for code in codes or []:
            if code is None:
                continue
            statusName = "PROCESADO" if status == True else "RECHAZADO"
            status = not status
            item = f"{code} : {statusName}"
            transactionList.append(item);
        return transactionList

class Operation06Service(ServiceBase):
    @srpc(Operation06Input, _returns=Operation06Output)
    def operation06(data):
        """
        Operación 6: Procesamiento de Depósito Complejo (Objeto DTO ComplexModel -> Objeto DTO Respuesta)
        - Objetivo: Registrar un depósito validando saldo y reglas bancarias.
        - Entrada (DTO Entrada): 
            + Cuenta origen (String), 
            + Monto a depositar (Float), 
            + Es cuenta preferencial (Boolean).
        - Salida (DTO Salida):
            + ID de transacción (String), 
            + Nuevo saldo simulado (Float), 
            + Estado de la operación (String), 
            + Mensaje descriptivo (String).
        """
        transactionId = f"TR2026-{uuid.uuid4().hex[:8].upper()}"

        currentAmount = 1500.00
        standarLimit = 10000.00
        preferredLimit = 50000.00
        if not (data.source_account or "").strip():
            return Operation06Output(
                transaction_id = transactionId,
                new_simulated_balance = currentAmount,
                status_operation = "RECHAZADO",
                message_description = "La cuenta de origen es obligatoria"
            )

        if data.deposit_amount is None or data.deposit_amount <= 0:
            return Operation06Output(
                transaction_id = transactionId,
                new_simulated_balance = currentAmount,
                status_operation = "RECHAZADO",
                message_description = "El monto a depositar debe ser mayor que cero."
            )

        maxLimit = preferredLimit if data.is_preferred_account else standarLimit
        if data.deposit_amount > maxLimit:
            profile = "Preferencial" if data.is_preferred_account else "Estándar"
            return Operation06Output(
                transaction_id = transactionId,
                new_simulated_balance = currentAmount,
                status_operation = "RECHAZADO",
                message_description = f"El monto {currentAmount:.2f} excede el límite {profile} permitido {maxLimit:.2f}."
            )

        return Operation06Output(
            transaction_id = transactionId,
            new_simulated_balance = round(currentAmount + data.deposit_amount, 2),
            status_operation = "APROBADO",
            message_description = f"Depósito de {currentAmount:.2f} registrado en la cuenta {data.source_account}."
        )

class Operation07Service(ServiceBase):
    @srpc(Unicode(nullable=False), Unicode(nullable=False), _returns=Unicode)
    def operation07(dni, imagen_base64):
        """
        Operación 7: Envío de Foto del Cliente (Imagen / Base64 -> Texto)
        - Objetivo: Registrar o actualizar la fotografía del titular para verificación biométrica.
        - Entrada: DNI del cliente (String) y contenido binario de la imagen (JPEG o PNG) convertido a cadena Base64 (String).
        - Salida: Confirmación de recepción, peso del archivo recibido y ruta/ID de almacenamiento (String).
        """

        dni_limpio = (dni or "").strip()
        if not dni_limpio:
            return "ERROR | DNI obligatorio."

        if not imagen_base64 or not imagen_base64.strip():
            return f"ERROR | DNI: {dni_limpio} | Imagen Base64 vacía."

        # Si el cliente envía prefijo tipo "data:image/jpeg;base64,...", lo limpiamos
        raw_b64 = imagen_base64.strip()
        if "," in raw_b64 and raw_b64.startswith("data:"):
            raw_b64 = raw_b64.split(",", 1)[1]

        try:
            imagen_bytes = base64.b64decode(raw_b64, validate=True)
        except (binascii.Error, ValueError):
            return f"ERROR | DNI: {dni_limpio} | Cadena Base64 inválida."

        if not imagen_bytes:
            return f"ERROR | DNI: {dni_limpio} | Contenido de imagen vacío."

        # Detectar extensión según cabecera real del archivo
        if imagen_bytes.startswith(JPEG_MAGIC):
            extension = "jpg"
        elif imagen_bytes.startswith(PNG_MAGIC):
            extension = "png"
        else:
            return (
                f"ERROR | DNI: {dni_limpio} | "
                "Formato no soportado (solo se admite JPEG o PNG)."
            )

        STORAGE_DIR.mkdir(parents=True, exist_ok=True)
        foto_id = f"{dni_limpio}_{uuid4().hex[:12]}"
        ruta_archivo = STORAGE_DIR / f"{foto_id}.{extension}"
        ruta_archivo.write_bytes(imagen_bytes)

        peso_bytes = len(imagen_bytes)
        peso_kb = peso_bytes / 1024

        return (
            f"CONFIRMADO | DNI: {dni_limpio} | "
            f"Peso: {peso_bytes} bytes ({peso_kb:.2f} KB) | "
            f"ID/Ruta: {foto_id} ({ruta_archivo.as_posix()})"
        )

class Operation08Service(ServiceBase):
    @srpc(Unicode, Unicode, _returns=Unicode)
    def operation08(numero_cuenta, periodo):
        """
        Operación 8: Emisión de Estado de Cuenta (Texto -> Documento PDF / Base64)
        - Objetivo: Solicitar a la central la generación de un reporte bancario oficial.
        - Entrada: numero_cuenta (Unicode), periodo mes/año (Unicode).
        - Salida: Documento PDF codificado en Base64 (Unicode).
        """
        cuenta_limpia = (numero_cuenta or "").strip()
        periodo_limpio = (periodo or "").strip()

        if not cuenta_limpia:
            raise Fault(faultcode="Client", faultstring="El número de cuenta es obligatorio.")

        if not re.fullmatch(r"\d{2}/\d{4}|\d{4}-\d{2}", periodo_limpio):
            raise Fault(
                faultcode="Client",
                faultstring="El período debe tener formato MM/YYYY o YYYY-MM.",
            )

        pdf_bytes = _build_pdf_bytes(cuenta_limpia, periodo_limpio)
        return base64.b64encode(pdf_bytes).decode("ascii")

def _build_pdf_bytes(numero_cuenta: str, periodo: str) -> bytes:
    """Genera un PDF bancario básico y válido en memoria."""
    safe_cuenta = numero_cuenta.replace("(", "[").replace(")", "]")
    safe_periodo = periodo.replace("(", "[").replace(")", "]")

    lines = [
        "BT",
        "/F1 14 Tf",
        "50 750 Td",
        "(ESTADO DE CUENTA BANCARIO) Tj",
        "0 -28 Td",
        "/F1 11 Tf",
        f"(Numero de cuenta: {safe_cuenta}) Tj",
        "0 -20 Td",
        f"(Periodo consultado: {safe_periodo}) Tj",
        "0 -20 Td",
        "(Estado: EMITIDO POR CENTRAL) Tj",
        "ET",
    ]
    stream_content = "\n".join(lines).encode("latin-1", errors="replace")

    obj1 = b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
    obj2 = b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
    obj3 = (
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R "
        b"/MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> "
        b"/Contents 5 0 R >>\nendobj\n"
    )
    obj4 = b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n"
    obj5 = (
        f"5 0 obj\n<< /Length {len(stream_content)} >>\nstream\n".encode("ascii")
        + stream_content
        + b"\nendstream\nendobj\n"
    )

    header = b"%PDF-1.4\n"
    objects = [obj1, obj2, obj3, obj4, obj5]

    offsets: list[int] = []
    current_offset = len(header)
    body = bytearray(header)

    for obj in objects:
        offsets.append(current_offset)
        body.extend(obj)
        current_offset += len(obj)

    xref_offset = current_offset
    xref_lines = [f"xref\n0 {len(objects) + 1}\n".encode("ascii")]
    xref_lines.append(b"0000000000 65535 f \n")
    for offset in offsets:
        xref_lines.append(f"{offset:010d} 00000 n \n".encode("ascii"))

    trailer = (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )

    return bytes(body) + b"".join(xref_lines) + trailer