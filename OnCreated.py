import hou

def setup_game_environment(node):
    """Inicializa la cámara y el entorno visual al instanciar el HDA."""
    
    # 1. Crear la cámara y darle un nombre asociado al nodo para evitar desorden en /obj
    obj_context = hou.node('/obj')
    cam_name = f"{node.name()}_cam"
    cam = obj_context.createNode('cam', cam_name)
    
    # Podemos setear las transformaciones en una sola línea usando parmTuple
    cam.parmTuple('t').set((0, 5, 24))
    
    # 2. Configurar el Viewport y UI
    # Comprobamos que Houdini se está ejecutando con interfaz gráfica (evita crasheos en background)
    if hou.isUIAvailable():
        scene_viewer = hou.ui.paneTabOfType(hou.paneTabType.SceneViewer)
        
        # Nos aseguramos de que el panel existe y está abierto
        if scene_viewer:
            viewport = scene_viewer.curViewport()
            viewport.setCamera(cam)
            
        # 3. Mostrar mensaje de bienvenida
        msg = '¡Bienvenido al juego del Tres en Raya!\nPresiona ENTER en el Viewport para empezar a jugar.'
        hou.ui.displayMessage(msg)

    # 4. Preparar el Timeline
    hou.setFrame(1)

# kwargs['node'] hace referencia al HDA que se acaba de crear
setup_game_environment(kwargs['node'])
