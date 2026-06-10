import hou
import os

hda_path = 'ticTacToe_v2.0.hda'
defs = hou.hda.definitionsInFile(hda_path)
if not defs:
    print("No definitions found in HDA")
    exit(1)

definition = defs[0]
sections = definition.sections()

for section_name in ['PythonModule', 'ViewerStateModule', 'OnCreated']:
    if section_name in sections:
        contents = sections[section_name].contents()
        file_path = f"{section_name}.py"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(contents)
        print(f"Extracted {section_name} to {file_path}")
    else:
        print(f"Section {section_name} not found in HDA")
