import hou
import traceback
import sys

try:
    hda_file = 'ticTacToe_v2.0.hda'
    print("1. Installing HDA...")
    hou.hda.installFile(hda_file)
    
    # Clean up any leftover temp nodes
    obj = hou.node('/obj')
    temp_geo = obj.node('temp_geo')
    if temp_geo:
        temp_geo.destroy()
        print("Cleaned up old temp_geo node.")
        
    # Get the old definition
    defs = hou.hda.definitionsInFile(hda_file)
    old_defn = None
    for d in defs:
        if d.nodeTypeName() in ['pythonStates', 'pythonStates::1.0']:
            old_defn = d
            break
            
    if not old_defn:
        # Fallback to copy from ticTacToe if pythonStates doesn't exist
        for d in defs:
            if d.nodeTypeName() in ['ticTacToe', 'ticTacToe::1.0']:
                old_defn = d
                break
                
    if not old_defn:
        print("Error: Source definition (pythonStates or ticTacToe) not found in HDA.")
        sys.exit(1)
        
    print(f"Found old definition: {old_defn.nodeTypeName()}")
    
    # Store old sections in memory before creating the new digital asset (which overwrites the HDA file)
    old_sections = {}
    for sec_name, sec in old_defn.sections().items():
        try:
            old_sections[sec_name] = sec.contents()
        except:
            pass
            
    # 1. Instantiate the old SOP node to copy from
    temp_geo = obj.createNode('geo', 'temp_geo')
    temp_node = temp_geo.createNode(old_defn.nodeTypeName(), 'temp_pythonStates')
    temp_node.allowEditingOfContents()
    
    # 2. Create the new SOP subnet that will become the new HDA
    ticTacToe_subnet = temp_geo.createNode('subnet', 'ticTacToe_sop')
    # Remove default children inside the new SOP subnet
    for c in ticTacToe_subnet.children():
        c.destroy()
        
    # 3. Copy children from old HDA to the new SOP subnet
    print("Copying internal nodes...")
    hou.copyNodesTo(temp_node.children(), ticTacToe_subnet)
    
    # 4. Set expressions on grouprange1 and grouprange2 inside the subnet
    g1 = ticTacToe_subnet.node('grouprange1')
    g2 = ticTacToe_subnet.node('grouprange2')
    if g1:
        g1.parm('selectoffset1').setExpression('1 - ch("../start_player")')
        print("Configured grouprange1 expression.")
    if g2:
        g2.parm('selectoffset1').setExpression('ch("../start_player")')
        print("Configured grouprange2 expression.")
        
    # Set display and render flags on timeshift1
    ts = ticTacToe_subnet.node('timeshift1')
    if ts:
        ts.setDisplayFlag(True)
        ts.setRenderFlag(True)
        print("Set display/render flags on timeshift1.")
        
    # 5. Build the parameter template group
    old_group = old_defn.parmTemplateGroup()
    group = hou.ParmTemplateGroup()
    
    sop_parm_names = ['start_player', 'restart', 'col1', 'col2', 'col3', 'finish', 'points', 'input', 'update']
    
    for p_name in sop_parm_names:
        pt = old_group.find(p_name)
        if p_name == 'start_player':
            menu_items = ('0', '1')
            menu_labels = ('Contra IA', '2 Jugadores (Local)')
            pt = hou.MenuParmTemplate('start_player', 'Modo de juego', menu_items, menu_labels, default_value=0)
            
        if pt:
            # Hide internal state parameters
            if p_name in ['col1', 'col2', 'col3', 'points', 'input', 'update', 'finish']:
                pt.hide(True)
                
            # Set script callback on start_player so changing it restarts the game
            if p_name == 'start_player':
                pt.setScriptCallback('hou.phm().restart()')
                pt.setScriptCallbackLanguage(hou.scriptLanguage.Python)
                
            group.append(pt)
            print(f"Added parameter: {p_name} (hidden: {pt.isHidden()})")
            
    # 6. Create the new Digital Asset definition
    print("Creating new digital asset definition ticTacToe::1.0...")
    new_node = ticTacToe_subnet.createDigitalAsset(
        name='ticTacToe::1.0',
        hda_file_name=hda_file,
        description='Tres en Raya (Tic-Tac-Toe)'
    )
    new_defn = new_node.type().definition()
    
    # Set parameter group
    new_defn.setParmTemplateGroup(group)
    
    # 7. Copy and write sections
    print("Setting up HDA sections...")
    
    # We will write the PythonModule and ViewerStateModule from disk files
    with open('PythonModule.py', 'r', encoding='utf-8') as f:
        new_defn.addSection('PythonModule', f.read())
        
    with open('ViewerStateModule.py', 'r', encoding='utf-8') as f:
        new_defn.addSection('ViewerStateModule', f.read())
        
    # Read OnCreated.py from root folder or fallback to old folder
    import os
    on_created_path = 'OnCreated.py' if os.path.exists('OnCreated.py') else 'old/OnCreated.py'
    with open(on_created_path, 'r', encoding='utf-8') as f:
        new_defn.addSection('OnCreated', f.read())
        
    # Set scripts to run as Python
    new_defn.setExtraFileOption('OnCreated/IsPython', True)
    new_defn.setExtraFileOption('ViewerStateInstall/IsPython', True)
    new_defn.setExtraFileOption('ViewerStateUninstall/IsPython', True)
    
    # Set DefaultState section so the viewer state automatically activates
    new_defn.addSection('DefaultState', 'ticTacToe')
    
    # Copy other useful metadata sections from the cached old sections dictionary
    for sec_name, sec_content in old_sections.items():
        if sec_name not in ['Contents', 'Contents.gz', 'CreateScript', 'DialogScript', 'Tools.shelf', 'DialogSection',
                            'PythonModule', 'ViewerStateModule', 'OnCreated', 'DefaultState']:
            try:
                new_defn.addSection(sec_name, sec_content)
                print(f"Copied metadata section: {sec_name}")
            except Exception as e:
                pass
                
    # Save the new definition
    print("Updating HDA from node...")
    new_defn.updateFromNode(new_node)
    
    # 8. Clean up temp nodes
    temp_geo.destroy()
    print("Cleaned up temp nodes.")
    
    # 9. Destroy the old definition from the HDA library if it was pythonStates
    if 'pythonStates' in old_defn.nodeTypeName():
        print("Deleting old pythonStates::1.0 definition...")
        old_defn.destroy()
    else:
        print("Source definition was already ticTacToe, skipping delete.")
    
    print("\nRenaming and cleaning completed successfully!")
    sys.exit(0)
except Exception as e:
    traceback.print_exc()
    sys.exit(1)
