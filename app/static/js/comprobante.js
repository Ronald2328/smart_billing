// Variables globales
let productosDisponibles = [];
let productosSeleccionados = [];

// Inicialización cuando el DOM está listo
document.addEventListener('DOMContentLoaded', function () {
    // Leer productos desde el tbody oculto
    const tbodyProductos = document.getElementById('productosIniciales');
    productosDisponibles = Array.from(tbodyProductos.rows).map(row => ({
        id: row.dataset.id,
        nombre: row.dataset.nombre,
        precio: parseFloat(row.dataset.precio),
        stock: parseInt(row.dataset.stock)
    }));

    // Inicializar componentes
    toggleComprobanteTipo();
    actualizarTablaProductos();

    // Configurar event listeners
    setupEventListeners();
});

// Configuración de event listeners
function setupEventListeners() {
    // Cerrar sugerencias al hacer clic fuera
    document.addEventListener('click', function (e) {
        if (!e.target.matches('#buscarProducto') && !e.target.closest('.sugerencia-item')) {
            document.getElementById('sugerenciasProductos').style.display = 'none';
        }
    });

    // Cerrar modal al hacer clic fuera
    window.addEventListener('click', function (event) {
        const modal = document.getElementById('productosModal');
        if (event.target === modal) {
            cerrarModal();
        }
    });
}

// Función para alternar entre Boleta y Factura
function toggleComprobanteTipo() {
    const tipoCheck = document.querySelector('input[name="tipo_comprobante"]:checked').value;
    const dniGroup = document.getElementById('dniGroup');
    const rucGroup = document.getElementById('rucGroup');
    const nombreLabel = document.getElementById('nombreLabel');
    const nombreInput = document.getElementById('nombreCliente');

    if (tipoCheck === 'Factura') {
        dniGroup.classList.add('hidden');
        rucGroup.classList.remove('hidden');
        nombreLabel.textContent = 'Razón Social:';
        nombreInput.required = true;
    } else {
        dniGroup.classList.remove('hidden');
        rucGroup.classList.add('hidden');
        nombreLabel.textContent = 'Nombre:';
        nombreInput.required = false;
    }
}

// Función para buscar productos con lógica mejorada
function buscarProductos() {
    const busqueda = document.getElementById('buscarProducto').value.toLowerCase();
    const sugerencias = document.getElementById('sugerenciasProductos');

    sugerencias.innerHTML = '';

    if (busqueda.length < 2) {
        sugerencias.style.display = 'none';
        return;
    }

    // Dividir la consulta del usuario en palabras clave
    const palabrasBusqueda = busqueda
        .replace(/[-:.,/]/g, ' ') // Eliminar caracteres especiales
        .split(/\s+/) // Dividir por espacios
        .filter(palabra => palabra.trim().length > 0); // Filtrar palabras vacías

    // Filtrar productos basados en coincidencias de palabras clave
    const coincidencias = productosDisponibles
        .map(producto => {
            const nombreProducto = producto.nombre.toLowerCase().replace(/[-:.,/]/g, ' ');
            const palabrasProducto = nombreProducto.split(/\s+/);

            // Contar cuántas palabras de la búsqueda coinciden con el nombre del producto
            const coincidenciasPalabras = palabrasBusqueda.filter(palabra =>
                palabrasProducto.some(p => p.includes(palabra))
            ).length;

            return { ...producto, coincidenciasPalabras };
        })
        .filter(producto => producto.coincidenciasPalabras > 0) // Solo productos con coincidencias
        .sort((a, b) => b.coincidenciasPalabras - a.coincidenciasPalabras); // Ordenar por relevancia

    if (coincidencias.length > 0) {
        sugerencias.style.display = 'block';

        coincidencias.forEach(producto => {
            const item = document.createElement('div');
            item.className = 'sugerencia-item';
            item.innerHTML = `
                ${producto.nombre} - S/ ${parseFloat(producto.precio).toFixed(2)}
            `;

            // Usar una función anónima para capturar el contexto del producto actual
            item.onclick = () => {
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
    // Buscar si el producto ya existe en la lista por su ID
    const productoExistente = productosSeleccionados.find(p => p.id === id);

    if (productoExistente) {
        // Incrementar la cantidad si hay suficiente stock
        if (productoExistente.cantidad < parseInt(stock)) {
            productoExistente.cantidad++;
        } else {
            alert(`No hay más unidades disponibles en stock (máximo: ${stock})`);
            return;
        }
    } else {
        // Agregar el producto si no existe en la lista
        productosSeleccionados.push({
            id: id,
            nombre: nombre,
            precio: parseFloat(precio),
            cantidad: 1,
            stock: parseInt(stock)
        });
    }

    // Actualizar la tabla de productos y los totales
    actualizarTablaProductos();
    calcularTotales();

    // Cerrar el modal si está abierto
    cerrarModal();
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
            <td>S/ ${parseFloat(producto.precio).toFixed(2)}</td>
            <td>
                <input type="number" class="cantidad-input" value="${producto.cantidad}" min="1" max="${producto.stock}" onchange="actualizarCantidadProducto(${index}, this.value)">
            </td>
            <td>S/ ${(producto.precio * producto.cantidad).toFixed(2)}</td>
            <td><button class="btn danger" onclick="eliminarProducto(${index})">Eliminar</button></td>
        `;

        tbody.appendChild(tr);
    });

    calcularTotales();
}

// Función para eliminar un producto
function eliminarProducto(index) {
    productosSeleccionados.splice(index, 1);
    actualizarTablaProductos();
    calcularTotales();
}

// Función para actualizar la cantidad de un producto
function actualizarCantidadProducto(index, nuevaCantidad) {
    nuevaCantidad = parseInt(nuevaCantidad);
    const producto = productosSeleccionados[index];
    const maxStock = producto.stock;

    if (nuevaCantidad > 0 && nuevaCantidad <= maxStock) {
        producto.cantidad = nuevaCantidad;
    } else {
        alert(`La cantidad debe estar entre 1 y ${maxStock}`);
        return;
    }

    // Actualizar la tabla de productos y los totales
    actualizarTablaProductos();
    calcularTotales();
}

// Función para calcular totales
function calcularTotales() {
    let subtotalValue = 0;

    productosSeleccionados.forEach(producto => {
        subtotalValue += producto.precio * producto.cantidad;
    });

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

    const tipoComprobante = document.querySelector('input[name="tipo_comprobante"]:checked').value;
    const cliente = {
        tipo_documento: tipoComprobante === 'Factura' ? 'RUC' : 'DNI',
        numero_documento: tipoComprobante === 'Factura'
            ? document.getElementById('ruc').value
            : document.getElementById('dni').value,
        nombre: document.getElementById('nombreCliente').value
    };

    if (tipoComprobante === 'Factura' && !cliente.numero_documento) {
        alert('Para emitir una Factura, debe completar el RUC');
        return false;
    }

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
        subtotal: parseFloat(document.getElementById('subtotal').textContent.replace('S/ ', '')),
        igv: parseFloat(document.getElementById('igv').textContent.replace('S/ ', '')),
        total: parseFloat(document.getElementById('total').textContent.replace('S/ ', ''))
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
            limpiarFormulario(); // Limpiar el formulario después de enviar
        })
        .catch(error => {
            console.error('Error:', error); // Mostrar el error en la consola para depuración
            alert(error.message);
        });
}