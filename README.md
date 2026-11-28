# Star-War

**Proyecto Final · Introducción a la Programación (IPRO)**  
**Escuela Colombiana de Ingeniería Julio Garavito**

**Star-War** es un videojuego arcade 2D de disparos espaciales desarrollado en **Python** y **Pygame**, configurado a una resolución de **800x600 píxeles** y **60 FPS**. El proyecto cuenta con una pantalla gráfica previa de registro e inicio de sesión, seguimiento de cuentas y resultados, un bucle principal de juego contra naves enemigas y meteoritos, y una pantalla de *Game Over* con comparación frente a la partida anterior del jugador.

---

## Características principales

* **Acceso y registro gráfico de usuarios:** Interfaz en Pygame con validación de formato de correo electrónico, control de correo único, inicio de sesión cuando el correo ya existe y la clave coincide, y opción para limpiar datos de prueba.
* **Protección de claves:** Las contraseñas se procesan mediante hashing unidireccional antes de guardarse, sin almacenarse en texto plano.
* **Mecánicas de juego:** Movimiento de la nave con las teclas de flecha, disparo normal y continuo con `SPACE`, naves enemigas con desplazamiento horizontal y disparos periódicos, y meteoritos en tres tamaños (`grande`, `mediano` y `pequeño`) con movimiento en zigzag y división en fragmentos más pequeños.
* **Power-ups temporales:** Ítems que caen en pantalla y activan efectos por tiempo limitado, como disparo rápido (con proyectiles rojos) e invulnerabilidad temporal.
* **HUD y comparación de partidas:** Muestra en pantalla el jugador activo, puntaje, tiempo transcurrido (`MM:SS`), meteoritos esquivados, meteoritos destruidos, vidas restantes y power-ups activos; al perder todas las vidas, la pantalla de *Game Over* compara los resultados con la partida anterior del mismo jugador.

---

## Arquitectura y estructura de carpetas

```text
Star-War/
├── README.md
├── main.py
├── constans.py
├── register_ui.py
├── enemies.py
├── weapons.py
├── powerups.py
└── assets/
    ├── nave.png
    ├── meteorito.png
    ├── enemigo.png
    ├── espacio.png
    ├── power.up rojo.png
    ├── power.up amarillo.png
    ├── fondo_registro.png
    └── game_over.png
Archivo / CarpetaResponsabilidad dentro del proyectoconstans.pyDefine dimensiones de pantalla (800x600), colores RGB, tamaños de entidades, tiempos de espera/duración, vidas iniciales y rutas de imágenes de fondo.register_ui.pyImplementa el formulario gráfico de registro e inicio de sesión en Pygame, valida correos, hashea contraseñas, gestiona cuentas únicas, permite limpiar datos de prueba y actualiza el registro de la última partida.enemies.pyDefine las clases Enemy (movimiento horizontal y disparos periódicos) y Meteor (tamaños grande, mediano y pequeño, movimiento en zigzag, división y puntaje).weapons.pyDefine la clase Projectile para los proyectiles disparados en pantalla.powerups.pyDefine la clase PowerUp para los ítems recolectables y su duración activa.main.pyCoordina el flujo general del juego, el registro previo, los controles, la pausa, el HUD, la pantalla de Game Over, el reinicio, la salida y la comparación con la partida anterior.assets/Contiene las imágenes utilizadas para la nave, meteoritos, enemigos, fondo espacial, power-ups y pantallas de registro y Game Over.Requisitos e instalaciónContar con Python 3.x instalado.Instalar Pygame:Bashpip install pygame
Cómo ejecutar y controlesEjecución del juegoDesde la carpeta principal del proyecto, ejecuta:Bashpython main.py
Controles en el formulario de registro e inicio de sesiónClic izquierdo: Seleccionar campos o botones en pantalla.TAB: Cambiar entre campos del formulario.ENTER: Enviar los datos o iniciar la partida una vez habilitada la sesión.Controles durante la partida y en Game OverFlechas (Arriba, Abajo, Izquierda, Derecha): Mover la nave dentro de la pantalla.SPACE: Disparar (admite disparo continuo manteniendo presionada la tecla).P: Pausar o reanudar la partida.R: Reiniciar una nueva partida desde la pantalla de Game Over.C: Salir del juego desde la pantalla de Game Over.Seguimiento de partidasEl proyecto guarda el perfil del usuario (nombre de usuario, correo validado y contraseña hasheada) junto con el resumen de su última partida. Al terminar una partida sin vidas, se muestran los resultados actuales comparados con la partida previa del mismo usuario en puntos, tiempo, meteoritos esquivados y meteoritos destruidos, y luego se actualiza el registro con la partida más reciente.
