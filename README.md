# Houdini Interactive Tic-Tac-Toe HDA (Tres en Raya)

Un asset digital interactivo para SideFX Houdini (SOP) que permite jugar al clásico Tres en Raya (Tic-Tac-Toe) directamente en el Viewport 3D, combinando **Python Viewer States**, un **algoritmo de decisión de Inteligencia Artificial (IA)** y una **simulación física de dinámicas (RBD)** para la destrucción final del tablero.

Este proyecto nació hace tiempo como un prototipo personal y ha sido completamente reconstruido y optimizado para ser un HDA profesional, estable y compatible con assets bloqueados (*locked assets*).

---

## 🚀 Características Clave

* **Viewer State Interactivo con Snapping**: El cursor se adapta a los puntos del tablero y muestra un círculo verde wireframe de guía en tiempo real que indica sobre qué celda libre vas a jugar.
* **Modo Contra IA**: Enfréntate al ordenador. Tú juegas con las `X` y la IA responde automáticamente colocando sus fichas `O` usando un algoritmo de decisión con un ligero retardo asíncrono para simular "pensamiento".
* **Modo Local (2 Jugadores)**: Permite jugar con un amigo en el mismo ordenador alternando turnos de forma manual en el visor.
* **Simulación Dinámica de Físicas (RBD)**: Al ganar cualquier jugador (o la IA), se detona una simulación dinámica mediante el solver Bullet de Houdini, haciendo explotar y caer las piezas tridimensionales del tablero.
* **HDA Optimizado y Seguro**: Interfaz de parámetros limpia (solo muestra el selector de modo de juego y el botón de reinicio, ocultando los estados internos de procesamiento). Configurado 100% de forma segura para evitar errores de permisos en entornos bloqueados de producción.

---

## 🛠️ Estructura del Repositorio

El HDA se ha estructurado dividiendo su código en scripts externos fáciles de mantener e integrar mediante un script de empaquetado:

* **`ticTacToe_v2.0.hda`**: El archivo HDA final listo para instalar en Houdini.
* **`PythonModule.py`**: Contiene la lógica del juego (detección de victorias, algoritmo de la IA, control de turnos y orquestación del flujo).
* **`ViewerStateModule.py`**: Define la interacción en el Viewport 3D (snapping de puntos, eventos de ratón LMB y renderizado de la guía de hover mediante `hou.SimpleDrawable`).
* **`OnCreated.py`**: Script de evento que inicializa el entorno de juego al crear el nodo (configura automáticamente la cámara en el viewport y muestra el mensaje de bienvenida).
* **`pack_hda.py`**: Script de automatización que inyecta los archivos `.py` locales dentro de las secciones correspondientes del HDA.
* **`verify_hda.py`**: Conjunto de pruebas unitarias automatizadas para validar el comportamiento del HDA en modo headless a través de `hython`.

---

## 💻 Instalación y Uso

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

## 🧠 Detalles Técnicos de Implementación

### Python Viewer State & Guías de Dibujo
El visor interactivo utiliza la clase `hou.SimpleDrawable` para proyectar una forma circular verde en la posición del punto del tablero sobre el que se hace hover. La transformación local de los puntos de la geometría se convierte a coordenadas de mundo combinando la posición local con el `worldTransform()` del nodo contenedor para asegurar que la guía se dibuje con precisión sin importar dónde esté colocado el nodo en la escena de Houdini.

### Inteligencia Artificial (IA)
El motor de IA busca secuencialmente la mejor jugada:
1. Comprueba si puede ganar en ese turno y realiza el movimiento ganador.
2. Comprueba si el jugador tiene una jugada ganadora inminente y la bloquea.
3. Intenta ocupar la celda central.
4. Ocupa esquinas aleatorias disponibles.
5. Ocupa laterales aleatorios disponibles.

### Solución de Errores de Permisos (Cook en Locked Assets)
Para garantizar la compatibilidad con el bloqueo de seguridad predeterminado de los HDAs de Houdini, el parámetro de velocidad de explosión (`multVel`) del solver dinámico no se modifica por código Python durante el cook (lo que levantaría un error `PermissionError`). En su lugar, se calcula dinámicamente con una expresión nativa de Houdini en Hscript:
```hscript
fit01(rand(ch("../points") * 7.1 + ch("../pt0x") * 3.3 + ch("../pt1y") * 1.7), 1.0, 15.0)
```
Esto permite generar velocidades y simulaciones de explosión aleatorias y diferentes en cada partida sin alterar de manera destructiva los parámetros internos del asset cerrado.

---

## 🧪 Pruebas Unitarias
Puedes validar los casos de prueba y asegurarte de que todo funciona de forma automatizada ejecutando el siguiente comando desde una terminal con el entorno de Houdini activo:

```bash
hython verify_hda.py
```
