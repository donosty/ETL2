import logging
import os
from src.extract import ApiExtractor
from src.transform import DataTransformer
from src.load import DataLoader
from dotenv import load_dotenv

#Configuracion de logs
def setup_logging():
    os.makedirs('logs', exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.FileHandler("logs/crypto_pipeline.log"), logging.StreamHandler()]
    )
    

def run_pipeline():
    setup_logging()
    load_dotenv()
    logging.info("Iniciando Pipeline Crypto-Analytics")
    
    try:
        #EXTRACT
        url_api = "https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=10&page=1&sparkline=false"
        extractor = ApiExtractor(url_api)
        datos_raw = extractor.obtener_datos()
        
        if not datos_raw:
            logging.error("No se recibieron los datos de la API")
            return
        
        #TRANFORM
        transformer = DataTransformer()
        
        #Se recibe la tupla de 2 DFs
        df_dim, df_fact = transformer.procesar_datos(datos_raw)
        if df_dim.empty or df_fact.empty:
            logging.error("La tranformacion no genero datos validos")
            return
        
        #LOAD
        loader = DataLoader()
        loader.cargar_datos(df_dim, df_fact)
        
    except Exception as e:
        logging.error(f"Fallo critico: {e}", exc_info=True)
        
        
if __name__ == "__main__":
    run_pipeline()