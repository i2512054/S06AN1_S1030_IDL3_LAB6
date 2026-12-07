import logging
from wsgiref.simple_server import make_server
from spyne import Application #, Wsdl11, Soap11
from spyne.interface.wsdl import Wsdl11
from spyne.protocol.soap import Soap11
from spyne.server.wsgi import WsgiApplication
from services.operation_service import Operation01Service, Operation02Service, Operation03Service, Operation04Service, Operation05Service, Operation06Service, Operation07Service, Operation08Service

# Configuración de Logging
logging.basicConfig(level=logging.INFO)

# Definicion de la Aplicación Spyne con múltiples servicios
application = Application(
	[Operation01Service, Operation02Service, Operation03Service, Operation04Service, Operation05Service, Operation06Service, Operation07Service, Operation08Service],
	tns='IC.S06AN1-S1030.IDL03',
	in_protocol=Soap11(validator='lxml'),
	out_protocol=Soap11()
)

wsgi_app = WsgiApplication(application)

if __name__ == '__main__':
	HOST = '0.0.0.0'
	PORT = 8976
	
print(f"===================================================================================")
print(f"WSDL disponible en: http://{HOST}:{PORT}/?wsdl")
print(f"===================================================================================")
server = make_server(HOST, PORT, wsgi_app)
server.serve_forever()