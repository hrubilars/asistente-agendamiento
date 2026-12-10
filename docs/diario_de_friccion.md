# Diario de fricción del README

Estas observaciones salen de la revisión del repositorio y del ensayo local
del 10 de diciembre de 2026.

| Sección | Fricción observada | Respuesta en la guía |
|---|---|---|
| Descripción | El recorrido del producto quedaba mezclado con los ejercicios históricos. | La descripción inicial enlaza la aplicación con Compose. |
| Requisitos | La versión de Python local podía confundirse con la de la imagen. | La guía local distingue Python 3.14.8 de Python 3.14.10 en Docker. |
| Instalación | El ensayo anterior instalaba dependencias, pero terminaba antes de iniciar la API. | El recorrido local incluye instalación, pruebas, arranque y consulta. |
| Configuración | La clave para el modo real podía parecer necesaria para cualquier arranque. | La guía explica las variables del modo simulado y cómo proteger el archivo de configuración local. |
| Inicio | El comando de arranque dependía de si se usaba Docker o Python local. | Cada recorrido tiene su propio comando de inicio. |
| Verificación | La salud por sí sola no demostraba una respuesta documental. | El ensayo comprueba la salud y una consulta con precio y fuente. |
| Pruebas | Era difícil distinguir las dependencias de ejecución de las de desarrollo. | La instalación local de desarrollo usa requirements-dev.txt. |
| Decisiones técnicas | Las decisiones estaban repartidas entre documentos. | La guía enlaza el registro de decisiones. |
| Estructura | La ubicación de la API, el frontend y las pruebas no estaba reunida. | La guía enumera los directorios principales. |
| Limitaciones | El alcance y sus límites podían perderse entre los ejercicios. | La guía enlaza el inventario de limitaciones. |
| Problemas frecuentes | Un puerto ocupado o un índice de otro perfil dificultan el diagnóstico. | La guía orienta sobre puertos, registros y perfil activo. |

El ensayo local del commit `a407b0a` pasó los cinco pasos en modo simulado.
El ensayo con Docker de CA-12 se registra por separado cuando se ejecute.
