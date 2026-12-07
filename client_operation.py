from zeep import Client
from models.operation_models import Operation06Input, Operation06Output

WSDL_URL = "http://0.0.0.0:8976/?wsdl"

def mostrar_menu() -> None:
    print("\n" + "=" * 52)
    print("MENÚ PRINCIPAL DE OPERACIONES (1-8)")
    print("=" * 52)
    print("1. Operación 1: Verificación de Conectividad")
    print("2. Operación 2: Consulta de Tipo de Cambio")
    print("3. Operación 3: Generación de Ticket de Turno")
    print("4. Operación 4: Validación de Fecha de Vencimiento")
    print("5. Operación 5: Resumen de Transacciones")
    print("6. Operación 6: Procesamiento de Depósito Complejo")
    print("7. Operación 7: Envío de Foto del Cliente")
    print("8. Operación 8: Emisión de Estado de Cuenta")
    print("0. Salir")
    print("=" * 52)

def op01():
	print("[Cliente Zeep] Conectando al contrato WSDL...")
	client = Client(WSDL_URL)
	respuesta = client.service.operation01(sucursal_code_name="001-SEDE CONTINENTAL")
	print("\n--- Respuesta del Servidor SOAP ---")
	print(respuesta)

def op02():
	print("[Cliente Zeep] Conectando al contrato WSDL...")
	client = Client(WSDL_URL)
	respuesta = client.service.operation02(currency_type="USD")
	print("\n--- Respuesta del Servidor SOAP ---")
	print(respuesta)

def op03():
	print("[Cliente Zeep] Conectando al contrato WSDL...")
	client = Client(WSDL_URL)
	respuesta = client.service.operation03(counter_id=105)
	print("\n--- Respuesta del Servidor SOAP ---")
	print(respuesta)

def op04():
	print("[Cliente Zeep] Conectando al contrato WSDL...")
	client = Client(WSDL_URL)
	respuesta = client.service.operation04(expired_at="2026-12-06")
	print("\n--- Respuesta del Servidor SOAP ---")
	print(respuesta)

def op05():
    print("[Cliente Zeep] Conectando al contrato WSDL...")
    client = Client(WSDL_URL)
    codes = ["TX001","TX002","TX003","TX004","TX005","TX006"]
    respuesta = client.service.operation05(codes=codes)
    print("\n--- Respuesta del Servidor SOAP ---")
    print(respuesta)

def op06():
    print("[Cliente Zeep] Conectando al contrato WSDL...")
    client = Client(WSDL_URL)
    raw = Operation06Input(source_account="139-4572142154-547",deposit_amount=1500.00,is_preferred_account=True)
    respuesta = client.service.operation06(data=raw)
    print("\n--- Respuesta del Servidor SOAP ---")
    print(respuesta)

def op07():
    print("[Cliente Zeep] Conectando al contrato WSDL...")
    client = Client(WSDL_URL)
    png64 = "iVBORw0KGgoAAAANSUhEUgAAABMAAAATCAYAAAByUDbMAAAAZ0lEQVQ4y2NgGLKgquEuFxBPAGI2ahhWCsS/gDibUoO0gPgxEP8H4ttArEyuQYxAPBdqEAxPBImTY5gjEL9DM+wTENuQahAvEO9DMwiGdwAxOymGJQLxTyD+jgWDxCMZRsEoGAVoAADeemwtPcZI2wAAAABJRU5ErkJggg=="
    respuesta = client.service.operation07(dni="41496578", imagen_base64=png64)
    print("\n--- Respuesta del Servidor SOAP ---")
    print(respuesta)

def op08():
	print("[Cliente Zeep] Conectando al contrato WSDL...")
	client = Client(WSDL_URL)
	respuesta = client.service.operation08(numero_cuenta="197-857485-5487", periodo="12/2026")
	print("\n--- Respuesta del Servidor SOAP ---")
	print(respuesta)

def main() -> None:
    acciones = {
        "1": op01,
        "2": op02,
        "3": op03,
        "4": op04,
        "5": op05,
        "6": op06,
        "7": op07,
        "8": op08,
    }

    while True:
        mostrar_menu()
        opcion = input("Selecciona una opción (0-8): ").strip()

        if opcion == "0":
            print("Saliendo del menú interactivo.")
            break

        accion = acciones.get(opcion)
        if accion is None:
            print("Opción inválida. Ingresa un número entre 0 y 8.")
            continue

        accion()
	
if __name__ == "__main__":
	main()