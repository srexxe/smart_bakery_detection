# Smart Bakery

Aplicacion web para registrar compras y ventas de pan, detectar productos con YOLOv5 y generar tickets en PDF.

## Requisitos

- Python 3.10 o superior
- MySQL en ejecucion
- Git

## Archivos incluidos en el repositorio

- `app.py`
- `requirements.txt`
- `database_init.sql`
- `.env.example`
- `iniciar_smart_bakery.bat`
- `importar_base_datos.bat`
- `static/`
- `templates/`

## Archivos que no deberias subir

- `.env`
- `tickets/*.pdf`
- `models/best.pt`
- salidas generadas por entrenamiento en `yolov5/runs/`

## Dependencias externas del proyecto

Este repositorio espera estos recursos para funcionar:

1. La carpeta `yolov5/` dentro del proyecto, o una ruta configurada en `YOLOV5_PATH`.
2. El archivo `models/best.pt`, o una ruta configurada en `YOLO_MODEL_PATH`.

Si no quieres subir esos archivos a GitHub, puedes compartirlos aparte por Drive, USB o carpeta comprimida.

## Configuracion

1. Copia `.env.example` como `.env`.
2. Ajusta en `.env` los datos de MySQL y, si hace falta, las rutas de YOLOv5 y del modelo.

Variables principales:

- `MYSQL_HOST`
- `MYSQL_PORT`
- `MYSQL_DB`
- `MYSQL_USER`
- `MYSQL_PASSWORD`
- `YOLOV5_PATH`
- `YOLO_MODEL_PATH`
- `FLASK_HOST`
- `FLASK_PORT`

## Instalacion manual

1. Clona este repositorio.
2. Crea y activa un entorno virtual.
3. Instala dependencias:

```powershell
pip install -r requirements.txt
```

4. Importa la base de datos con `importar_base_datos.bat` o con `database_init.sql`.
5. Coloca `yolov5/` y `models/best.pt` en las rutas esperadas.
6. Ejecuta la aplicacion:

```powershell
python app.py
```

La app inicia por defecto en `http://127.0.0.1:5000`.

## Ejecucion facil en Windows

Usa estos archivos por doble clic:

- `importar_base_datos.bat`: importa la base de datos usando los valores de `.env`.
- `iniciar_smart_bakery.bat`: crea `.venv` si hace falta, instala dependencias y ejecuta la app.

## Base de datos

`database_init.sql` crea:

- Base de datos `smart_base`
- Tabla `inventario`
- Tabla `ventas`
- Tabla `compras`
- Datos iniciales del inventario

Importacion manual alternativa:

```powershell
mysql -u root -p < database_init.sql
```

## Estructura recomendada para entrega

Consulta `PAQUETE_ENTREGA.md` para ver la estructura exacta que conviene compartir con otra persona.
