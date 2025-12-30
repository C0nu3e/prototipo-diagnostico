from django.db import models

class Empresa(models.Model):
    # Campos obligatorios
    nombre = models.CharField(max_length=255)
    sector = models.CharField(max_length=100)
    subsector = models.CharField(max_length=150)
    tamano = models.CharField(max_length=50)

    def __str__(self):
        return self.nombre

class Diagnostico(models.Model):
    empresa = models.ForeignKey(Empresa, on_delete=models.CASCADE)
    # 1= Baja tensión, 2= Media tension [cite: 82, 97]
    tension = models.IntegerField(choices=[(1, 'Baja Tensión'), (2, 'Media Tensión')])
    demanda_kw = models.FloatField() # [cite: 99]
    tarifa = models.CharField(max_length=100, editable=False) # [cite:101]

    consumo_total_kwh_mes = models.FloatField(default=0, editable=False)

    def calcular_total(self):
        # Suma los consumos de los equipos hijos
        total = sum(item.consumo_kwh_mes for item in self.detalles.all())
        self.consumo_total_kwh_mes = total
        #Guardamos solo el campo actualizado para evitar bucles
        Diagnostico.objects.filter(pk=self.pk).update(consumo_total_kwh_mes=total)
        return total
        
    def save(self, *args, **kwargs):
        #Lógica de Tarifas del PDF [cite: 102-103]
        if self.tension ==1:
            self.tarifa = "PDBT" if self.demanda_kw <= 25 else "GDBT"
        else:
            self.tarifa = "GDMTO" if self.demanda_kw < 100 else "GDMTHO"
        super().save(*args, **kwargs)

class DetalleEquipo(models.Model):
    diagnostico = models.ForeignKey(Diagnostico, on_delete=models.CASCADE, related_name='detalles')

    TIPO_EQUIPO = [
        ('MOTORES', 'Motores Eléctricos'),
        ('BOMBAS', 'Bombas'),
        ('HVAC', 'Aire Acondicionado'),
        ('ILUMINACIN', 'Iluminacion'),
    ]
    tecnologia = models.CharField(max_length=50, choices=TIPO_EQUIPO)
    cantidad = models.PositiveIntegerField(default=1)
    consumo_eficiente_kwh_mes = models.FloatField(editable=False, default=0)

    #Potencia y Unidad (Conversion Automatica)
    potencia_original = models.FloatField(help_text="Ingresa el valor de la placa")
    UNIDADES = [('KW', 'KW'), ('HP', 'HP'), ('BTU', 'BTU/h'), ('TR', 'Toneladas Refrigeracion')]
    unidad = models.CharField(max_length=5, choices=UNIDADES, default='KW')

    horas_dia = models.FloatField(help_text="0 a 24")
    dias_mes = models.FloatField(help_text="0 a 31")

    # Resultados automáticos
    consumo_kwh_mes = models.FloatField(editable=False, default=0)

    def save(self, *args, **kwargs):

        # 1. Realiza el cálculo de este equipo (HP a KW, etc)
        potencia_en_kw = self.potencia_original
        if self.unidad == 'HP':
            potencia_en_kw = self.potencia_original * 0.746
        elif self.unidad == 'BTU':
            potencia_en_kw = self.potencia_original / 3412
        elif self.unidad == 'TR':
            potencia_en_kw = self.potencia_original * 3.516

        # 2. Calcular consumo 
        self.consumo_kwh_mes = self.cantidad * potencia_en_kw * self.horas_dia * self.dias_mes
        super().save(*args, **kwargs)

        # 3. Calculo de ahorro: Supongamos un 15% de mejora con equipos eficientes
        self.consumo_eficientes_kwh_mes = self.consumo_kwh_mes * 0.85

        # 4. EL AVISO LLAMA AL METODO DEL PADRE PARA ACTUALIZAR EL TOTAL GLOBAL
        self.diagnostico.calcular_total()

        
