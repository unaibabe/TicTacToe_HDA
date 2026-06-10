import hou
import random

# --- CONFIGURACIÓN DE RUTA ABSOLUTA INTERNA ---
def get_hda_node():
    return hou.pwd()

# --- ABSTRACCIÓN DEL TABLERO (Ideal para la IA) ---
def get_board_matrix(hda=None):
    """Lee los parámetros de Houdini y devuelve una matriz limpia de 3x3.
    0 = Vacío, 1 = Círculo (O), 2 = Cruz (X)
    """
    if hda is None:
        hda = get_hda_node()
    
    # Mapeo de filas (X) y columnas (Y) a índices de matriz [fila][columna]
    # Fila 0 = 'z' (arriba), Fila 1 = 'y' (centro), Fila 2 = 'x' (abajo)
    # Col 0 = 'col1' (izquierda), Col 1 = 'col2' (centro), Col 2 = 'col3' (derecha)
    row_map = {'z': 0, 'y': 1, 'x': 2}
    col_map = {'col1': 0, 'col2': 1, 'col3': 2}
    
    matrix = [[0, 0, 0] for _ in range(3)]
    
    for col_name, col_idx in col_map.items():
        for row_name, row_idx in row_map.items():
            parm = hda.parm(f"{col_name}{row_name}")
            val = parm.eval() if parm else 0
            matrix[row_idx][col_idx] = val
            
    return matrix

def get_board_parm(x, y):
    """Traduce coordenadas 3D del Viewport al nombre del parámetro del HDA."""
    row = col = None
    if abs(x - 3.33) < 0.1: row = 'z'
    elif abs(x - 0.0) < 0.1: row = 'y'
    elif abs(x - -3.33) < 0.1: row = 'x'
    
    if abs(y - 8.33) < 0.1: col = 'col1'
    elif abs(y - 5.0) < 0.1: col = 'col2'
    elif abs(y - 1.66) < 0.1: col = 'col3'
    
    if row and col:
        return f"{col}{row}"
    return None

# --- VALIDACIÓN DE MOVIMIENTOS (Solución al Bug de doble ficha) ---
def is_space_free(x, y, hda=None):
    """Comprueba si una celda del tablero está vacía basándose en sus coordenadas."""
    if hda is None:
        hda = get_hda_node()
    parm_name = get_board_parm(x, y)
    if parm_name:
        parm = hda.parm(parm_name)
        if parm:
            return parm.eval() == 0
    return False

# --- MOTOR DE EVALUACIÓN (Tu IA usará esta función directamente) ---
def check_winner(board):
    """Evalúa cualquier matriz 3x3 y devuelve el ganador (0=Ninguno, 1=O, 2=X).
    Es una función pura: no depende de parámetros de Houdini.
    """
    # Combinaciones de victoria en base a índices de la matriz [fila][columna]
    lineas = [
        # Horizontales
        [(0,0), (0,1), (0,2)], [(1,0), (1,1), (1,2)], [(2,0), (2,1), (2,2)],
        # Verticales
        [(0,0), (1,0), (2,0)], [(0,1), (1,1), (2,1)], [(0,2), (1,2), (2,2)],
        # Diagonales
        [(0,0), (1,1), (2,2)], [(0,2), (1,1), (2,0)]
    ]
    
    for linea in lineas:
        p1, p2, p3 = linea
        v1 = board[p1[0]][p1[1]]
        v2 = board[p2[0]][p2[1]]
        v3 = board[p3[0]][p3[1]]
        
        if v1 == v2 == v3 != 0:
            return v1 # Devuelve 1 o 2 si hay tres en raya
            
    return 0

# --- COORDENADAS DESDE CELDA (Para la IA) ---
def get_coords_from_cell(row, col):
    """Devuelve las coordenadas 3D asociadas a un índice de fila y columna."""
    # Fila 0 = 'z' (3.33), Fila 1 = 'y' (0.0), Fila 2 = 'x' (-3.33)
    # Col 0 = 'col1' (8.33), Col 1 = 'col2' (5.0), Col 2 = 'col3' (1.66)
    row_coords = {0: 3.33, 1: 0.0, 2: -3.33}
    col_coords = {0: 8.33, 1: 5.0, 2: 1.66}
    return (row_coords[row], col_coords[col], 0.0)

# --- IA SIMPLE PARA TRES EN RAYA ---
def get_best_move(board):
    """Inteligencia artificial simple para el Tres en Raya."""
    # 1. Comprobar si la IA puede ganar en este turno (IA es O, valor 1)
    for r in range(3):
        for c in range(3):
            if board[r][c] == 0:
                board[r][c] = 1
                if check_winner(board) == 1:
                    board[r][c] = 0
                    return r, c
                board[r][c] = 0

    # 2. Comprobar si el jugador (humano es X, valor 2) puede ganar y bloquearlo
    for r in range(3):
        for c in range(3):
            if board[r][c] == 0:
                board[r][c] = 2
                if check_winner(board) == 2:
                    board[r][c] = 0
                    return r, c
                board[r][c] = 0

    # 3. Tomar el centro si está vacío
    if board[1][1] == 0:
        return 1, 1

    # 4. Tomar una esquina aleatoria vacía
    corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
    random.shuffle(corners)
    for r, c in corners:
        if board[r][c] == 0:
            return r, c

    # 5. Tomar un lateral aleatorio vacío
    sides = [(0, 1), (1, 0), (1, 2), (2, 1)]
    random.shuffle(sides)
    for r, c in sides:
        if board[r][c] == 0:
            return r, c

    return None

# --- ORQUESTACIÓN DEL JUEGO ---
def make_ai_move(hda, board, nPunto):
    """Realiza el movimiento de la IA después del delay."""
    if hda is None:
        return
        
    try:
        # Verificar si el número de puntos ha cambiado en el delay (ej. por reinicio)
        current_nPunto = hda.parm('points').evalAsInt()
        if current_nPunto != nPunto:
            return
            
        # Doble comprobación de ganador por seguridad
        board = get_board_matrix(hda)
        if check_winner(board) != 0 or current_nPunto >= 9:
            return
            
        move = get_best_move(board)
        if move is not None:
            r, c = move
            x, y, z = get_coords_from_cell(r, c)
            
            # Añadir la ficha al multiparm en Houdini
            multiparm = hda.parm("points")
            index = current_nPunto
            multiparm.insertMultiParmInstance(index)
            hda.parm(f"usept{index}").set(1)
            hda.parmTuple(f"pt{index}").set((x, y, z))
            
            # Volcar esta ficha a los parámetros del tablero (siempre es O = 1)
            board_parm_name = get_board_parm(x, y)
            if board_parm_name:
                hda.parm(board_parm_name).set(1)
                
            # Comprobar si la IA ganó con este movimiento o si hay empate
            board[r][c] = 1
            ganador_nuevo = check_winner(board)
            if ganador_nuevo == 1:
                hou.ui.displayMessage('¡Ganó la IA (O)!')
                hda.parm('finish').pressButton()
            elif (index + 1) >= 9:
                hou.ui.displayMessage('¡Empate!')
                hda.parm('restart').pressButton()
    except hou.ObjectWasDeleted:
        # El nodo fue borrado mientras transcurría el retardo del QTimer
        pass

def ticTacToe(hda=None):
    """Actualiza el estado del juego y comprueba victorias usando la matriz."""
    if hda is None:
        hda = get_hda_node()
        
    nPunto = hda.parm('points').evalAsInt()
    start_player_parm = hda.parm('start_player')
    # Evaluar de forma robusta soportando tanto strings como enteros y etiquetas
    raw_mode = start_player_parm.eval() if start_player_parm else 0
    game_mode_is_local = str(raw_mode) in ['1', '1.0'] or 'Local' in str(raw_mode)
    game_mode = 1 if game_mode_is_local else 0
    
    # 1. Volcar los puntos del multiparm a los parámetros de las celdas
    # Reseteamos el tablero a 0 primero para que el volcado sea limpio
    reset = (0.0, 0.0, 0.0)
    hda.parmTuple('col1').set(reset)
    hda.parmTuple('col2').set(reset)
    hda.parmTuple('col3').set(reset)
    
    for i in range(nPunto):
        # En ambos modos, el primer jugador es X (2) y el segundo es O (1)
        # Turnos pares (0, 2, 4...) -> X (2)
        # Turnos impares (1, 3, 5...) -> O (1)
        valor_ficha = 2 if i % 2 == 0 else 1
            
        parm_x = hda.parm(f"pt{i}x")
        parm_y = hda.parm(f"pt{i}y")
        
        if parm_x and parm_y:
            board_parm_name = get_board_parm(parm_x.eval(), parm_y.eval())
            if board_parm_name:
                hda.parm(board_parm_name).set(valor_ficha)

    # 2. Obtener el tablero abstracto y procesar resultados
    board = get_board_matrix(hda)
    ganador = check_winner(board)
    
    if ganador == 1:
        msg = '¡Ganó el Jugador 2 (O)!' if game_mode == 1 else '¡Ganó la IA (O)!'
        hou.ui.displayMessage(msg)
        hda.parm('finish').pressButton()
        return
    elif ganador == 2:
        msg = '¡Ganó el Jugador 1 (X)!' if game_mode == 1 else '¡Ganaste tú (X)!'
        hou.ui.displayMessage(msg)
        hda.parm('finish').pressButton()
        return
    elif nPunto >= 9:
        hou.ui.displayMessage('¡Empate!')
        hda.parm('restart').pressButton()
        return

    # 3. Turno de la IA
    # La IA juega únicamente en el modo "Contra IA" (game_mode == 0) y en turnos impares (1, 3, 5, 7)
    is_ai_turn = (game_mode == 0 and nPunto % 2 != 0)
    
    if is_ai_turn:
        if hou.isUIAvailable():
            from PySide2.QtCore import QTimer
            # Retrasar el movimiento de la IA 1 segundo (1000 ms) sin bloquear el hilo principal
            QTimer.singleShot(1000, lambda: make_ai_move(hda, board, nPunto))
        else:
            # En modo headless (pruebas automáticas), ejecutar inmediatamente
            make_ai_move(hda, board, nPunto)

# --- FUNCIONES DE CONTROL DE SIMULACIÓN ---
def finish(hda=None):
    hou.setFrame(1)
    hou.playbar.setRealTime(1)
    if hda is None:
        hda = get_hda_node()
    rbdNode = hda.node('board/rbdbulletsolver1')
    if rbdNode and rbdNode.parm('resetsim'):
        rbdNode.parm('resetsim').pressButton()
    hda.parm('input').set(0)
    hou.playbar.play()
    
def restart(hda=None):
    if hda is None:
        hda = get_hda_node()
    reset = (0.0, 0.0, 0.0)
    hda.parm('input').set(1)
    hda.parm('points').set(0)
    hda.parmTuple('col1').set(reset)
    hda.parmTuple('col2').set(reset)
    hda.parmTuple('col3').set(reset)
    hou.setFrame(1)
    hou.playbar.stop()
    rbdNode = hda.node('board/rbdbulletsolver1')
    if rbdNode and rbdNode.parm('resetsim'):
        rbdNode.parm('resetsim').pressButton()
    
    # Arrancar el primer turno de la IA (juega en points=0 si empieza ella)
    ticTacToe(hda)