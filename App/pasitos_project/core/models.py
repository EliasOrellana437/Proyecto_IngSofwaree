from django.db import models

class PerfilAventurero(models.Model):
    AVATAR_CHOICES = [
        ('avatar1', 'Niño Camisa Roja'),
        ('avatar2', 'Niña Trenzas'),
        ('avatar3', 'Niña Cabello Corto'),
        ('avatar4', 'Niño Chaleco Azul'),
        ('pas_1', 'Icono PAS 1'),
        ('pas_2', 'Icono PAS 2'),
        ('pas_3', 'Icono PAS 3'),
        ('pas_4', 'Icono PAS 4'),
        ('pas_5', 'Icono PAS 5'),
        ('pas_6', 'Icono PAS 6'),
    ]

    nombre_usuario = models.CharField(max_length=50)
    edad = models.IntegerField()
    avatar = models.CharField(max_length=20, choices=AVATAR_CHOICES)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    pin_padres_hash = models.CharField(max_length=128, blank=True, default='', editable=False)

    def __str__(self):
        return f"{self.nombre_usuario} - {self.edad} años"


class Registro(models.Model):
    # Esto genera automáticamente el INT AUTO_INCREMENT PRIMARY KEY
    id_usuario = models.AutoField(primary_key=True)
    
    # Conectamos el registro con el perfil creado. Si el perfil se borra, el registro se borra (on_delete=models.CASCADE)
    perfil = models.ForeignKey(PerfilAventurero, on_delete=models.CASCADE, related_name='registros')
    
    # Guardamos automáticamente la fecha y hora exacta de la creación
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Registro {self.id_usuario} - Perfil: {self.perfil.nombre_usuario} ({self.fecha_creacion})"



class ProgresoFigurasGeometricas(models.Model):
    perfil = models.ForeignKey(PerfilAventurero, on_delete=models.CASCADE, related_name='progreso_figuras')
    figura = models.CharField(max_length=50)  # Ejemplo: 'Circulo', 'Cuadrado', 'Triangulo'
    aciertos = models.IntegerField(default=0)
    intentos_fallidos = models.IntegerField(default=0)
    completado = models.BooleanField(default=False)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Figuras: {self.figura} - {self.perfil.nombre_usuario} (Aciertos: {self.aciertos})"


class ProgresoLienzo(models.Model):
    perfil = models.ForeignKey(PerfilAventurero, on_delete=models.CASCADE, related_name='progreso_lienzo')
    dibujos_realizados = models.IntegerField(default=0)
    usos_borrador = models.IntegerField(default=0)
    completado = models.BooleanField(default=False)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Lienzo - {self.perfil.nombre_usuario} (Dibujos: {self.dibujos_realizados})"


class DibujoGuardado(models.Model):
    perfil = models.ForeignKey(PerfilAventurero, on_delete=models.CASCADE, related_name='dibujos_guardados')
    imagen = models.FileField(upload_to='dibujos/')
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dibujo de {self.perfil.nombre_usuario} ({self.fecha_creacion})"


class Maestro(models.Model):
    perfil = models.ForeignKey(PerfilAventurero, on_delete=models.CASCADE, related_name='maestros')
    nombre = models.CharField(max_length=100)
    especialidad = models.CharField(max_length=100)
    grado = models.CharField(max_length=80, blank=True)
    correo = models.EmailField(blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    institucion = models.CharField(max_length=120, blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} - {self.especialidad}"



    