# vidgen-backend

## Requisitos

- Windows con Docker Desktop corriendo.
- gflow instalado y autorizado:
  ```
  gflow auth login
  gflow auth accept-upload-terms
  ```

## Primera vez

```
vidgen.bat init
```

./venv con Python 3.13, dependencias, ffmpeg, `.env`, contenedores (Postgres/Redis),
migraciones, modelo de Whisper, y deja la API y el worker corriendo.

Si ya manejas tu propio entorno con `uv` o Poetry en vez del `venv` estándar:

```
vidgen.bat init --skip-env
```

Se salta la creación del venv y el `pip install -r requirements.txt`

## Después

```
Cambiar env GFLOW_BIN por la ruta de gflow 

vidgen.bat run - arranca la API y el worker (y los contenedores si hacían falta)
vidgen.bat stop - los detiene
vidgen.bat migrate - aplica migraciones nuevas de Alembic
```
