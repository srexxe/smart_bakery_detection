CREATE DATABASE IF NOT EXISTS smart_base;
USE smart_base;

CREATE TABLE IF NOT EXISTS inventario (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(20) NOT NULL UNIQUE,
    cantidad INT NOT NULL DEFAULT 0,
    precio DECIMAL(10, 2) NOT NULL,
    advertencia_stock INT NOT NULL DEFAULT 5
);

CREATE TABLE IF NOT EXISTS ventas (
    venta_id INT AUTO_INCREMENT PRIMARY KEY,
    folio VARCHAR(20) NOT NULL,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    producto_id INT NOT NULL,
    cantidad INT NOT NULL,
    CONSTRAINT fk_productID FOREIGN KEY (producto_id) REFERENCES inventario(id)
);

CREATE TABLE IF NOT EXISTS compras (
    compra_id INT AUTO_INCREMENT PRIMARY KEY,
    folio VARCHAR(20) NOT NULL,
    fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
    producto_id INT NOT NULL,
    cantidad INT NOT NULL,
    CONSTRAINT fk_productID2 FOREIGN KEY (producto_id) REFERENCES inventario(id)
);

INSERT INTO inventario (nombre, cantidad, precio)
VALUES
    ('Concha', 20, 8.5),
    ('Cono', 20, 9.0),
    ('Cuernito', 20, 8.5),
    ('Orejita', 20, 9.0),
    ('Dona', 20, 9.0),
    ('Panque', 20, 9.0),
    ('Piedra', 20, 8.5),
    ('Taco', 20, 9.0),
    ('Borracho', 20, 8.5)
ON DUPLICATE KEY UPDATE
    cantidad = VALUES(cantidad),
    precio = VALUES(precio);
