# Houdini Interactive Tic-Tac-Toe HDA (Tres en Raya)

Un asset interactivo para SideFX Houdini (SOP) que permite jugar al clásico Tres en Raya (Tic-Tac-Toe) directamente en el Viewport 3D, combinando **Python Viewer States**, un **algoritmo de decisión de Inteligencia Artificial (IA)** y una **simulación física de dinámicas (RBD)** para la destrucción final del tablero.

Este proyecto nació hace tiempo como un prototipo personal y ha sido completamente reconstruido y optimizado para ser un HDA profesional, estable y compatible con assets bloqueados (*locked assets*).



## Estructura del Repositorio

El HDA se ha estructurado dividiendo su código en scripts externos fáciles de mantener e integrar mediante un script de empaquetado:

* **`ticTacToe_v2.0.hda`**: El archivo HDA final listo para instalar en Houdini.
* **`PythonModule.py`**: Contiene la lógica del juego (detección de victorias, algoritmo de la IA, control de turnos y orquestación del flujo).
* **`ViewerStateModule.py`**: Define la interacción en el Viewport 3D (snapping de puntos, eventos de ratón LMB y renderizado de la guía de hover mediante `hou.SimpleDrawable`).
* **`OnCreated.py`**: Script de evento que inicializa el entorno de juego al crear el nodo (configura automáticamente la cámara en el viewport y muestra el mensaje de bienvenida).
* **`pack_hda.py`**: Script de automatización que inyecta los archivos `.py` locales dentro de las secciones correspondientes del HDA.
* **`verify_hda.py`**: Conjunto de pruebas unitarias automatizadas para validar el comportamiento del HDA en modo headless a través de `hython`.

---

##  Instalación y Uso

### 1. Instalación del Asset
1. Descarga o clona este repositorio.
2. Copia el archivo `ticTacToe_v2.0.hda` a tu carpeta de OTLs de Houdini (normalmente `~/houdini20.5/otls/`) o instálalo manualmente desde Houdini mediante:
   `Assets` -> `Install Digital Asset Library...` y seleccionando el archivo.

### 2. Cómo Jugar
1. Crea un nodo de geometría (`Geo`) en el contexto `/obj`.
2. Entra en el nodo y crea el nodo **`Tres en Raya`** (`ticTacToe::1.0`).
3. Al crearlo, la cámara del viewport se alineará automáticamente y se mostrará un mensaje de bienvenida.
4. **Presiona ENTER** en el Viewport 3D para activar el *Viewer State* interactivo.
5. Elige tu modo en el parámetro **Modo de juego** (*Contra IA* o *2 Jugadores Local*).
6. Haz clic con el **botón izquierdo del ratón (LMB)** sobre cualquier casilla del tablero para colocar tu ficha.
7. ¡Que comience la partida!

---

## Detalles Técnicos de Implementación

### Inteligencia Artificial (IA)
El motor de IA busca secuencialmente la mejor jugada:
1. Comprueba si puede ganar en ese turno y realiza el movimiento ganador.
2. Comprueba si el jugador tiene una jugada ganadora inminente y la bloquea.
3. Intenta ocupar la celda central.
4. Ocupa esquinas aleatorias disponibles.
5. Ocupa laterales aleatorios disponibles.


