import re

from django.contrib.auth.hashers import check_password, make_password
from django.shortcuts import render, redirect, get_object_or_404
from django.db import transaction
from django.http import JsonResponse
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_POST
from .forms import MaestroForm
from .models import DibujoGuardado, Maestro, PerfilAventurero, Registro


def _perfil_activo(request):
    perfil_id = request.session.get('perfil_id')
    if not perfil_id:
        return None
    return PerfilAventurero.objects.filter(id=perfil_id).first()


def _tiene_acceso_padres(request):
    perfil_id = request.session.get('perfil_id')
    return perfil_id is not None and str(request.session.get('padres_perfil_id')) == str(perfil_id)


# --- seccion para las figuras y mates ---
def menu_matematicas_seleccion(request):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')
    return render(request, 'core/menu_matematicas.html', {'perfil': perfil})

def actividad_figuras_geometricas(request):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')
    return render(request, 'core/figuras_geometricas.html', {'perfil': perfil})

# --- VISTA DE CARGA GENERAL ---
def pantalla_carga(request):
    return render(request, 'core/carga.html')


# --- CREACIÓN DE PERFILES (PASITOS AL SABER) ---
def crear_perfil(request):
    if request.method == 'POST':
        # CASO A: El niño seleccionó un perfil ya existente en el dispositivo
        perfil_id_existente = request.POST.get('perfil_id_existente')
        if perfil_id_existente:
            try:
                perfil = PerfilAventurero.objects.get(id=perfil_id_existente)
                request.session['perfil_id'] = perfil.id
                request.session.pop('padres_perfil_id', None)
                if perfil.edad in [3, 4]:
                    return redirect('dashboard_infantil_baja')
                else:
                    return redirect('dashboard_infantil_alta')
            except PerfilAventurero.DoesNotExist:
                return redirect('crear_perfil')

        # CASO B: Es la creación de un perfil totalmente nuevo
        nombre = (request.POST.get('nombre_usuario') or '').strip()
        edad_texto = (request.POST.get('edad') or '').strip()
        avatar = request.POST.get('avatar') or ''
        codigo_padres = (request.POST.get('codigo_padres') or '').strip()
        avatares_validos = {valor for valor, _ in PerfilAventurero.AVATAR_CHOICES}
        error = None

        try:
            edad = int(edad_texto)
        except (TypeError, ValueError):
            edad = None

        if not nombre:
            error = 'Escribe el nombre del aventurero.'
        elif len(nombre) > 50:
            error = 'El nombre no puede tener más de 50 caracteres.'
        elif edad is None:
            error = 'Escribe una edad válida.'
        elif edad not in range(3, 8):
            error = 'La edad debe estar entre 3 y 7 años.'
        elif avatar not in avatares_validos:
            error = 'Selecciona un avatar válido.'
        elif not re.fullmatch(r'[0-9]{4}', codigo_padres):
            error = 'El código de padres debe tener exactamente 4 dígitos.'

        if error:
            return render(request, 'core/crear_perfil.html', {
                'perfiles_guardados': PerfilAventurero.objects.all(),
                'error_creacion': error,
                'nombre_ingresado': nombre,
                'edad_ingresada': edad_texto,
                'avatar_ingresado': avatar,
            })

        with transaction.atomic():
            nuevo_perfil = PerfilAventurero.objects.create(
                nombre_usuario=nombre,
                edad=edad,
                avatar=avatar,
                pin_padres_hash=make_password(codigo_padres),
            )
            Registro.objects.create(perfil=nuevo_perfil)
        request.session['perfil_id'] = nuevo_perfil.id
        request.session.pop('padres_perfil_id', None)

        if edad in [3, 4]:
            return redirect('dashboard_infantil_baja')
        return redirect('dashboard_infantil_alta')

    # Si es GET, consultamos todos los perfiles de la base de datos para mostrarlos en pantalla
    perfiles_bd = PerfilAventurero.objects.all()
    return render(request, 'core/crear_perfil.html', {'perfiles_guardados': perfiles_bd})


def cerrar_sesion(request):
    request.session.pop('perfil_id', None)
    request.session.pop('padres_perfil_id', None)
    return redirect('pantalla_carga')


# --- DASHBOARDS EDUCATIVOS SEGÚN RANGO DE EDAD ---

# Vista real para niños de 3 a 4 años
def dashboard_baja(request):
    perfil_activo = _perfil_activo(request)
    if not perfil_activo:
        return redirect('crear_perfil')
        
    return render(request, 'core/dashboard_3_4.html', {
        'perfil': perfil_activo,
        'perfil_id': perfil_activo.id,
    })


# Vista real para niños de 5 a 7 años
def dashboard_alta(request):
    perfil_activo = _perfil_activo(request)
    if not perfil_activo:
        return redirect('crear_perfil')
        
    return render(request, 'core/dashboard_5_7.html', {
        'perfil': perfil_activo,
        'perfil_id': perfil_activo.id,
    })


def leccion_graficos_organizar(request):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')
    return render(request, 'core/leccion_graficos.html', {
        'perfil_id': perfil.id,
        'actividad': 'organizar',
        'titulo': 'Organizar y contar',
        'subtitulo': 'Agrupa los objetos por categoría y cuenta cuántos hay en cada grupo.',
    })


def leccion_graficos_comparar(request):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')
    return render(request, 'core/leccion_graficos.html', {
        'perfil_id': perfil.id,
        'actividad': 'comparar',
        'titulo': 'Más, menos o igual',
        'subtitulo': 'Compara las colecciones y elige la respuesta correcta.',
    })


def leccion_graficos_representar(request):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')
    return render(request, 'core/leccion_graficos.html', {
        'perfil_id': perfil.id,
        'actividad': 'representar',
        'titulo': 'Representar datos',
        'subtitulo': 'Cuenta y convierte tus datos en una gráfica de barras.',
    })


# --- SECCIÓN DE PERFIL DEL ALUMNO Y MONITOREO ---

def perfil_alumno_view(request):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')

    if request.method == 'POST':
        maestro_form = MaestroForm(request.POST)
        if maestro_form.is_valid():
            maestro = maestro_form.save(commit=False)
            maestro.perfil = perfil
            maestro.save()
            return redirect('perfil_alumno')
    else:
        maestro_form = MaestroForm()

    if perfil.edad >= 5:
        leccion_del_dia_url = reverse('leccion4_organizar')
        leccion_del_dia_titulo = 'Organizar y contar'
        leccion_del_dia_descripcion = 'Agrupa objetos, cuéntalos y descubre cómo organizar la información.'
    else:
        leccion_del_dia_url = f"{reverse('dashboard_infantil_baja')}?abrir=4"
        leccion_del_dia_titulo = 'Aprender los números'
        leccion_del_dia_descripcion = 'Practica los números con una aventura interactiva de matemáticas.'

    return render(request, 'core/perfil_alumno.html', {
        'perfil': perfil,
        'es_perfil_mayor': perfil.edad >= 5,
        'maestros': Maestro.objects.filter(perfil=perfil),
        'maestro_form': maestro_form,
        'leccion_del_dia_url': leccion_del_dia_url,
        'leccion_del_dia_titulo': leccion_del_dia_titulo,
        'leccion_del_dia_descripcion': leccion_del_dia_descripcion,
    })


@require_POST
def eliminar_maestro(request, maestro_id):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')

    maestro = get_object_or_404(Maestro, id=maestro_id, perfil=perfil)
    maestro.delete()
    return redirect('perfil_alumno')


# --- CONTROL DE PADRES (GESTIÓN DE PERFILES DESDE EL ÁREA DE TUTORES) ---

def panel_tutores(request):
    niño_activo = _perfil_activo(request)
    if not niño_activo:
        return redirect('crear_perfil')

    context = {
        'hijo': niño_activo,
    }
    return render(request, 'core/panel_tutores.html', context)


def area_padres(request):
    perfil_activo = _perfil_activo(request)
    if not perfil_activo:
        return redirect('crear_perfil')

    if not _tiene_acceso_padres(request):
        error_codigo = None
        if request.method == 'POST':
            codigo_padres = (request.POST.get('codigo_padres') or '').strip()
            if not re.fullmatch(r'[0-9]{4}', codigo_padres):
                error_codigo = 'El código debe tener exactamente 4 dígitos.'
            elif not perfil_activo.pin_padres_hash:
                perfil_activo.pin_padres_hash = make_password(codigo_padres)
                perfil_activo.save(update_fields=['pin_padres_hash'])
                request.session['padres_perfil_id'] = perfil_activo.id
                return redirect('area_padres')
            elif check_password(codigo_padres, perfil_activo.pin_padres_hash):
                request.session['padres_perfil_id'] = perfil_activo.id
                return redirect('area_padres')
            else:
                error_codigo = 'El código es incorrecto.'

        return render(request, 'core/area_padres.html', {
            'requiere_codigo': True,
            'pin_sin_configurar': not perfil_activo.pin_padres_hash,
            'error_codigo': error_codigo,
        })

    todos_los_perfiles = PerfilAventurero.objects.all().order_by('-id')
    total_aventureros = todos_los_perfiles.count()
    
    # 1. Buscamos el perfil activo actual mediante la sesión del usuario
    perfil_id_actual = request.session.get('perfil_id')
    perfil_actual = None
    
    if perfil_id_actual:
        try:
            perfil_actual = PerfilAventurero.objects.get(id=perfil_id_actual)
        except PerfilAventurero.DoesNotExist:
            pass
            
    # 2. Determinamos la ruta de regreso según la edad del niño que está jugando
    if perfil_actual and perfil_actual.edad in [3, 4]:
        ruta_mapa_principal = 'dashboard_infantil_baja'
    else:
        ruta_mapa_principal = 'dashboard_infantil_alta'

    contexto = {
        'perfiles': todos_los_perfiles,
        'total_aventureros': total_aventureros,
        'ruta_mapa_principal': ruta_mapa_principal
    }
    return render(request, 'core/area_padres.html', contexto)

def editar_perfil(request, perfil_id):
    if not _tiene_acceso_padres(request):
        return redirect('area_padres')

    perfil = get_object_or_404(PerfilAventurero, id=perfil_id)
    
    if request.method == 'POST':
        nombre = (request.POST.get('nombre_usuario') or '').strip()
        edad_texto = (request.POST.get('edad') or '').strip()
        avatar = request.POST.get('avatar') or ''

        try:
            edad = int(edad_texto)
        except (TypeError, ValueError):
            edad = None

        avatares_validos = {valor for valor, _ in PerfilAventurero.AVATAR_CHOICES}
        if not nombre:
            error = 'Escribe el nombre del aventurero.'
        elif len(nombre) > 50:
            error = 'El nombre no puede tener más de 50 caracteres.'
        elif edad is None or edad not in range(3, 8):
            error = 'La edad debe estar entre 3 y 7 años.'
        elif avatar not in avatares_validos:
            error = 'Selecciona un avatar válido.'
        else:
            perfil.nombre_usuario = nombre
            perfil.edad = edad
            perfil.avatar = avatar
            perfil.save()
            return redirect('area_padres')

        perfil.nombre_usuario = nombre or perfil.nombre_usuario
        perfil.edad = edad if edad is not None else perfil.edad
        perfil.avatar = avatar or perfil.avatar
        return render(request, 'core/editar_perfil.html', {
            'perfil': perfil,
            'error_edicion': error,
        })
        
    return render(request, 'core/editar_perfil.html', {'perfil': perfil})


@require_POST
def eliminar_perfil(request, perfil_id):
    if not _tiene_acceso_padres(request):
        return redirect('area_padres')

    perfil = get_object_or_404(PerfilAventurero, id=perfil_id)
    perfil_activo_id = request.session.get('perfil_id')
    perfil.delete()

    if str(perfil_activo_id) == str(perfil_id):
        request.session.pop('perfil_id', None)
        request.session.pop('padres_perfil_id', None)
        return redirect('crear_perfil')
    return redirect('area_padres')

@require_http_methods(["GET", "POST"])
def actividad_lienzo(request):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')

    if request.method == 'POST':
        imagen = request.FILES.get('dibujo')
        if not imagen or imagen.content_type != 'image/png' or imagen.size > 5 * 1024 * 1024:
            return JsonResponse({'error': 'El dibujo no es válido o supera el tamaño permitido.'}, status=400)
        if imagen.read(8) != b'\x89PNG\r\n\x1a\n':
            return JsonResponse({'error': 'El archivo recibido no es un PNG válido.'}, status=400)
        imagen.seek(0)

        dibujo = DibujoGuardado.objects.create(perfil=perfil, imagen=imagen)
        return JsonResponse({
            'id': dibujo.id,
            'imagen': dibujo.imagen.url,
            'fecha': timezone.localtime(dibujo.fecha_creacion).strftime('%d/%m/%Y %H:%M'),
        })

    total_dibujos = DibujoGuardado.objects.filter(perfil=perfil).count()
    return render(request, 'core/lienzo_blanco.html', {
        'perfil': perfil,
        'total_dibujos': total_dibujos,
        'ruta_parque': 'dashboard_infantil_baja' if perfil.edad in [3, 4] else 'dashboard_infantil_alta',
    })


def galeria_arte(request):
    perfil = _perfil_activo(request)
    if not perfil:
        return redirect('crear_perfil')

    dibujos = DibujoGuardado.objects.filter(perfil=perfil).order_by('-fecha_creacion')
    return render(request, 'core/galeria_arte.html', {
        'perfil': perfil,
        'dibujos': dibujos,
        'total_dibujos': dibujos.count(),
    })