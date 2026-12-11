# ETAPA 1: construir la interfaz.
# Node y npm se utilizan para instalar dependencias y compilar React.
FROM node:24.21.0-alpine AS construccion

WORKDIR /app

# Copiamos primero los archivos que describen las dependencias.
# Si solo cambia nuestro código, Docker puede reutilizar esta capa.
COPY package.json package-lock.json ./

# Instala las versiones registradas en package-lock.json.
# Incluye las herramientas de desarrollo necesarias para compilar.
RUN npm ci

# Copiamos el código del frontend.
# .dockerignore excluye node_modules, dist y archivos privados.
COPY . .

# El despliegue anterior puede elegir profesor como API principal.
# El frontend usa el mismo valor para rotular ese recorrido correctamente.
ARG VITE_PERFIL_PRINCIPAL=fotografia

# Genera los archivos estáticos dentro de /app/dist.
RUN npm run build


# ETAPA 2: ejecutar la interfaz.
# La imagen final necesita Nginx y los archivos compilados.
FROM nginx:1.28-alpine

# Sustituimos la configuración general por la nuestra.
COPY nginx.conf /etc/nginx/nginx.conf

# Solo trasladamos el resultado de la compilación.
# Node, npm y las dependencias de construcción quedan en la primera etapa.
COPY --from=construccion /app/dist/ /usr/share/nginx/html/

# Nginx se ejecutará sin privilegios de administrador.
USER nginx

EXPOSE 8080

# Esta comprobación no llama a FastAPI ni a Gemini.
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1:8080/salud-frontend || exit 1

# Arrancamos Nginx directamente con nuestra configuración.
ENTRYPOINT ["nginx"]

# Permanece en primer plano para mantener el contenedor funcionando.
CMD ["-g", "daemon off;"]