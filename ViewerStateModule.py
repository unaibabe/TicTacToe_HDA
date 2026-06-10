"""
State:          TicTacToeState
State type:     pythonStates
Description:    Interactive Tic-Tac-Toe Board
Author:         unaib
"""

import hou
import viewerstate.utils as su

class State(object):
    MSG = "Haz click izquierdo (LMB) en un punto del tablero para colocar tu ficha."

    def __init__(self, state_name, scene_viewer):
        self.state_name = state_name
        self.scene_viewer = scene_viewer

        self.pressed = False
        self.index = 0    
        self.node = None

    def pointCount(self):
        """ Obtiene el número de instancias actuales en el multiparm. """
        try:
            multiparm = self.node.parm("points")
            return multiparm.evalAsInt()
        except:
            return 0

    def start(self):
        if not self.pressed:
            self.scene_viewer.beginStateUndo("Añadir ficha")
            self.index = self.pointCount()
            multiparm = self.node.parm("points")
            multiparm.insertMultiParmInstance(self.index)

        self.pressed = True

    def finish(self):
        if self.pressed:
            self.scene_viewer.endStateUndo()
        self.pressed = False

    def onEnter(self, kwargs):
        self.node = kwargs["node"]

        if not self.node:
            raise Exception("No se ha encontrado el nodo HDA.")

        self.scene_viewer.setPromptMessage(State.MSG)
        
        # Activamos el snapping a puntos en el viewport
        self.scene_viewer.setSnappingMode(hou.snappingMode.Point)
        
        # Crear la geometría del hover guide (un círculo verde)
        geo = hou.Geometry()
        try:
            circle_verb = hou.sopNodeTypeCategory().nodeVerb("circle")
            circle_verb.setParms({'radx': 0.6, 'rady': 0.6, 'plane': 0})
            circle_verb.execute(geo, [])
        except:
            pass
            
        self.guide = hou.SimpleDrawable(self.scene_viewer, geo, "ticTacToe_hover_guide")
        self.guide.setDisplayMode(hou.drawableDisplayMode.WireframeMode)
        self.guide.setWireframeColor(hou.Color((0.0, 1.0, 0.0))) # Verde
        self.guide.enable(True)
        self.guide.show(False) # Oculto por defecto

    def onInterrupt(self, kwargs):
        self.finish()

    def onResume(self, kwargs):
        self.scene_viewer.setPromptMessage(State.MSG)

    def onMouseEvent(self, kwargs):
        try:
            ui_event = kwargs["ui_event"]
            device = ui_event.device()
            
            # Obtener el snapping ray
            snap_dict = ui_event.snappingRay()            
            show_guide = False
            
            if snap_dict.get('snapped'):
                point_index = snap_dict['point_index']
                current_geo = self.node.geometry()
                
                if current_geo and point_index < len(current_geo.points()):
                    point = current_geo.point(point_index)
                    pointPos = point.position()
                    
                    # Check whose turn it is
                    game_mode_val = 0
                    try:
                        start_player_parm = self.node.parm('start_player')
                        if start_player_parm:
                            game_mode_val = start_player_parm.eval()
                    except:
                        pass
                    nPunto = self.pointCount()
                    
                    # Chequeo difuso y robusto del modo local (si contiene 'Local' o es '1' o 1)
                    game_mode_is_local = str(game_mode_val) in ['1', '1.0'] or 'Local' in str(game_mode_val)
                    game_mode_is_ai = not game_mode_is_local
                    
                    # El jugador puede cliquear siempre en modo local. En modo IA, solo en turnos pares (X).
                    is_player_turn = not (game_mode_is_ai and nPunto % 2 != 0)
                    
                    if is_player_turn and self.node.hdaModule().is_space_free(pointPos[0], pointPos[1], self.node):
                        # Posicionar y mostrar la guía en la posición del punto (mundo)
                        # Necesitamos el world transform del nodo contenedor (parent ObjNode)
                        obj_node = self.node
                        while obj_node and not isinstance(obj_node, hou.ObjNode):
                            obj_node = obj_node.parent()
                        
                        world_matrix = obj_node.worldTransform() if obj_node else hou.Matrix4(1)
                        
                        # Convertir la posición local del punto a coordenadas de mundo para la guía
                        pointWorldPos = pointPos * world_matrix
                        
                        matrix = hou.Matrix4(world_matrix.asTuple())
                        matrix.setAt(3, 0, pointWorldPos[0])
                        matrix.setAt(3, 1, pointWorldPos[1])
                        matrix.setAt(3, 2, pointWorldPos[2])
                        self.guide.setTransform(matrix)
                        self.guide.show(True)
                        show_guide = True
                        
                        # Si el usuario hace click para jugar (soportamos tanto Picked como Start para máxima fiabilidad)
                        if device.isLeftButton() and ui_event.reason() in [hou.uiEventReason.Picked, hou.uiEventReason.Start]:
                            self.guide.show(False)
                            self.start()
                            self.node.parm(f"usept{self.index}").set(1)
                            self.node.parmTuple(f"pt{self.index}").set(pointPos)
                            self.finish() 
                            
                            self.node.parm('update').pressButton()
                            return True
                            
            if not show_guide and hasattr(self, 'guide') and self.guide:
                self.guide.show(False)
                
            return False
        except Exception as e:
            # Mostrar cualquier excepción en la barra de estado del visor interactivo
            self.scene_viewer.setPromptMessage(f"ERROR: {str(e)}")
            return False

    def onExit(self, kwargs):
        self.scene_viewer.setSnappingMode(hou.snappingMode.Off)
        if hasattr(self, 'guide') and self.guide:
            self.guide.show(False)
            self.guide.enable(False)
            self.guide = None
            
        if self.node:
            self.node.parm('restart').pressButton()

def createViewerStateTemplate():
    """ Mandatory entry point to create and return the viewer state template """
    state_typename = kwargs["type"].definition().sections()["DefaultState"].contents()
    state_label = "ticTacToe"
    state_cat = kwargs["type"].category()

    template = hou.ViewerStateTemplate(state_typename, state_label, state_cat)
    template.bindFactory(State)
    template.bindIcon(kwargs["type"].icon())

    return template