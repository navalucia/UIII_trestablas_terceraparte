# app_gym/views.py

from django.shortcuts import render, redirect, get_object_or_404
from .models import Miembro, Clase, Empleado
from django.contrib import messages
from django.http import HttpResponse

def inicio_gym(request):
    context = {}
    return render(request, 'app_gym/inicio.html', context)

# --- VISTAS PARA MIEMBROS ---

def agregar_miembro(request):
    clases_disponibles = Clase.objects.all().order_by('nombre_clase')
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        apellido = request.POST.get('apellido')
        fecha_nacimiento = request.POST.get('fecha_nacimiento')
        email = request.POST.get('email')
        telefono = request.POST.get('telefono', '')
        membresia_activa = request.POST.get('membresia_activa') == 'on'
        imagen = request.FILES.get('imagen')
        clase_id = request.POST.get('clase_inscrita') # Obtener el ID de la clase seleccionada

        clase_inscrita_obj = None
        if clase_id: # Solo intenta obtener la clase si se seleccionó una
            clase_inscrita_obj = get_object_or_404(Clase, pk=clase_id)

        Miembro.objects.create(
            nombre=nombre,
            apellido=apellido,
            fecha_nacimiento=fecha_nacimiento,
            email=email,
            telefono=telefono,
            membresia_activa=membresia_activa,
            imagen=imagen,
            clase_inscrita=clase_inscrita_obj # Asignar el objeto Clase
        )
        messages.success(request, 'Miembro agregado exitosamente!')
        return redirect('ver_miembros')
    context = {'clases_disponibles': clases_disponibles}
    return render(request, 'miembros/agregar_miembros.html', context)


def ver_miembros(request):
    try:
        # Usar select_related para traer la información de la clase en la misma consulta
        miembros = Miembro.objects.all().select_related('clase_inscrita').order_by('apellido', 'nombre')
        if not miembros.exists():
            messages.info(request, "No hay miembros registrados para mostrar. ¡Añade algunos!")
        context = {'miembros': miembros}
        return render(request, 'miembros/ver_miembros.html', context)
    except Exception as e:
        messages.error(request, f"Ocurrió un error al cargar los miembros: {e}")
        return render(request, 'app_gym/inicio.html', {'error_message': str(e)})


def actualizar_miembro(request, pk):
    miembro = get_object_or_404(Miembro, pk=pk)
    clases_disponibles = Clase.objects.all().order_by('nombre_clase')

    if request.method == 'POST':
        miembro.nombre = request.POST.get('nombre')
        miembro.apellido = request.POST.get('apellido')
        miembro.fecha_nacimiento = request.POST.get('fecha_nacimiento')
        miembro.email = request.POST.get('email')
        miembro.telefono = request.POST.get('telefono', '')
        miembro.membresia_activa = request.POST.get('membresia_activa') == 'on'

        clase_id = request.POST.get('clase_inscrita')
        if clase_id:
            miembro.clase_inscrita = get_object_or_404(Clase, pk=clase_id)
        else:
            miembro.clase_inscrita = None # Si no se selecciona ninguna, se pone a NULL

        if 'imagen' in request.FILES:
            # Si ya tiene una imagen, la elimina antes de guardar la nueva
            if miembro.imagen:
                miembro.imagen.delete(save=False) # save=False para no guardar la instancia aún
            miembro.imagen = request.FILES['imagen']
        elif 'borrar_imagen' in request.POST: # Opción para borrar la imagen existente
            if miembro.imagen:
                miembro.imagen.delete(save=False)
            miembro.imagen = None

        miembro.save()
        messages.info(request, 'Miembro actualizado exitosamente!')
        return redirect('ver_miembros')

    context = {
        'miembro': miembro,
        'clases_disponibles': clases_disponibles
    }
    return render(request, 'miembros/actualizar_miembros.html', context)


def borrar_miembro(request, pk):
    miembro = get_object_or_404(Miembro, pk=pk)
    if request.method == 'POST':
        if miembro.imagen: # Eliminar la imagen asociada si existe
            miembro.imagen.delete()
        miembro.delete()
        messages.error(request, 'Miembro eliminado correctamente.')
        return redirect('ver_miembros')
    context = {'miembro': miembro}
    return render(request, 'miembros/confirmar_borrar_miembros.html', context)


# --- VISTAS PARA CLASES ---

def agregar_clase(request):
    if request.method == 'POST':
        nombre_clase = request.POST.get('nombre_clase')
        descripcion = request.POST.get('descripcion')
        horario = request.POST.get('horario')
        duracion_minutos = request.POST.get('duracion_minutos')
        cupo_maximo = request.POST.get('cupo_maximo')
        nivel_dificultad = request.POST.get('nivel_dificultad')

        try:
            Clase.objects.create(
                nombre_clase=nombre_clase,
                descripcion=descripcion,
                horario=horario,
                duracion_minutos=int(duracion_minutos),
                cupo_maximo=int(cupo_maximo),
                nivel_dificultad=nivel_dificultad,
            )
            messages.success(request, 'Clase agregada exitosamente!')
            return redirect('ver_clases')
        except ValueError:
            messages.error(request, 'Error: Duración y cupo deben ser números enteros.')
        except Exception as e:
            messages.error(request, f'Error al agregar la clase: {e}')

    return render(request, 'clases/agregar_clase.html')


def ver_clases(request):
    try:
        clases = Clase.objects.all().order_by('horario', 'nombre_clase')
        if not clases.exists():
            messages.info(request, "No hay clases registradas para mostrar. ¡Añade algunas!")
        context = {'clases': clases}
        return render(request, 'clases/ver_clases.html', context)
    except Exception as e:
        messages.error(request, f"Ocurrió un error al cargar las clases: {e}")
        return render(request, 'app_gym/inicio.html', {'error_message': str(e)})


def actualizar_clase(request, pk):
    clase = get_object_or_404(Clase, pk=pk)
    
    if request.method == 'POST':
        nombre_clase_post = request.POST.get('nombre_clase')
        descripcion_post = request.POST.get('descripcion')
        horario_post = request.POST.get('horario')
        duracion_minutos_post_str = request.POST.get('duracion_minutos')
        cupo_maximo_post_str = request.POST.get('cupo_maximo')
        nivel_dificultad_post = request.POST.get('nivel_dificultad')
        
        try:
            clase.nombre_clase = nombre_clase_post
            clase.descripcion = descripcion_post
            clase.horario = horario_post
            clase.nivel_dificultad = nivel_dificultad_post
            
            clase.duracion_minutos = int(duracion_minutos_post_str)
            clase.cupo_maximo = int(cupo_maximo_post_str)
            
            clase.save()
            messages.info(request, 'Clase actualizada exitosamente!')
            return redirect('ver_clases')
        except ValueError as ve:
            messages.error(request, f'Error: Duración y cupo deben ser números enteros válidos. Detalle: {ve}')
        except Exception as e:
            messages.error(request, f'Error inesperado al actualizar la clase: {e}')

    context = {
        'clase': clase,
        'niveles_dificultad': Clase.nivel_dificultad.field.choices
    }
    return render(request, 'clases/actualizar_clase.html', context)


def borrar_clase(request, pk):
    clase = get_object_or_404(Clase, pk=pk)
    if request.method == 'POST':
        clase.delete()
        messages.error(request, 'Clase eliminada correctamente.')
        return redirect('ver_clases')
    context = {'clase': clase}
    return render(request, 'clases/confirmar_borrar_clase.html', context)


# --- VISTAS PARA EMPLEADOS (Nuevas) ---

def agregar_empleado(request):
    clases_disponibles = Clase.objects.all().order_by('nombre_clase')
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        apellido = request.POST.get('apellido')
        puesto = request.POST.get('puesto')
        salario = request.POST.get('salario')
        email = request.POST.get('email')
        telefono = request.POST.get('telefono', '')
        clases_ids = request.POST.getlist('clases_impartidas') # getlist para ManyToMany

        try:
            empleado = Empleado.objects.create(
                nombre=nombre,
                apellido=apellido,
                puesto=puesto,
                salario=float(salario) if salario else None,
                email=email,
                telefono=telefono,
            )
            # Asignar las clases ManyToMany
            if clases_ids:
                clases_seleccionadas = Clase.objects.filter(pk__in=clases_ids)
                empleado.clases_impartidas.set(clases_seleccionadas) # set() para ManyToMany

            messages.success(request, 'Empleado agregado exitosamente!')
            return redirect('ver_empleados')
        except ValueError:
            messages.error(request, 'Error: El salario debe ser un número válido.')
        except Exception as e:
            messages.error(request, f'Error al agregar el empleado: {e}')

    context = {'clases_disponibles': clases_disponibles}
    return render(request, 'empleados/agregar_empleado.html', context)


def ver_empleados(request):
    try:
        # Usar prefetch_related para ManyToMany
        empleados = Empleado.objects.all().prefetch_related('clases_impartidas').order_by('apellido', 'nombre')
        if not empleados.exists():
            messages.info(request, "No hay empleados registrados para mostrar. ¡Añade algunos!")
        context = {'empleados': empleados}
        return render(request, 'empleados/ver_empleados.html', context)
    except Exception as e:
        messages.error(request, f"Ocurrió un error al cargar los empleados: {e}")
        return render(request, 'app_gym/inicio.html', {'error_message': str(e)})


def actualizar_empleado(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    clases_disponibles = Clase.objects.all().order_by('nombre_clase')

    if request.method == 'POST':
        empleado.nombre = request.POST.get('nombre')
        empleado.apellido = request.POST.get('apellido')
        empleado.puesto = request.POST.get('puesto')
        salario_str = request.POST.get('salario')
        empleado.email = request.POST.get('email')
        empleado.telefono = request.POST.get('telefono', '')
        clases_ids = request.POST.getlist('clases_impartidas')

        try:
            empleado.salario = float(salario_str) if salario_str else None
            empleado.save()

            # Actualizar las clases ManyToMany
            if clases_ids:
                clases_seleccionadas = Clase.objects.filter(pk__in=clases_ids)
                empleado.clases_impartidas.set(clases_seleccionadas) # set() para ManyToMany
            else:
                empleado.clases_impartidas.clear() # Si no se selecciona ninguna, se quitan todas

            messages.info(request, 'Empleado actualizado exitosamente!')
            return redirect('ver_empleados')
        except ValueError:
            messages.error(request, 'Error: El salario debe ser un número válido.')
        except Exception as e:
            messages.error(request, f'Error inesperado al actualizar el empleado: {e}')

    # Obtener las IDs de las clases que ya imparte el empleado para pre-seleccionar en el formulario
    clases_actualmente_impartidas_ids = empleado.clases_impartidas.values_list('id', flat=True)

    context = {
        'empleado': empleado,
        'clases_disponibles': clases_disponibles,
        'clases_actualmente_impartidas_ids': list(clases_actualmente_impartidas_ids)
    }
    return render(request, 'empleados/actualizar_empleado.html', context)


def borrar_empleado(request, pk):
    empleado = get_object_or_404(Empleado, pk=pk)
    if request.method == 'POST':
        empleado.delete()
        messages.error(request, 'Empleado eliminado correctamente.')
        return redirect('ver_empleados')
    context = {'empleado': empleado}
    return render(request, 'empleados/confirmar_borrar_empleado.html', context)