from django import forms


class LoginForm(forms.Form):
    """
    Formulario de inicio de sesión (CU-24: Iniciar sesión).

    Solo valida la ESTRUCTURA de los datos: que ambos campos estén presentes y
    que el correo tenga formato válido. La verificación de las credenciales
    contra la base de datos es responsabilidad de la vista, mediante
    authenticate().

    Esta separación importa: el formulario no debe saber nada de usuarios ni
    contraseñas, solo de datos de entrada. Así puede reutilizarse o testearse
    sin tocar la base de datos.
    """

    email = forms.EmailField(
        label="Correo electrónico",
        error_messages={
            "required": "Ingrese su correo electrónico.",
            "invalid": "El correo ingresado no tiene un formato válido.",
        },
    )

    password = forms.CharField(
        label="Contraseña",
        widget=forms.PasswordInput,
        error_messages={
            "required": "Ingrese su contraseña.",
        },
    )
