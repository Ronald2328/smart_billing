// Variables globales
let productosDisponibles = [];
let productosSeleccionados = [];

// Inicialización cuando el DOM está listo
document.addEventListener('DOMContentLoaded', function() {
    // Obtener productos del template
    productosDisponibles = window.productosIniciales || [];
    
    // Inicializar componentes
    toggleComprobanteTipo();
    actualizarTablaProductos();
    
    // Configurar event listeners
    setupEventListeners();
});

// Configuración de event listeners
function setupEventListeners() {
    // Cerrar sugerencias al hacer clic fuera
    document.addEventListener('click', function(e) {
        if (!e.target.matches('#buscarProducto') && !e.target.closest('.sugerencia-item')) {
            document.getElementById('sugerenciasProductos').style.display = 'none';
        }
    });
    
    // Cerrar modal al hacer clic fuera
    window.onclick = function(event) {
        const modal = document.getElementById('productosModal');
        if (event.target == modal) {
            cerrarModal();
        }
    };
}

// Función para alternar entre Boleta y Factura
function toggleComprobanteTipo() {
    const tipoCheck = document.getElementById('tipoComprobante');
    const comprobanteLabel = document.getElementById('comprobanteLabel');
    const dniGroup = document.getElementById('dniGroup');
    const rucGroup = document.getElementById('rucGroup');
    const nombreLabel = document.getElementById('nombreLabel');
    const nombreInput = document.getElementById('nombreCliente');
    
    if (tipoCheck.checked) {
        // Factura
        comprobanteLabel.textContent = 'Factura';
        dniGroup.classList.add('hidden');
        rucGroup.classList.remove('hidden');
        nombreLabel.textContent = 'Razón Social:';
        nombreInput.required = true;
    } else {
        // Boleta
        comprobanteLabel.textContent = 'Boleta';
        dniGroup.classList.remove('hidden');
        rucGroup.classList.add('hidden');
        nombreLabel.textContent = 'Nombre:';
        nombreInput.required = false;
    }
}

// Función para buscar productos
function buscarProductos() {
    const busqueda = document.getElementById('buscarProducto').value.toLowerCase();
    const sugerencias = document.getElementById('sugerenciasProductos');
    
    sugerencias.innerHTML = '';
    
    if (busqueda.length < 2) {
        sugerencias.style.display = 'none';
        return;
    }
    
    const coincidencias = productosDisponibles.filter(producto => 
        producto.nombre.toLowerCase().includes(busqueda)
    );
    
    if (coincidencias.length > 0) {
        sugerencias.style.display = 'block';
        
        coincidencias.forEach(producto => {
            const item = document.createElement('div');
            item.className = 'sugerencia-item';
            item.innerHTML = `
                <span>${producto.nombre}</span>
                <span class="precio-sugerencia">S/ ${parseFloat(producto.precio).toFixed(2)}</span>
            `;
            item.onclick = function() {
                seleccionarProducto(producto.id, producto.nombre, producto.precio, producto.stock);
                document.getElementById('buscarProducto').value = '';
                sugerencias.style.display = 'none';
            };
            sugerencias.appendChild(item);
        });
    } else {
        sugerencias.style.display = 'none';
    }
}

// Funciones para el modal
function mostrarTodosProductos() {
    document.getElementById('productosModal').style.display = 'block';
}

function cerrarModal() {
    document.getElementById('productosModal').style.display = 'none';
}

function filtrarProductosModal() {
    const filtro = document.getElementById('filtroProductos').value.toLowerCase();
    const filas = document.getElementById('listaProductosModal').getElementsByTagName('tr');
    
    Array.from(filas).forEach(fila => {
        const nombreProducto = fila.cells[0].textContent.toLowerCase();
        fila.style.display = nombreProducto.includes(filtro) ? '' : 'none';
    });
}

// Función para seleccionar un producto
function seleccionarProducto(id, nombre, precio, stock) {
    cerrarModal();
    
    const productoExistente = productosSeleccionados.find(p => p.id === id);
    
    if (productoExistente) {
        if (productoExistente.cantidad < stock) {
            productoExistente.cantidad++;
            actualizarTablaProductos();
        } else {
            alert(`No hay más unidades disponibles en stock (máximo: ${stock})`);
        }
    } else {
        productosSeleccionados.push({
            id: id,
            nombre: nombre,
            precio: parseFloat(precio),
            precioOriginal: parseFloat(precio),
            cantidad: 1,
            stock: parseInt(stock)
        });
        actualizarTablaProductos();
    }
    
    calcularTotales();
}

// Función para actualizar la tabla de productos
function actualizarTablaProductos() {
    const tbody = document.getElementById('listaProductos');
    const noProductsMessage = document.getElementById('noProductsMessage');
    
    tbody.innerHTML = '';
    
    if (productosSeleccionados.length === 0) {
        noProductsMessage.style.display = 'block';
        return;
    }
    
    noProductsMessage.style.display = 'none';
    
    productosSeleccionados.forEach((producto, index) => {
        const tr = document.createElement('tr');
        
        tr.innerHTML = `
            <td>${producto.nombre}</td>
            <td>
                <input type="number" 
                       min="0.01" 
                       step="0.01" 
                       value="${producto.precio.toFixed(2)}" 
                       class="precio-input" 
                       onchange="actualizarPrecioProducto(${index}, this.value)">
            </td>
            <td>
                <input type="number" 
                       min="1" 
                       max="${producto.stock}" 
                       value="${producto.cantidad}" 
                       class="cantidad-input" 
                       onchange="actualizarCantidadProducto(${index}, this.value)">
            </td>
            <td class="subtotal-cell">S/ ${(producto.precio * producto.cantidad).toFixed(2)}</td>
            <td>
                <button type="button" class="btn-delete" onclick="eliminarProducto(${index})" title="Eliminar producto">
                    <i class="fas fa-trash-alt"></i>
                </button>
            </td>
        `;
        
        tbody.appendChild(tr);
    });
}

// Función para actualizar el precio de un producto
function actualizarPrecioProducto(index, nuevoPrecio) {
    nuevoPrecio = parseFloat(nuevoPrecio);
    
    if (nuevoPrecio > 0) {
        productosSeleccionados[index].precio = nuevoPrecio;
    } else {
        productosSeleccionados[index].precio = productosSeleccionados[index].precioOriginal;
    }
    
    actualizarTablaProductos();
    calcularTotales();
}

// Función para actualizar la cantidad de un producto
function actualizarCantidadProducto(index, nuevaCantidad) {
    nuevaCantidad = parseInt(nuevaCantidad);
    const maxStock = productosSeleccionados[index].stock;
    
    if (nuevaCantidad > 0 && nuevaCantidad <= maxStock) {
        productosSeleccionados[index].cantidad = nuevaCantidad;
    } else if (nuevaCantidad > maxStock) {
        productosSeleccionados[index].cantidad = maxStock;
        alert(`Solo hay ${maxStock} unidades disponibles en stock.`);
    } else {
        productosSeleccionados[index].cantidad = 1;
    }
    
    actualizarTablaProductos();
    calcularTotales();
}

// Función para eliminar un producto
function eliminarProducto(index) {
    productosSeleccionados.splice(index, 1);
    actualizarTablaProductos();
    calcularTotales();
}

// Función para calcular totales
function calcularTotales() {
    let subtotalValue = 0;
    
    productosSeleccionados.forEach(producto => {
        subtotalValue += producto.precio * producto.cantidad;
    });
    
    // En Perú, el precio ya incluye IGV (18%), así que calculamos al revés
    const totalConIgv = subtotalValue;
    const igvValue = totalConIgv - (totalConIgv / 1.18);
    const subtotalSinIgv = totalConIgv - igvValue;
    
    document.getElementById('subtotal').textContent = `S/ ${subtotalSinIgv.toFixed(2)}`;
    document.getElementById('igv').textContent = `S/ ${igvValue.toFixed(2)}`;
    document.getElementById('total').textContent = `S/ ${totalConIgv.toFixed(2)}`;
}

// Función para limpiar el formulario
function limpiarFormulario() {
    productosSeleccionados = [];
    actualizarTablaProductos();
    
    document.getElementById('comprobanteForm').reset();
    
    document.getElementById('subtotal').textContent = 'S/ 0.00';
    document.getElementById('igv').textContent = 'S/ 0.00';
    document.getElementById('total').textContent = 'S/ 0.00';
    
    toggleComprobanteTipo();
}

// Función para enviar el formulario
function submitComprobante() {
    if (productosSeleccionados.length === 0) {
        alert('Debe agregar al menos un producto al comprobante');
        return false;
    }
    
    const tipoComprobante = document.getElementById('tipoComprobante').checked ? 'Factura' : 'Boleta';
    const cliente = {
        tipo_documento: tipoComprobante === 'Factura' ? 'RUC' : 'DNI',
        numero_documento: tipoComprobante === 'Factura' ? 
                          document.getElementById('ruc').value : 
                          document.getElementById('dni').value,
        nombre: document.getElementById('nombreCliente').value
    };
    
    if (tipoComprobante === 'Factura') {
        if (!cliente.numero_documento || !cliente.nombre) {
            alert('Para emitir una Factura, debe completar RUC y Razón Social');
            return false;
        }
    }
    
    let subtotalValue = 0;
    productosSeleccionados.forEach(producto => {
        subtotalValue += producto.precio * producto.cantidad;
    });
    
    const totalConIgv = subtotalValue;
    const igvValue = totalConIgv - (totalConIgv / 1.18);
    const subtotalSinIgv = totalConIgv - igvValue;
    
    const datosComprobante = {
        tipo_comprobante: tipoComprobante,
        cliente: cliente,
        productos: productosSeleccionados.map(p => ({
            id: p.id,
            nombre: p.nombre,
            precio_unitario: p.precio,
            cantidad: p.cantidad,
            subtotal: p.precio * p.cantidad
        })),
        subtotal: subtotalSinIgv,
        igv: igvValue,
        total: totalConIgv
    };
    
    // Enviar datos al backend
    fetch('/emitir_comprobante', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(datosComprobante)
    })
    .then(response => {
        if (response.ok) {
            return response.json();
        }
        throw new Error('Error al emitir el comprobante');
    })
    .then(data => {
        window.location.href = '/comprobante_emitido';
    })
    .catch(error => {
        alert(error.message);
    });
    
    return false;
}