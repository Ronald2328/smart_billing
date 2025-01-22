class Producto:
    def __init__(self, id, nombre, precio, cantidad):
        self.id = id
        self.nombre = nombre
        self.precio = precio
        self.cantidad = cantidad

class Factura:
    def __init__(self, id, cliente, productos):
        self.id = id
        self.cliente = cliente
        self.productos = productos

    def total(self):
        return sum(producto.precio * producto.cantidad for producto in self.productos)

class Cliente:
    def __init__(self, id, nombre, email):
        self.id = id
        self.nombre = nombre
        self.email = email