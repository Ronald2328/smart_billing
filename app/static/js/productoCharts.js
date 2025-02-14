import { createBarChart, createLineChart } from './chartModules.js';

const initProductoCharts = (productos) => {
    // Preparar datos para productos con mayor stock
    const stockData = productos
        .sort((a, b) => b.unidades_disponibles - a.unidades_disponibles)
        .slice(0, 10);

    const stockCtx = document.getElementById('stockChart').getContext('2d');
    createBarChart(
        stockCtx,
        stockData.map(p => p.nombre_producto),
        stockData.map(p => p.unidades_disponibles),
        {
            backgroundColor: '#36A2EB'
        }
    );

    // Preparar datos para margen de ganancia
    const margenData = productos
        .map(p => ({
            nombre: p.nombre_producto,
            margen: p.precio_venta - p.precio_compra
        }))
        .sort((a, b) => b.margen - a.margen)
        .slice(0, 10);

    const margenCtx = document.getElementById('margenChart').getContext('2d');
    createBarChart(
        margenCtx,
        margenData.map(p => p.nombre),
        margenData.map(p => p.margen),
        {
            backgroundColor: '#4CAF50'
        }
    );

    // Preparar datos para productos con stock crítico
    const stockCritico = productos
        .filter(p => p.unidades_disponibles < 10)
        .sort((a, b) => a.unidades_disponibles - b.unidades_disponibles);

    const stockCriticoCtx = document.getElementById('stockCriticoChart').getContext('2d');
    createLineChart(
        stockCriticoCtx,
        stockCritico.map(p => p.nombre_producto),
        stockCritico.map(p => p.unidades_disponibles),
        {
            borderColor: '#FF6384',
            backgroundColor: 'rgba(255, 99, 132, 0.1)'
        }
    );
};

export { initProductoCharts };