from tempfile import TemporaryDirectory

from django.contrib.auth.hashers import check_password, make_password
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from .models import (
	DibujoGuardado,
	Maestro,
	PerfilAventurero,
	ProgresoFigurasGeometricas,
	ProgresoLienzo,
	Registro,
)


class CrearPerfilTests(TestCase):
	def test_crear_perfil_valido(self):
		respuesta = self.client.post('/crear-perfil/', {
			'nombre_usuario': '  Ana  ',
			'edad': '5',
			'avatar': 'avatar1',
			'codigo_padres': '0427',
		})

		self.assertRedirects(respuesta, '/contenido-5-7/')
		perfil = PerfilAventurero.objects.get()
		self.assertEqual(perfil.nombre_usuario, 'Ana')
		self.assertNotEqual(perfil.pin_padres_hash, '0427')
		self.assertTrue(check_password('0427', perfil.pin_padres_hash))
		self.assertEqual(Registro.objects.filter(perfil=perfil).count(), 1)
		self.assertEqual(self.client.session['perfil_id'], perfil.id)

	def test_crear_perfil_invalido_no_deja_datos_incompletos(self):
		respuesta = self.client.post('/crear-perfil/', {
			'nombre_usuario': '',
			'edad': 'texto',
			'avatar': '',
			'codigo_padres': '1234',
		})

		self.assertEqual(respuesta.status_code, 200)
		self.assertContains(respuesta, 'Escribe el nombre del aventurero.')
		self.assertEqual(PerfilAventurero.objects.count(), 0)

	def test_rechazar_edad_fuera_del_rango(self):
		respuesta = self.client.post('/crear-perfil/', {
			'nombre_usuario': 'Leo',
			'edad': '8',
			'avatar': 'avatar2',
			'codigo_padres': '1234',
		})

		self.assertEqual(respuesta.status_code, 200)
		self.assertContains(respuesta, 'La edad debe estar entre 3 y 7 años.')
		self.assertEqual(PerfilAventurero.objects.count(), 0)

	def test_rechazar_codigo_de_padres_que_no_tiene_cuatro_digitos(self):
		respuesta = self.client.post('/crear-perfil/', {
			'nombre_usuario': 'Ana',
			'edad': '5',
			'avatar': 'avatar1',
			'codigo_padres': '123',
		})

		self.assertEqual(respuesta.status_code, 200)
		self.assertContains(respuesta, 'El código de padres debe tener exactamente 4 dígitos.')
		self.assertEqual(PerfilAventurero.objects.count(), 0)


class AreaPadresAccesoTests(TestCase):
	def setUp(self):
		self.perfil = PerfilAventurero.objects.create(
			nombre_usuario='Ana',
			edad=5,
			avatar='avatar1',
			pin_padres_hash=make_password('4826'),
		)
		session = self.client.session
		session['perfil_id'] = self.perfil.id
		session.save()

	def test_area_padres_pide_codigo_antes_de_mostrar_perfiles(self):
		respuesta = self.client.get('/area-padres/')

		self.assertEqual(respuesta.status_code, 200)
		self.assertContains(respuesta, 'Ingresa el código de 4 dígitos')
		self.assertNotContains(respuesta, 'Panel de Control (Padres)')

	def test_codigo_incorrecto_no_da_acceso(self):
		respuesta = self.client.post('/area-padres/', {'codigo_padres': '1111'})

		self.assertEqual(respuesta.status_code, 200)
		self.assertContains(respuesta, 'El código es incorrecto.')
		self.assertNotIn('padres_perfil_id', self.client.session)

	def test_codigo_correcto_da_acceso_al_area_de_padres(self):
		respuesta = self.client.post('/area-padres/', {'codigo_padres': '4826'})

		self.assertRedirects(respuesta, '/area-padres/')
		self.assertEqual(self.client.session['padres_perfil_id'], self.perfil.id)
		self.assertContains(self.client.get('/area-padres/'), 'Panel de Control (Padres)')

	def test_perfil_existente_sin_codigo_puede_configurarlo_al_entrar(self):
		self.perfil.pin_padres_hash = ''
		self.perfil.save(update_fields=['pin_padres_hash'])

		respuesta = self.client.post('/area-padres/', {'codigo_padres': '0369'})

		self.assertRedirects(respuesta, '/area-padres/')
		self.perfil.refresh_from_db()
		self.assertTrue(check_password('0369', self.perfil.pin_padres_hash))
		self.assertEqual(self.client.session['padres_perfil_id'], self.perfil.id)

	def test_no_se_puede_eliminar_perfil_sin_autenticarse(self):
		respuesta = self.client.post(f'/area-padres/eliminar/{self.perfil.id}/')

		self.assertRedirects(respuesta, '/area-padres/')
		self.assertTrue(PerfilAventurero.objects.filter(id=self.perfil.id).exists())


class EliminarPerfilTests(TestCase):
	def setUp(self):
		self.perfil = PerfilAventurero.objects.create(
			nombre_usuario='Ana',
			edad=5,
			avatar='avatar1',
		)
		Registro.objects.create(perfil=self.perfil)
		Maestro.objects.create(
			perfil=self.perfil,
			nombre='Maestra',
			especialidad='Educación inicial',
		)
		ProgresoFigurasGeometricas.objects.create(
			perfil=self.perfil,
			figura='circulo',
		)
		ProgresoLienzo.objects.create(perfil=self.perfil)
		DibujoGuardado.objects.create(
			perfil=self.perfil,
			imagen='dibujos/prueba.png',
		)
		session = self.client.session
		session['perfil_id'] = self.perfil.id
		session['padres_perfil_id'] = self.perfil.id
		session.save()

	def test_eliminar_perfil_y_sus_datos_relacionados(self):
		respuesta = self.client.post(f'/area-padres/eliminar/{self.perfil.id}/')

		self.assertRedirects(respuesta, '/crear-perfil/')
		self.assertFalse(PerfilAventurero.objects.filter(id=self.perfil.id).exists())
		self.assertEqual(Registro.objects.count(), 0)
		self.assertEqual(Maestro.objects.count(), 0)
		self.assertEqual(ProgresoFigurasGeometricas.objects.count(), 0)
		self.assertEqual(ProgresoLienzo.objects.count(), 0)
		self.assertEqual(DibujoGuardado.objects.count(), 0)
		self.assertNotIn('perfil_id', self.client.session)

	def test_no_permitir_borrar_perfil_por_get(self):
		respuesta = self.client.get(f'/area-padres/eliminar/{self.perfil.id}/')

		self.assertEqual(respuesta.status_code, 405)
		self.assertTrue(PerfilAventurero.objects.filter(id=self.perfil.id).exists())


class PerfilAlumnoTests(TestCase):
	def iniciar_sesion_con_perfil(self, edad):
		perfil = PerfilAventurero.objects.create(
			nombre_usuario='Ana',
			edad=edad,
			avatar='avatar1',
		)
		session = self.client.session
		session['perfil_id'] = perfil.id
		session.save()
		return perfil

	def test_leccion_del_dia_abre_actividad_adecuada_para_edad(self):
		self.iniciar_sesion_con_perfil(3)
		respuesta = self.client.get('/perfil-alumno/')

		self.assertContains(respuesta, 'Aprender los números')
		self.assertContains(respuesta, 'href="/contenido-3-4/?abrir=4"')

		self.client.get('/cerrar-sesion/')
		self.iniciar_sesion_con_perfil(5)
		respuesta = self.client.get('/perfil-alumno/')

		self.assertContains(respuesta, 'Organizar y contar')
		self.assertContains(respuesta, 'href="/leccion-4/organizar-y-contar/"')


class MaestroRegistroTests(TestCase):
	def setUp(self):
		self.perfil = PerfilAventurero.objects.create(
			nombre_usuario='Ana',
			edad=5,
			avatar='avatar1',
		)
		session = self.client.session
		session['perfil_id'] = self.perfil.id
		session.save()

	def test_registrar_maestro_y_mostrarlo_en_el_perfil(self):
		respuesta = self.client.post('/perfil-alumno/', {
			'nombre': 'María López',
			'especialidad': 'Educación inicial',
			'grado': 'Parvularia 5',
			'correo': 'maria@example.com',
			'telefono': '2222-1234',
			'institucion': 'Centro Escolar',
		})

		self.assertRedirects(respuesta, '/perfil-alumno/')
		maestro = Maestro.objects.get()
		self.assertEqual(maestro.perfil, self.perfil)
		self.assertContains(self.client.get('/perfil-alumno/'), 'María López')
		self.assertContains(self.client.get('/perfil-alumno/'), 'Educación inicial')

	def test_no_registrar_maestro_con_correo_invalido(self):
		respuesta = self.client.post('/perfil-alumno/', {
			'nombre': 'María López',
			'especialidad': 'Educación inicial',
			'correo': 'correo-no-valido',
		})

		self.assertEqual(respuesta.status_code, 200)
		self.assertEqual(Maestro.objects.count(), 0)
		self.assertContains(respuesta, 'Enter a valid email address')

	def test_eliminar_maestro_solo_del_perfil_activo(self):
		otro_perfil = PerfilAventurero.objects.create(
			nombre_usuario='Leo',
			edad=4,
			avatar='avatar2',
		)
		maestro = Maestro.objects.create(
			perfil=otro_perfil,
			nombre='Maestro de otro perfil',
			especialidad='Ciencias',
		)

		respuesta = self.client.post(f'/maestros/{maestro.id}/eliminar/')

		self.assertEqual(respuesta.status_code, 404)
		self.assertTrue(Maestro.objects.filter(id=maestro.id).exists())

	def test_eliminar_maestro_registrado(self):
		maestro = Maestro.objects.create(
			perfil=self.perfil,
			nombre='Maestro de prueba',
			especialidad='Ciencias',
		)

		respuesta = self.client.post(f'/maestros/{maestro.id}/eliminar/')

		self.assertRedirects(respuesta, '/perfil-alumno/')
		self.assertFalse(Maestro.objects.filter(id=maestro.id).exists())


class LienzoTests(TestCase):
	def setUp(self):
		self.media_dir = TemporaryDirectory()
		self.addCleanup(self.media_dir.cleanup)
		self.media_settings = override_settings(MEDIA_ROOT=self.media_dir.name)
		self.media_settings.enable()
		self.addCleanup(self.media_settings.disable)

		self.perfil = PerfilAventurero.objects.create(
			nombre_usuario='Ana',
			edad=5,
			avatar='avatar1',
		)
		session = self.client.session
		session['perfil_id'] = self.perfil.id
		session.save()
		self.png = b'\x89PNG\r\n\x1a\ncontenido de prueba'

	def test_guardar_dibujo_y_mostrarlo_en_galeria(self):
		imagen = SimpleUploadedFile('dibujo.png', self.png, content_type='image/png')
		respuesta = self.client.post('/lienzo/', {'dibujo': imagen})

		self.assertEqual(respuesta.status_code, 200)
		self.assertEqual(DibujoGuardado.objects.count(), 1)
		self.assertTrue(DibujoGuardado.objects.get().imagen.name.startswith('dibujos/'))
		self.assertContains(self.client.get('/lienzo/'), 'Galería de arte (1)')
		self.assertContains(self.client.get('/lienzo/galeria/'), 'Galería de arte')

	def test_rechazar_archivo_que_no_es_png(self):
		imagen = SimpleUploadedFile('dibujo.png', b'no es png', content_type='image/png')
		respuesta = self.client.post('/lienzo/', {'dibujo': imagen})

		self.assertEqual(respuesta.status_code, 400)
		self.assertEqual(DibujoGuardado.objects.count(), 0)

	def test_lienzo_regresa_al_parque_segun_la_edad(self):
		respuesta = self.client.get('/lienzo/')

		self.assertContains(respuesta, 'href="/contenido-5-7/"')
		self.assertContains(respuesta, '✨ Elige un sticker')
		self.assertContains(respuesta, 'class="sticker-category active"')
		self.assertContains(respuesta, 'data-panel="animales"')
		self.assertContains(respuesta, 'data-panel="emociones"')
		self.assertContains(respuesta, 'data-sticker="⭐"')
		self.assertContains(respuesta, 'data-sticker="❤️"')
		self.assertContains(respuesta, 'data-sticker="😍"')
		self.assertContains(respuesta, "addEventListener('pointerdown'")
		self.assertNotContains(respuesta, "getElementById('abrir-galeria')")

		self.perfil.edad = 3
		self.perfil.save(update_fields=['edad'])
		respuesta = self.client.get('/lienzo/')

		self.assertContains(respuesta, 'href="/contenido-3-4/"')
		self.assertContains(respuesta, '✨ Elige un sticker')
		self.assertContains(respuesta, 'data-sticker="⭐"')
