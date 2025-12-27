
CREATE TABLE IF NOT EXISTS dim_criptomonedas (
    coin_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    api_id VARCHAR(50) UNIQUE NOT NULL,
    simbolo VARCHAR(10) NOT NULL,
    nombre VARCHAR(100) NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_mercado (
    market_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    coin_id INT NOT NULL,
    precio_actual DECIMAL(18, 8) NOT NULL,
    market_cap BIGINT,
    volumen_24h DECIMAL(18, 2),
    fecha_extraccion TIMESTAMP DEFAULT NOW(),
    CONSTRAINT coin_id_fk FOREIGN KEY(coin_id) REFERENCES dim_criptomonedas(coin_id)
);

CREATE INDEX IF NOT EXISTS idx_api_id ON dim_criptomonedas(api_id);
CREATE INDEX IF NOT EXISTS idx_fecha ON fact_mercado(fecha_extraccion);