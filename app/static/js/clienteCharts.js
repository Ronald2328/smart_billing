import { createPieChart } from './pieChart.js';

const COLOR_PALETTE = {
    top5: ['#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF'],
    otros: '#E0E0E0',
    tipos: ['#ffd700', '#4CAF50', '#2196F3']
};

const prepararDatosCompras = (clientes) => {
    const clientesValidos = clientes.filter(c => 
        c.total_compras != null && c.nombre != null && c.cliente_id != null
    );
    
    const clientesOrdenados = clientesValidos.sort((a, b) => 
        b.total_compras - a.total_compras
    );
    
    const topClientes = clientesOrdenados.slice(0, 5);
    const topNombres = topClientes.map(c => c.nombre);
    const topTotales = topClientes.map(c => c.total_compras);

    const totalOtros = clientesOrdenados.slice(5).reduce((acc, c) => 
        acc + c.total_compras, 0
    );
    
    const clientesConNulos = clientes.filter(c => 
        c.total_compras == null || c.nombre == null || 
        c.id == null || c.dni == null
    );
    const totalNulos = clientesConNulos.reduce((acc, c) => 
        acc + (c.total_compras || 0), 0
    );

    if (totalOtros > 0 || totalNulos > 0) {
        topNombres.push('Otros');
        topTotales.push(totalOtros + totalNulos);
    }

    return {
        labels: topNombres,
        data: topTotales,
        colors: [...COLOR_PALETTE.top5, COLOR_PALETTE.otros]
    };
};

const prepararDatosTipos = (clientes) => {
    const totalesPorTipo = clientes.reduce((acc, c) => {
        if (c.tipo_cliente != null) {
            acc[c.tipo_cliente] = (acc[c.tipo_cliente] || 0) + 1;
        }
        return acc;
    }, {});

    return {
        labels: Object.keys(totalesPorTipo),
        data: Object.values(totalesPorTipo),
        colors: COLOR_PALETTE.tipos
    };
};

const initClienteCharts = (clientes) => {
    const comprasCtx = document.getElementById('comprasChart').getContext('2d');
    const tipoClienteCtx = document.getElementById('tipoClienteChart').getContext('2d');

    const datosCompras = prepararDatosCompras(clientes);
    const datosTipos = prepararDatosTipos(clientes);

    createPieChart(comprasCtx, datosCompras.labels, datosCompras.data, datosCompras.colors);
    createPieChart(tipoClienteCtx, datosTipos.labels, datosTipos.data, datosTipos.colors);
};

export { initClienteCharts };