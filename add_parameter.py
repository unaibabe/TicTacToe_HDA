import hou

hda_path = 'ticTacToe_v2.0.hda'
defs = hou.hda.definitionsInFile(hda_path)
if not defs:
    print("No definitions found in HDA")
    exit(1)

definition = defs[0]
group = definition.parmTemplateGroup()

# Check if the parameter already exists
if group.find('start_player'):
    print("Parameter 'start_player' already exists.")
else:
    # Create the Menu Parm Template
    menu_items = ('0', '1')
    menu_labels = ('Jugador (X)', 'IA (O)')
    start_parm = hou.MenuParmTemplate('start_player', 'Quién empieza', menu_items, menu_labels, default_value=1)
    
    # Insert it before the 'restart' button
    restart_template = group.find('restart')
    if restart_template:
        group.insertBefore(restart_template, start_parm)
    else:
        group.append(start_parm)
        
    definition.setParmTemplateGroup(group)
    print("Added parameter 'start_player' to HDA definition.")
