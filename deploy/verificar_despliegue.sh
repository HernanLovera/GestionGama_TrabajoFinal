#!/usr/bin/env bash
# Verificación del despliegue — Gestión Gama (D-1299).
#
# Se corre a mano en el servidor, después de cada despliegue, con el usuario
# gama:
#
#     cd /srv/gestiongama/app
#     bash deploy/verificar_despliegue.sh <correo para la prueba>
#
# Solo consulta: no aplica migraciones, no reinicia servicios, no instala nada,
# no escribe en la base ni borra archivos. Lo único que hace fuera de consultar
# es mandar un correo de prueba a la dirección que se le pasa (su llegada se
# confirma mirando la casilla). Corre los comandos uno por uno, para no sumar
# memoria en el servidor.
#
# Muestra OK o FALLA por cada verificación (CP-2276 a CP-2283), la memoria y el
# disco libres como información, y al final la cantidad de fallas. Termina con
# 0 si no hay fallas y con 1 si las hay.

set -u

CARPETA="/srv/gestiongama/app"
PYTHON="$CARPETA/venv/bin/python"
CELERY="$CARPETA/venv/bin/celery"
SERVICIOS="gama-web gama-celery gama-beat nginx postgresql redis-server"
export DJANGO_SETTINGS_MODULE=config.settings.production

CORREO="${1:-}"
FALLAS=0

ok() { echo "OK     $1"; }
falla() {
    echo "FALLA  $1"
    FALLAS=$((FALLAS + 1))
}

if [ -z "$CORREO" ]; then
    echo "Uso: bash deploy/verificar_despliegue.sh <correo para la prueba>"
    exit 2
fi
cd "$CARPETA" || exit 2

# El dominio del sistema, tal como lo tiene la configuración del servidor.
DOMINIO=$("$PYTHON" manage.py shell -v 0 -c \
    "from django.conf import settings; print(settings.ALLOWED_HOSTS[0])" 2>/dev/null | tail -n 1)
if [ -z "$DOMINIO" ]; then
    echo "No se pudo leer la configuración del sistema: no se verificó nada."
    exit 2
fi
echo "Verificando https://$DOMINIO"
echo

# 1. Los servicios del sistema están activos (CP-2276).
for servicio in $SERVICIOS; do
    estado=$(systemctl is-active "$servicio")
    if [ "$estado" = "active" ]; then
        ok "1. El servicio $servicio está activo."
    else
        falla "1. El servicio $servicio no está activo ($estado)."
    fi
done

# 2. No faltan migraciones (CP-2277): --check solo informa, no aplica nada.
if "$PYTHON" manage.py migrate --check > /dev/null 2>&1; then
    ok "2. No hay migraciones sin aplicar."
else
    falla "2. Hay migraciones sin aplicar (no se aplicó ninguna)."
fi

# 3. La revisión de seguridad de Django, con la configuración real (CP-2278).
if revision=$("$PYTHON" manage.py check --deploy --fail-level WARNING 2>&1); then
    ok "3. La revisión de seguridad de Django no avisa nada."
else
    falla "3. La revisión de seguridad de Django avisa:"
    echo "$revision" | sed 's/^/         /'
fi

# 4. La página de ingreso responde por https, y http lleva a https (CP-2279).
codigo=$(curl -s -o /dev/null -w "%{http_code}" "https://$DOMINIO/login/")
if [ "$codigo" = "200" ]; then
    ok "4. La página de ingreso responde por https."
else
    falla "4. La página de ingreso por https respondió $codigo."
fi
redireccion=$(curl -s -o /dev/null -w "%{http_code} %{redirect_url}" "http://$DOMINIO/login/")
if [ "$redireccion" = "301 https://$DOMINIO/login/" ]; then
    ok "4. Por http se redirige a https."
else
    falla "4. Por http respondió: $redireccion."
fi

# 5. Los estáticos se sirven: la primera hoja de estilos de la página de ingreso (CP-2280).
hoja=$(curl -s "https://$DOMINIO/login/" | grep -o 'href="/static/[^"]*\.css[^"]*"' | head -n 1 |
    sed 's/^href="//; s/"$//')
if [ -z "$hoja" ]; then
    falla "5. La página de ingreso no nombra ninguna hoja de estilos."
else
    respuesta=$(curl -s -o /dev/null -w "%{http_code} %{content_type}" "https://$DOMINIO$hoja")
    case "$respuesta" in
        "200 text/css"*) ok "5. Los estáticos se sirven ($hoja)." ;;
        *) falla "5. La hoja $hoja respondió: $respuesta." ;;
    esac
fi

# 6. Celery responde: solo se le pregunta, no se ejecuta ninguna tarea (CP-2281).
if "$CELERY" -A config inspect ping --timeout 10 2>/dev/null | grep -q "pong"; then
    ok "6. Celery responde."
else
    falla "6. Celery no responde."
fi

# 7. El certificado vence en más de 15 días (CP-2282).
vence=$(echo | openssl s_client -servername "$DOMINIO" -connect "$DOMINIO:443" 2>/dev/null |
    openssl x509 -noout -enddate 2>/dev/null | cut -d= -f2)
if [ -z "$vence" ]; then
    falla "7. No se pudo leer el certificado."
else
    dias=$((($(date -d "$vence" +%s) - $(date +%s)) / 86400))
    if [ "$dias" -gt 15 ]; then
        ok "7. El certificado vence en $dias días."
    else
        falla "7. El certificado vence en $dias días."
    fi
fi

# 8. El correo sale (CP-2283): la llegada se confirma en la casilla.
if "$PYTHON" manage.py sendtestemail "$CORREO" > /dev/null 2>&1; then
    ok "8. Se envió el correo de prueba a $CORREO: confirme que llegó."
else
    falla "8. No se pudo enviar el correo de prueba."
fi

# Información: la memoria y el disco libres.
echo
echo "Memoria (MB):"
free -m | sed 's/^/    /'
echo "Disco:"
df -h / | sed 's/^/    /'

echo
if [ "$FALLAS" -eq 0 ]; then
    echo "Sin fallas."
    exit 0
fi
echo "$FALLAS falla(s)."
exit 1
