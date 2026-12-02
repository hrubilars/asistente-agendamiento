# Usamos una imagen oficial con una versión concreta de Python.
# "slim" contiene una base Linux reducida.
FROM python:3.14.10-slim-bookworm

# Evita generar archivos .pyc y muestra los mensajes de Python
# inmediatamente en los registros del contenedor.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Define el directorio de trabajo dentro de la imagen.
# No corresponde a la ruta del proyecto en tu Mac.
WORKDIR /app

# Primero copiamos las dependencias e instalamos.
# Si cambia solo nuestro código, Docker puede reutilizar esta capa.
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

# Copiamos la capa HTTP y los módulos de apoyo del cliente original.
# Algunos siguen siendo importados por los componentes del RAG.
COPY servicio/ ./servicio/
COPY src/ ./src/

# Incorporamos los módulos de la raíz que necesita el servicio.
# Evitamos copiar indiscriminadamente todo el repositorio.
COPY cadena_asistente.py \
    cliente.py \
    indexar_corpus.py \
    recuperar_corpus.py \
    responder_corpus.py \
    registro_rag.py \
    logging_rag.py \
    seguridad_rag.py \
    prompt_activo.py \
    ./

# Estos documentos son recursos de ejecución de nuestro proyecto.
# No copiamos las evaluaciones ni toda la documentación histórica.
COPY docs/corpus/ ./docs/corpus/
COPY docs/prompts/ ./docs/prompts/

# Creamos un usuario sin privilegios de administrador.
RUN useradd --create-home --uid 10001 app

# Preparamos directorios escribibles para los datos operativos.
# Aquí no copiamos el índice, la configuración local ni los logs del Mac.
RUN install -d -o app -g app \
    /app/logs \
    /app/vectorstore \
    /app/.local

# A partir de aquí, la aplicación se ejecuta con este usuario.
USER app

# Documenta el puerto interno utilizado por Uvicorn.
# La publicación hacia el Mac se configurará al ejecutar el contenedor.
EXPOSE 8000

# Docker consulta periódicamente el endpoint de salud.
# Utilizamos la biblioteca estándar de Python: no necesita httpx2.
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/salud', timeout=3).close()"

# Este comando arranca cuando ejecutamos un contenedor de la imagen.
# No usamos --reload dentro de esta imagen.
CMD ["python", "-m", "uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]