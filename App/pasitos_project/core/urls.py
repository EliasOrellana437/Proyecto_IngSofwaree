from django.urls import path
from . import views

urlpatterns = [
    # Pantalla de inicio / carga
    path('', views.pantalla_carga, name='pantalla_carga'),
    
    # Registro y selección de perfil para el niño
    path('crear-perfil/', views.crear_perfil, name='crear_perfil'),
    path('cerrar-sesion/', views.cerrar_sesion, name='cerrar_sesion'),
    
    # Dashboards infantiles según el rango de edad
    path('contenido-3-4/', views.dashboard_baja, name='dashboard_infantil_baja'),
    path('contenido-5-7/', views.dashboard_alta, name='dashboard_infantil_alta'),

    # Lección 4: Gráficos y Conteo (5 a 7 años)
    path('leccion-4/organizar-y-contar/', views.leccion_graficos_organizar, name='leccion4_organizar'),
    path('leccion-4/mas-menos-igual/', views.leccion_graficos_comparar, name='leccion4_comparar'),
    path('leccion-4/representar-datos/', views.leccion_graficos_representar, name='leccion4_representar'),
    
    # Visualización del perfil del alumno activo
    path('perfil-alumno/', views.perfil_alumno_view, name='perfil_alumno'),
    path('maestros/<int:maestro_id>/eliminar/', views.eliminar_maestro, name='eliminar_maestro'),
    
    # Nueva ruta: Filtro de seguridad y panel de control de los padres
    path('panel-tutores/', views.panel_tutores, name='panel_tutores'),
    
    path('area-padres/', views.area_padres, name='area_padres'),
    path('area-padres/editar/<int:perfil_id>/', views.editar_perfil, name='editar_perfil'),
    path('area-padres/eliminar/<int:perfil_id>/', views.eliminar_perfil, name='eliminar_perfil'),

    # Rutas para las actividades de matemáticas
    path('matematicas/seleccion/', views.menu_matematicas_seleccion, name='menu_matematicas_seleccion'),
    path('matematicas/figuras/', views.actividad_figuras_geometricas, name='figuras_geometricas'),

    #Lienzo en blanco
    path('lienzo/', views.actividad_lienzo, name='lienzo_blanco'),
    path('lienzo/galeria/', views.galeria_arte, name='galeria_arte'),
]
