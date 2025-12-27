import pandas as pd
from sqlalchemy import create_engine, text
import os
import logging
from dotenv import load_dotenv
from urllib.parse import quote_plus #Evita errores de caracteres especiales en la contraseña de la bd

load_dotenv()

class DataLoader:
    def __init__(self):
        db_user = quote_plus(os.getenv('DB_USER'))
        db_pass = quote_plus(os.getenv('DB_PASSWORD'))
        db_host = os.getenv('DB_HOST')
        db_port = os.getenv('DB_PORT')
        db_name = os.getenv('DB_NAME')
        
        self.db_url = f"postgresql+psycopg2://{db_user}:{db_pass}@{db_host}:{db_port}/{db_name}"
        self.engine = create_engine(self.db_url)
        
        
    def _obtener_mapa_ids(self):
        """
        Consulta la DB para obtener un diccionario { 'bitcoin': 1, 'ethereum': 2 }.
        Nos sirve para saber qué monedas ya existen y traducir los IDs.
        """
        query = "SELECT api_id, coin_id FROM dim_criptomonedas"
        try:
            df_ids = pd.read_sql(query, self.engine)
            return dict(zip(df_ids['api_id'], df_ids['coin_id']))
        except Exception as e:
            logging.error(f"Error obteniendo IDs existentes: {e}")
            return {}
        
        
    def cargar_datos(self, df_dim, df_fact):
        logging.info("--Iniciando carga relacional--")
        
        mapa_ids_actual = self._obtener_mapa_ids()
        # Filtro: Solo queremos insertar las monedas que NO están en la base de datos
        nuevas_monedas = df_dim[~df_dim['api_id'].isin(mapa_ids_actual.keys())]
        
        if not nuevas_monedas.empty:
            logging.info(f"Insertando {len(nuevas_monedas)} nuevas criptomonedas en Dimension")
            nuevas_monedas.to_sql('dim_criptomonedas', self.engine, if_exists='append', index=False)
            #Como acabamos de insertar, el mapa de IDs viejo ya no sirve. Necesitamos los nuevos IDs generados
            mapa_ids_actual = self._obtener_mapa_ids()
        else:
            logging.info("Todas las monedas ya existen en la BD, No se inserta nada en Dimension")
            
        # PASO 2: MAPEAR HECHOS (Traducción String -> Integer)
        # Usamos la función .map() de Pandas para traducir 'bitcoin' a '1' usando el diccionario
        df_fact['coin_id'] = df_fact['api_id_temporal'].map(mapa_ids_actual)
        df_fact = df_fact.dropna(subset=['coin_id'])
        
        if 'api_id_temporal' in df_fact.columns:
            df_fact = df_fact.drop(columns=['api_id_temporal'])
            
        logging.info(f"Cargando {len(df_fact)} registros de mercado")
        df_fact.to_sql('fact_mercado', self.engine, if_exists='append', index=False)
        logging.info("Carga Relacionas completada con exito")