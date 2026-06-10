import hou
import sys

try:
    print("1. Installing HDA...")
    hou.hda.installFile('ticTacToe_v2.0.hda')
    print("HDA installed successfully.")
    
    print("2. Instantiating HDA node...")
    obj = hou.node('/obj')
    geo = obj.createNode('geo')
    node = geo.createNode('ticTacToe::1.0')
    print(f"Node created: {node.path()}")
    
    module = node.hdaModule()
    
    # Check if col1 and points parameters are hidden/invisible
    print("3. Checking parameter visibility...")
    for p_name in ['points', 'input', 'update', 'col1x', 'finish']:
        parm = node.parm(p_name)
        if parm:
            is_hidden = parm.parmTemplate().isHidden()
            print(f"Parameter '{p_name}' is hidden: {is_hidden} (expected: True)")
            if not is_hidden:
                raise Exception(f"Parameter '{p_name}' is not hidden, but should be!")
        else:
            print(f"Parameter '{p_name}' not found!")
            
    print("Parameter 'start_player' is hidden:", node.parm('start_player').parmTemplate().isHidden(), "(expected: False)")
    if node.parm('start_player').parmTemplate().isHidden():
        raise Exception("Parameter 'start_player' is hidden, but should be visible!")
        
    print("Parameter 'start_player' default value is:", node.parm('start_player').evalAsInt(), "(expected: 0 - Contra IA)")
    if node.parm('start_player').evalAsInt() != 0:
        raise Exception("Parameter 'start_player' default value is not 0 (Contra IA)!")
        
    # ---------------- TEST CASE 1: Contra IA Mode ----------------
    print("\n--- TEST CASE 1: CONTRA IA MODE (AI Responds) ---")
    node.parm('start_player').set(0)
    module.restart(node)
    
    # Verify that points count starts at 0 (waiting for player)
    nPunto = node.parm('points').evalAsInt()
    print(f"Points after restart: {nPunto} (expected: 0)")
    if nPunto != 0:
        raise Exception(f"Expected 0 points after restart, got {nPunto}")
        
    # Simulate Player X move at (1, 1) (center)
    print("Simulating Player X move at (1, 1) (center)...")
    x, y, z = 0.0, 5.0, 0.0
    multiparm = node.parm("points")
    multiparm.insertMultiParmInstance(0)
    node.parm("usept0").set(1)
    node.parmTuple("pt0").set((x, y, z))
    module.ticTacToe(node)
    
    # AI responds immediately in headless mode, so points goes to 2
    nPunto = node.parm('points').evalAsInt()
    print(f"Points after Player move: {nPunto} (expected: 2 - Player + AI)")
    if nPunto != 2:
        raise Exception(f"Expected 2 points, got {nPunto}")
    matrix = module.get_board_matrix(node)
    print(f"Board matrix: {matrix}")

    # ---------------- TEST CASE 2: Local 2 Players Mode ----------------
    print("\n--- TEST CASE 2: LOCAL 2 PLAYERS MODE (No AI) ---")
    node.parm('start_player').set(1)
    module.restart(node)
    
    # Verify that points count starts at 0
    nPunto = node.parm('points').evalAsInt()
    print(f"Points after restart: {nPunto} (expected: 0)")
    if nPunto != 0:
        raise Exception(f"Expected 0 points after restart, got {nPunto}")
        
    # Simulate Player 1 (X) move at (1, 1) (center)
    print("Simulating Player 1 (X) move at (1, 1)...")
    multiparm = node.parm("points")
    multiparm.insertMultiParmInstance(0)
    node.parm("usept0").set(1)
    node.parmTuple("pt0").set((0.0, 5.0, 0.0))
    module.ticTacToe(node)
    
    # Verify nPunto is 1 (AI should NOT respond)
    nPunto = node.parm('points').evalAsInt()
    print(f"Points after Player 1 move: {nPunto} (expected: 1)")
    if nPunto != 1:
        raise Exception(f"Expected 1 point (AI should be inactive in local mode), got {nPunto}")
        
    # Simulate Player 2 (O) move at (3.33, 8.33)
    print("Simulating Player 2 (O) move at (3.33, 8.33) (top left)...")
    multiparm.insertMultiParmInstance(1)
    node.parm("usept1").set(1)
    node.parmTuple("pt1").set((3.33, 8.33, 0.0))
    module.ticTacToe(node)
    
    # Verify nPunto is 2
    nPunto = node.parm('points').evalAsInt()
    print(f"Points after Player 2 move: {nPunto} (expected: 2)")
    if nPunto != 2:
        raise Exception(f"Expected 2 points, got {nPunto}")
        
    matrix_after = module.get_board_matrix(node)
    print(f"Board matrix: {matrix_after}")
    # X (2) should be at center (1, 1), O (1) should be at top left (0, 0)
    # Row 1 Col 1 (center) = matrix_after[1][1]
    # Row 0 Col 0 (top left) = matrix_after[0][0]
    print(f"Center value: {matrix_after[1][1]} (expected: 2)")
    print(f"Top-left value: {matrix_after[0][0]} (expected: 1)")
    if matrix_after[1][1] != 2 or matrix_after[0][0] != 1:
        raise Exception("Board matrix values do not match player turns!")
        
    print("\nVerification completed successfully!")
    sys.exit(0)
except Exception as e:
    import traceback
    print("Verification failed with error:")
    traceback.print_exc()
    sys.exit(1)
