from flask import Flask, request, jsonify, render_template, send_file
from flask_mysqldb import MySQL
from reportlab.lib.pagesizes import A8
from reportlab.pdfgen import canvas
import torch
from PIL import Image
import numpy as np
from pathlib import Path
import sys
from datetime import datetime
import os

app = Flask(__name__)

# Configuración de la base de datos MySQL
app.config['MYSQL_USER'] = 'bethox'
app.config['MYSQL_PASSWORD'] = 'btx1234'
app.config['MYSQL_DB'] = 'smart_base'
app.config['MYSQL_HOST'] = 'localhost'
mysql = MySQL(app)

# Configuración de YOLOv5
yolov5_path = Path(r'C:\Users\Betho\mi_entorno\Scripts\yolov5')
sys.path.append(str(yolov5_path))

from models.common import DetectMultiBackend
from utils.augmentations import letterbox
from utils.general import non_max_suppression

model_path = yolov5_path / r'C:\Users\Betho\mi_entorno\Scripts\yolov5\runs\train\exp2\weights\best.pt'
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = DetectMultiBackend(model_path, device=device)

# Diccionario de precios
precios_panes = {
    'Borracho': 8.5,
    'Concha': 8.5,
    'Cono': 9.0,
    'Cuernito': 8.5,
    'Orejita': 9.0,
    'Dona': 9.0,
    'Panque': 9.0,
    'Piedra': 8.5,
    'Taco': 9.0
}

# Variable para almacenar datos temporales de la operación
operacion_actual = {
    "tipo": None,
    "productos": {},
    "total": 0.0
}

# Función para detectar panes
def detectar_panes(img):
    img = Image.open(img).convert('RGB')
    img = letterbox(np.array(img), new_shape=(640, 640))[0]
    img = img.transpose(2, 0, 1)
    img = torch.from_numpy(img).to(device).float() / 255.0
    if img.ndimension() == 3:
        img = img.unsqueeze(0)

    pred = model(img)
    pred = non_max_suppression(pred, 0.25, 0.45)
    
    conteo_panes = {}
    total = 0
    if len(pred[0]) > 0:
        for *xyxy, conf, cls in pred[0]:
            nombre_pan = model.names[int(cls)]
            conteo_panes[nombre_pan] = conteo_panes.get(nombre_pan, 0) + 1
            total += precios_panes[nombre_pan]
    return conteo_panes, total

@app.route('/')
def index():
    return render_template('index.html')

# Ruta para agregar imagen a la operación
@app.route('/agregar_imagen', methods=['POST'])
def agregar_imagen():
    tipo = request.form['tipo']  # "venta" o "compra"
    archivo = request.files['imagen']
    conteo_panes, total = detectar_panes(archivo)

    if operacion_actual["tipo"] is None:
        operacion_actual["tipo"] = tipo

    # Sumar productos detectados
    for pan, cantidad in conteo_panes.items():
        operacion_actual["productos"][pan] = operacion_actual["productos"].get(pan, 0) + cantidad
    operacion_actual["total"] += total

    return jsonify(conteo=operacion_actual["productos"], total=operacion_actual["total"])

# Ruta para registrar la operación en la base de datos
@app.route('/registrar_operacion', methods=['POST'])
def registrar_operacion():
    cursor = mysql.connection.cursor()
    folio = datetime.now().strftime('%Y%m%d%H%M%S')
    tipo = operacion_actual["tipo"]
    fecha = datetime.now()

    # Verificar si hay productos en la operación
    if not operacion_actual["productos"]:
        return jsonify(success=False, error="No hay productos en la operación actual."), 400

    # Registrar en la tabla de compras o ventas
    tabla = 'compras' if tipo == 'compra' else 'ventas'
    for pan, cantidad in operacion_actual["productos"].items():
        cursor.execute("SELECT id, cantidad FROM inventario WHERE nombre = %s", (pan,))
        result = cursor.fetchone()
        if not result:
            return jsonify(success=False, error=f"Producto '{pan}' no encontrado en inventario."), 404
        
        producto_id, cantidad_actual = result
        
        if tipo == 'venta' and cantidad > cantidad_actual:
            return jsonify(success=False, error=f"Stock insuficiente para '{pan}'. Quedan {cantidad_actual} unidades."), 400

        cursor.execute(
            f"INSERT INTO {tabla} (folio, fecha, producto_id, cantidad) VALUES (%s, %s, %s, %s)",
            (folio, fecha, producto_id, cantidad)
        )

        operacion = cantidad if tipo == 'compra' else -cantidad
        cursor.execute("UPDATE inventario SET cantidad = cantidad + %s WHERE id = %s", (operacion, producto_id))

    mysql.connection.commit()
    cursor.close()

    return jsonify(success=True, folio=folio)

# Ruta para generar el ticket en PDF
@app.route('/generar_ticket', methods=['GET'])
def generar_ticket():
    folio = datetime.now().strftime('%Y%m%d%H%M%S')
    ticket_dir = "tickets"
    os.makedirs(ticket_dir, exist_ok=True)

    logo_path = "static/images/logo.jpg"
    ticket_path = os.path.join(ticket_dir, f"ticket_{folio}.pdf")
    pdf = canvas.Canvas(ticket_path, pagesize=A8)
    width, height = A8

    # Configuración del logo como marca de agua
    logo_width = 100  # Ajusta el tamaño del logo
    logo_height = 100
    pdf.saveState()  # Guardar el estado actual del canvas
    pdf.translate((width - logo_width) / 2, (height - logo_height) / 2)  # Centrar el logo
    pdf.setFillAlpha(0.5)  # Establecer transparencia del logo (10%)
    pdf.drawImage(logo_path, 0, 0, width=logo_width, height=logo_height)
    pdf.restoreState()  # Restaurar el estado original del canvas

    # Encabezado del ticket
    top_offset = height - 15  # Espacio inicial desde la parte superior
    line_height = 10         # Espaciado entre líneas
    pdf.setFont("Helvetica-Bold", 7)
    pdf.drawCentredString(width / 2, top_offset, "------ TICKET ------")

    pdf.setFont("Helvetica-Bold", 6)
    pdf.drawCentredString(width / 2, top_offset - line_height, 'Panadería "Ninfa"')
    pdf.drawCentredString(width / 2, top_offset - 2 * line_height, "Calle Benito Juárez 11, Año de Juárez")

    # Espacio extra entre dirección y teléfono
    pdf.drawCentredString(width / 2, top_offset - 3 * line_height, "Tel: (735) 456-7890")

    # Datos del ticket: folio y fecha (alineados a la izquierda)
    data_offset = top_offset - 4 * line_height - 10
    pdf.setFont("Helvetica", 6)
    pdf.drawString(10, data_offset, f"Folio: {folio}")
    pdf.drawString(10, data_offset - line_height, f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Título "Productos"
    y_position = data_offset - 3 * line_height  # Ajuste debajo de los datos
    pdf.setFont("Helvetica-Bold", 6)
    pdf.drawString(10, y_position, "Productos")  # Encabezado de la lista de productos
    y_position -= line_height

    # Lista de productos
    for pan, cantidad in operacion_actual["productos"].items():
        precio_unitario = precios_panes[pan]
        subtotal = cantidad * precio_unitario
        pdf.setFont("Helvetica", 5)
        pdf.drawString(10, y_position, f"{pan}: {cantidad} x ${precio_unitario:.2f} = ${subtotal:.2f}")
        y_position -= line_height

    # Total y mensaje de agradecimiento (Posicionamiento fijo en la parte inferior)
    bottom_offset = 10  # Distancia desde el borde inferior
    pdf.setFont("Helvetica-Bold", 6)
    pdf.drawString(10, bottom_offset + 25, f"TOTAL: ${operacion_actual['total']:.2f}")
    pdf.drawString(10, bottom_offset + 15, "Método de Pago: EFECTIVO")
    pdf.setFont("Helvetica-Bold", 7)
    pdf.drawCentredString(width / 2, bottom_offset, "¡Gracias por su compra!")

    # Guardar el PDF
    pdf.save()

    # Limpia los datos de la operación después de generar el ticket
    operacion_actual["tipo"] = None
    operacion_actual["productos"] = {}
    operacion_actual["total"] = 0
    #resetear_datos()

    return send_file(ticket_path, as_attachment=True)


def resetear_datos():
    global operacion_actual
    # Limpia los datos de la operación después de generar el ticket
    operacion_actual["tipo"] = None
    operacion_actual["productos"] = {}
    operacion_actual["total"] = 0
    
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000)

#aqui queda pa ppapapaapap