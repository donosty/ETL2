import requests
import logging
from typing import List, Dict, Any

class ApiExtractor:
    def __init__(self, url: str):
        self.url = url
        
    def obtener_datos(self) -> List[Dict[str, Any]]:
        
        logging.info(f"Consultando API: {self.url}")
        try:
            response = requests.get(self.url)
            
            if response.status_code == 200:
                logging.info(f"Respuesta brindada con exito con status: {response.status_code}")
                return response.json()
            else:
                logging.info(f"No se pudo conectar con la api - status: {response.status_code}")
                return []
            
        except Exception as e:
            logging.error(f"Error conectando a la Api: {e}")
            return []