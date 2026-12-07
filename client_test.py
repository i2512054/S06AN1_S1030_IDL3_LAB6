from zeep import Client

WSDL_URL = "http://0.0.0.0:8976/?wsdl"

def probar_conexion_base():
	print("[Cliente Zeep] Conectando al contrato WSDL...")
	client = Client(WSDL_URL)
	
	# Invocación del método remoto de prueba
	respuesta = client.service.operation01(sucursal_code_name="001-SEDE CONTINENTAL")
	print("\n--- Respuesta del Servidor SOAP ---")
	print(respuesta)
	
if __name__ == "__main__":
	probar_conexion_base()