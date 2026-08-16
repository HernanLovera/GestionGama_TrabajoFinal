from django.contrib.auth import authenticate, login
from django.shortcuts import redirect, render

from .forms import LoginForm


def login_vista(request):
    """
    Procesa el inicio de sesión de un usuario (CU-24: Iniciar sesión).

    Flujo:
      GET  -> muestra el formulario vacío.
      POST -> valida los datos, autentica las credenciales y, si todo es
              correcto, inicia la sesión y redirige al inventario.

    Sobre el manejo de errores: ante credenciales incorrectas el sistema
    responde con un mensaje genérico que NO distingue si falló el correo o la
    contraseña. Esto es deliberado y corresponde a la excepción del CU-24:
    especificar cuál de los dos es incorrecto le confirmaría a un atacante qué
    correos están registrados en el sistema.
    """

    # Si el usuario ya tiene sesión activa, no tiene sentido mostrarle el
    # login: se lo manda directo al inventario.
    if request.user.is_authenticated:
        return redirect("inventario:inventario")

    error = None

    if request.method == "POST":
        form = LoginForm(request.POST)

        if form.is_valid():
            email = form.cleaned_data["email"]
            password = form.cleaned_data["password"]

            # authenticate() verifica el correo contra la base y compara la
            # contraseña con el hash almacenado. Devuelve el usuario si las
            # credenciales son correctas, o None si no lo son.
            #
            # El parámetro se llama "username" aunque enviemos un correo:
            # Django usa ese nombre de forma interna sin importar cuál sea el
            # USERNAME_FIELD del modelo, que en nuestro caso es "email".
            #
            # Importante: authenticate() también devuelve None si el usuario
            # existe pero tiene is_active=False. Eso cubre automáticamente el
            # requisito de que las cuentas pendientes de aprobación del gerente
            # (RF-17, RF-18) no puedan ingresar, sin código adicional.
            usuario = authenticate(request, username=email, password=password)

            if usuario is not None:
                # login() guarda el ID del usuario en la sesión y regenera el
                # identificador de sesión, protegiendo contra session fixation.
                login(request, usuario)
                return redirect("inventario:inventario")

            error = "Correo electrónico o contraseña incorrectos."

        else:
            # El formulario no pasó la validación estructural (campo vacío o
            # correo con formato inválido). Se toma el primer mensaje de error
            # para mostrarlo en pantalla.
            error = next(iter(form.errors.values()))[0]

    else:
        form = LoginForm()

    return render(request, "usuarios/login.html", {"form": form, "error": error})
