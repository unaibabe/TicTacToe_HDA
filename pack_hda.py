import hou

hda_path = 'ticTacToe_v2.0.hda'
defs = hou.hda.definitionsInFile(hda_path)
if not defs:
    print("No definitions found in HDA")
    exit(1)

definition = defs[0]

for section_name in ['PythonModule', 'ViewerStateModule', 'OnCreated']:
    file_path = f"{section_name}.py"
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            contents = f.read()
        
        sections = definition.sections()
        if section_name not in sections:
            definition.addSection(section_name)
            print(f"Added section {section_name} to definition.")
            
        definition.sections()[section_name].setContents(contents)
        print(f"Packed {file_path} back into {section_name}")
        
        if section_name == 'OnCreated':
            definition.setExtraFileOption('OnCreated/IsPython', True)
            print("Set OnCreated script language to Python.")
            
    except FileNotFoundError:
        print(f"File {file_path} not found, skipping pack for this section")

# Set scripts to run as Python
definition.setExtraFileOption('ViewerStateInstall/IsPython', True)
definition.setExtraFileOption('ViewerStateUninstall/IsPython', True)

print("HDA update complete.")
