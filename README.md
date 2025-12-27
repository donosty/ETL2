# crypto-Analytics ETL Pipeline

![Python](https://img.shields.io/badge/Python-3.12-blue?style=for-the-badge&logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?style=for-the-badge&logo=postgresql&logoColor=white)

Un pipeline de Ingeniería de Datos **contenerizado** y **automatizado** que extrae datos financieros de criptomonedas en tiempo real, los transforma normalizándolos en un Modelo Estrella (Star Schema) y los almacena en un Data Warehouse PostgreSQL.

---

## Arquitectura del Proyecto

El sistema sigue una arquitectura de microservicios orquestada por Docker Compose:

```mermaid
graph LR
    A[CoinGecko API] -->|JSON Raw| B(Servicio ETL - Python)
    B -->|Extract| C{Transform}
    C -->|Split Logic| D[Dimensión: Monedas]
    C -->|Split Logic| E[Hechos: Mercado]
    D -->|Upsert| F[(PostgreSQL DW)]
    E -->|Insert| F

```

### Características Técnicas Clave

* **Extracción Resiliente:** Cliente API personalizado con manejo de errores y logging.
* **Transformación Compleja:** Procesamiento de JSON anidado y separación lógica en DataFrames (Pandas).
* **Carga Relacional Inteligente:**
* Implementación de lógica **UPSERT** (Update/Insert) para evitar duplicados en dimensiones.
* Resolución automática de **Foreign Keys** entre tablas.


* **Docker Healthchecks:** Configuración avanzada para evitar *Race Conditions* entre la base de datos y el script ETL.

---

## Modelo de Datos (Star Schema)

Los datos se almacenan normalizados para optimizar el análisis histórico:

| Tabla | Tipo | Descripción |
| --- | --- | --- |
| **`dim_criptomonedas`** | Dimensión | Catálogo único de activos (Bitcoin, Ethereum, etc.) con sus metadatos estáticos. |
| **`fact_mercado`** | Hechos | Registro transaccional histórico con métricas financieras (Precio, Volumen, Market Cap). |

---

## Instalación y Uso

Puedes ejecutar este proyecto de dos maneras: usando **Docker (Recomendado)** o manualmente en tu entorno local.

### Opción A: Ejecución con Docker (Recomendado)

Esta opción levanta tanto el ETL como una base de datos PostgreSQL aislada automáticamente.

1. **Clonar el repositorio:**
```bash
git clone [https://github.com/donosty/ETL2.git](https://github.com/donosty/ETL2.git)
cd crypto-etl-pipeline

```


2. **Configurar Variables de Entorno:**
Crea un archivo `.env` en la raíz del proyecto basándote en este ejemplo:
```ini
# Archivo: .env
DB_NAME=crypto_db
DB_USER=postgres_docker
DB_PASSWORD=secure_pass_123
# Nota: Docker gestiona el host automáticamente

```


3. **Desplegar la Infraestructura:**
```bash
docker-compose up --build

```


*El sistema esperará a que la base de datos esté saludable antes de iniciar la carga de datos.*
4. **Verificar los datos:**
Puedes conectarte a la base de datos expuesta en el puerto `5435`:
* **Host:** `localhost`
* **Port:** `5435`
* **User/Pass:** Los que definiste en el `.env`



---

### Opción B: Ejecución Local (Python Manual)

Usa esta opción si ya tienes una base de datos PostgreSQL corriendo en tu máquina.

1. **Preparar entorno Python:**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

```


2. **Configurar Base de Datos:**
Asegúrate de tener PostgreSQL corriendo y ejecuta el script `sql/init.sql` para crear las tablas necesarias.
3. **Configurar `.env`:**
```ini
DB_HOST=localhost
DB_PORT=5432
DB_NAME=tu_base_local
DB_USER=tu_usuario
DB_PASSWORD=tu_password

```


4. **Ejecutar el Pipeline:**
```bash
python main.py

```



---

## Estructura del Proyecto

```text
crypto-etl-pipeline/
├── logs/                   # Historial de ejecución (runtime)
├── sql/
│   └── init.sql            # Script de inicialización DDL
├── src/
│   ├── extract.py          # Cliente API CoinGecko
│   ├── transform.py        # Lógica de limpieza y normalización
│   └── load.py             # Carga a SQL con SQLAlchemy
├── .dockerignore           # Exclusiones de Docker
├── .env                    # Variables de entorno (NO SUBIR AL REPO)
├── .gitignore              # Exclusiones de Git
├── docker-compose.yml      # Orquestación de contenedores
├── Dockerfile              # Definición de imagen Python
├── main.py                 # Punto de entrada del ETL
├── README.md               # Documentación
└── requirements.txt        # Dependencias del proyecto

```

---

## Stack Tecnológico

* **Lenguaje:** Python 3.12
* **Librerías:** Pandas, SQLAlchemy, Requests, Psycopg2-binary, Python-dotenv.
* **Base de Datos:** PostgreSQL 15.
* **Infraestructura:** Docker & Docker Compose.

---

Hecho por Donosty
