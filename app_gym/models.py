# --- START OF FILE models.py (MODIFICADO PARA RELACIÓN 1 A MUCHOS entre Miembro y Clase, y MUCHOS A MUCHOS entre Empleado y Clase) ---

from django.db import models

# ==========================================
# MODELO: CLASE (Primero la clase porque Miembro y Empleado la referenciarán)
# ==========================================
class Clase(models.Model):
    nombre_clase = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    horario = models.CharField(max_length=50) # Ejemplo: "Lunes 10:00-11:00"
    duracion_minutos = models.IntegerField()
    cupo_maximo = models.IntegerField()
    nivel_dificultad = models.CharField(
        max_length=20,
        choices=[
            ('Principiante', 'Principiante'),
            ('Intermedio', 'Intermedio'),
            ('Avanzado', 'Avanzado'),
        ],
        default='Principiante'
    )
    # NO hay ForeignKeys o ManyToMany a Empleado aquí si el ManyToMany está en Empleado.
    # El related_name desde Empleado hará el trabajo.

    def __str__(self):
        return self.nombre_clase

# ==========================================
# MODELO: MIEMBRO (Ahora con ForeignKey a Clase)
# ==========================================
class Miembro(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    fecha_nacimiento = models.DateField()
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    fecha_inscripcion = models.DateField(auto_now_add=True)
    membresia_activa = models.BooleanField(default=True)
    imagen = models.ImageField(upload_to='miembros_imagenes/', blank=True, null=True)

    # NUEVO CAMPO: ForeignKey a Clase (RELACIÓN 1 A MUCHOS)
    # Un Miembro puede estar en UNA Clase (o ninguna, por eso blank=True, null=True)
    # Si la clase se elimina, este campo se pone a NULL (SET_NULL)
    clase_inscrita = models.ForeignKey(
        Clase,
        on_delete=models.SET_NULL,
        related_name='miembros', # Desde una clase, puedes obtener todos sus miembros con clase_instancia.miembros.all()
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

# ==========================================
# MODELO: EMPLEADO (AHORA CON ManyToManyField a Clase)
# ==========================================
class Empleado(models.Model):
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    fecha_contratacion = models.DateField(auto_now_add=True)
    puesto = models.CharField(max_length=100) # Ej: "Instructor", "Recepcionista", "Gerente"
    salario = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=15, blank=True, null=True)
    
    # NUEVO CAMPO: ManyToManyField a Clase (RELACIÓN MUCHOS A MUCHOS)
    # Un Empleado puede impartir MÚLTIPLES Clases.
    # Una Clase puede ser impartida por MÚLTIPLES Empleados.
    clases_impartidas = models.ManyToManyField(
        Clase,
        related_name='instructores', # Desde una clase, puedes obtener sus instructores con clase_instancia.instructores.all()
        blank=True # Un empleado puede no tener clases asignadas al principio
    )

    def __str__(self):
        return f"{self.nombre} {self.apellido} ({self.puesto})"

# --- END OF FILE models.py (MODIFICADO PARA RELACIÓN 1 A MUCHOS entre Miembro y Clase, y MUCHOS A MUCHOS entre Empleado y Clase) ---