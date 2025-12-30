from django.contrib import admin
from .models import Empresa, Diagnostico, DetalleEquipo


#@admin.register(Empresa)
#class EmpresaAdmin(admin.ModelAdmin):
#   list_display = ('nombre', 'sector', 'tamano') # Para ve los datos en la lista principal

class DetalleEquipoInline(admin.TabularInline):
    model = DetalleEquipo
    extra = 1 # Muestra una fila vacía para llenar
    readonly_fields = ('consumo_kwh_mes',)

@admin.register(Diagnostico)
class DiagnosticoAdmin(admin.ModelAdmin):
    # esto permite que veas la tarifa y consumo total
    readonly_fields = ('tarifa', 'consumo_total_kwh_mes',)
    list_display = ('empresa', 'tension', 'demanda_kw', 'tarifa', 'consumo_total_kwh_mes')
    inlines = [DetalleEquipoInline] # pone la tabla de equipos abajo

admin.site.register(Empresa)   
    
