import matplotlib.pyplot as plt
import io
import urllib, base64
from django.shortcuts import render, get_object_or_404
from .models import Diagnostico


# En auditoria/views.py

def reporte_grafico(request, diagnostico_id):
    diagnostico = get_object_or_404(Diagnostico, pk=diagnostico_id)
    detalles = diagnostico.detalles.all()

    # --- Lógica de Datos ---
    datos_pie = {}
    total_actual = 0
    total_eficiente = 0
    for d in detalles:
        datos_pie[d.tecnologia] = datos_pie.get(d.tecnologia, 0) + d.consumo_kwh_mes
        total_actual += d.consumo_kwh_mes
        total_eficiente += d.consumo_eficiente_kwh_mes

    # --- GRÁFICO 1: PASTEL (Distribución) ---
    fig1, ax1 = plt.subplots()
    ax1.pie(datos_pie.values(), labels=datos_pie.keys(), autopct='%1.1f%%', startangle=90)
    ax1.set_title("Distribución de Consumo")
    
    buf1 = io.BytesIO()
    plt.savefig(buf1, format='png')
    buf1.seek(0)
    # AQUÍ DEFINIMOS uri_pie
    uri_pie = base64.b64encode(buf1.read()).decode('utf-8')
    plt.close(fig1) # Cerramos para no sobrecargar la memoria

    # --- GRÁFICO 2: BARRAS (Ahorro) ---
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    categorias = ['Actual', 'Optimizado']
    valores = [total_actual, total_eficiente]
    
    bars = ax2.bar(categorias, valores, color=['#ff4d4d', '#2eb82e'])
    ax2.set_title("Potencial de Ahorro Mensual (kWh)")
    ax2.bar_label(bars, fmt='%.1f', padding=3)

    buf2 = io.BytesIO()
    plt.savefig(buf2, format='png')
    buf2.seek(0)
    # AQUÍ DEFINIMOS uri_barras
    uri_barras = base64.b64encode(buf2.read()).decode('utf-8')
    plt.close(fig2)

    # --- RETORNO A HTML ---
    return render(request, 'auditoria/grafico.html', {
        'pie_data': uri_pie,
        'bar_data': uri_barras,
        'diagnostico': diagnostico,
        'ahorro_estimado': total_actual - total_eficiente
    })
