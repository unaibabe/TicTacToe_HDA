import hou
import traceback

try:
    print("Loading HDA...")
    hou.hda.installFile('ticTacToe_v2.0.hda')
    print("Instantiating node...")
    obj = hou.node('/obj')
    geo = obj.createNode('geo')
    node = geo.createNode('pythonStates::1.0')
    print("Unlocking node...")
    node.allowEditingOfContents()
    
    print("Modifying parameters...")
    g1 = node.node('grouprange1')
    g2 = node.node('grouprange2')
    
    g1.parm('selectoffset1').setExpression('1 - ch("../start_player")')
    g2.parm('selectoffset1').setExpression('ch("../start_player")')
    
    print("Saving HDA definition...")
    defn = node.type().definition()
    defn.updateFromNode(node)
    
    print("Success!")
except Exception as e:
    traceback.print_exc()
