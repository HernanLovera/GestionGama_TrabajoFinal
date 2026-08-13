from django.shortcuts import render


def login_vista(request):
    """
    Muestra la pantalla de login.

    Estado actual: solo renderiza el template, sin procesar el formulario ni
    autenticar. En el Paso 3 se le agrega el manejo del POST, la validación de
    credenciales y la redirección a la pantalla principal.
    """
    return render(request, "usuarios/login.html")
