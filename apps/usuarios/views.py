"""
Vistas del módulo de Usuarios — Gestión Gama.
"""

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm
from .models import Usuario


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
        # Se llega acá desde un pedido de HTMX que no tenía sesión (ver
        # SesionVencidaHtmxMiddleware): se avisa por qué hay que volver a entrar.
        if "sesion_vencida" in request.GET:
            error = "Su sesión venció. Inicie sesión nuevamente."

    return render(request, "usuarios/login.html", {"form": form, "error": error})


@require_POST
def cerrar_sesion(request):
    """
    Cierra la sesión del usuario y lo devuelve a la pantalla de login (CU-25).

    Solo acepta POST. Esta restricción no es un capricho: si el cierre de sesión
    respondiera a un GET, bastaría con que una página externa incluyera una
    imagen apuntando a esta URL para desloguear al usuario sin su intervención.
    Django exige POST para esta operación desde la versión 4.1.

    logout() elimina los datos de la sesión y regenera su identificador, de modo
    que la sesión anterior queda inutilizable aunque alguien la hubiera copiado.
    """
    logout(request)
    return redirect("usuarios:login")


@login_required
@require_POST
def cambiar_tema(request):
    """
    Alterna el tema visual del usuario entre oscuro y claro (RNF-10).

    La preferencia se guarda en el perfil del usuario y NO en el navegador.
    El motivo es del contexto del negocio: en la ferretería hay un único equipo
    compartido entre el gerente y el empleado. Si el tema viviera en
    localStorage, el que eligiera uno le quedaría aplicado al otro. Guardándolo
    en la base, cada uno ve el sistema como lo configuró, sin importar desde qué
    equipo entre.

    Responde JSON en lugar de redirigir porque la llamada viene por fetch desde
    el navegador: la interfaz ya aplicó el cambio de forma inmediata y solo
    necesita confirmar que quedó persistido.
    """
    usuario = request.user

    if usuario.tema == Usuario.Tema.OSCURO:
        usuario.tema = Usuario.Tema.CLARO
    else:
        usuario.tema = Usuario.Tema.OSCURO

    # update_fields limita el UPDATE a esa única columna. Sin esto, Django
    # reescribiría todos los campos del usuario, lo que podría pisar cambios
    # hechos en paralelo desde otra sesión.
    usuario.save(update_fields=["tema"])

    return JsonResponse({"tema": usuario.tema})
