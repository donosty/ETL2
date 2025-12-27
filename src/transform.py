import pandas as pd
import logging
from datetime import datetime

class DataTransformer:
    def __init__(self):
        pass
    
    def _crear_dataframe_maestro(self, datos_json):
        """Convierte la lista de diccionarios en un DataFrame base"""
        try:
            df = pd.DataFrame(datos_json)
            logging.info(f"DataFrame Maestro creado con {len(df)} filas")
            return df
        except Exception as e:
            logging.error(f"Error convirtiendo JSON a DataFrame: {e}")
            return pd.DataFrame()
        
    def _preparar_dimension_monedas(self, df_maestro):
        """
        Selecciona y limpia columnas para la tabla 'dim_criptomonedas'.
        Input: DataFrame completo.
        Output: DataFrame con columnas [api_id, simbolo, nombre].
        """
        columnas_deseadas = ['id', 'symbol', 'name']
        df_dim = df_maestro[columnas_deseadas].copy()
        
        #Se renombran para que coincida con la tabla sql
        df_dim.rename(columns={
            'id':'api_id',
            'symbol':'simbolo',
            'name':'nombre'
        }, inplace=True)
        
        df_dim['simbolo'] = df_dim['simbolo'].str.upper()
        df_dim.drop_duplicates(subset=['api_id'], inplace=True)
        
        return df_dim
    
    
    def _preparar_hechos_mercado(self, df_maestro):
        """
        Selecciona columnas para 'fact_mercado'.
        Nota: Mantenemos 'api_id' temporalmente para poder hacer el JOIN después.
        """
        
        columnas_metricas = ['id', 'current_price', 'market_cap', 'total_volume']
        df_fact = df_maestro[columnas_metricas].copy()
        df_fact.rename(columns={
            'id':'api_id_temporal',
            'current_price':'precio_actual',
            'market_cap':'market_cap',
            'total_volume':'volumen_24h'
        }, inplace=True)
        
        df_fact['fecha_extraccion'] = datetime.now()
        return df_fact
    
    
    def procesar_datos(self, datos_json):
        """
        Orquestador principal de la transformación.
        Retorna una TUPLA con dos DataFrames: (df_dim, df_fact)
        """
        
        logging.info("--Iniciando Transformacion--")
        
        if not datos_json:
            logging.warning("No hay datos para transformar")
            return pd.DataFrame(), pd.DataFrame()
        
        df_maestro = self._crear_dataframe_maestro(datos_json)
        if df_maestro.empty:
            return pd.DataFrame(), pd.DataFrame()
        
        df_dim = self._preparar_dimension_monedas(df_maestro)
        df_fact = self._preparar_hechos_mercado(df_maestro)
        
        logging.info(f"Transformacion lista. Dimension: {len(df_dim)} filas, Hechos: {len(df_fact)} filas")
        
        return df_dim, df_fact