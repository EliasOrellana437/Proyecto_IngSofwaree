from django import forms

from .models import Maestro


class MaestroForm(forms.ModelForm):
    class Meta:
        model = Maestro
        fields = ['nombre', 'especialidad', 'grado', 'correo', 'telefono', 'institucion']
        labels = {
            'nombre': 'Nombre completo',
            'especialidad': 'Especialidad',
            'grado': 'Grado o nivel',
            'correo': 'Correo electrónico',
            'telefono': 'Teléfono',
            'institucion': 'Centro educativo',
        }
        help_texts = {
            'grado': 'Opcional. Por ejemplo: Parvularia 4 o primer grado.',
        }
        widgets = {
            'nombre': forms.TextInput(attrs={'autocomplete': 'name', 'maxlength': 100}),
            'especialidad': forms.TextInput(attrs={'placeholder': 'Ej.: Educación inicial'}),
            'grado': forms.TextInput(attrs={'placeholder': 'Ej.: Parvularia 4'}),
            'correo': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'telefono': forms.TextInput(attrs={'type': 'tel', 'autocomplete': 'tel'}),
            'institucion': forms.TextInput(attrs={'placeholder': 'Nombre del centro educativo'}),
        }
