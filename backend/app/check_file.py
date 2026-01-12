import os
from pathlib import Path

# 1. Calculate where Python thinks the folder is
# This mimics the logic in your main.py: Path(__file__).parent.parent / "Design"
# But since we are running this script FROM the backend folder, we just look for "Design"
base_dir = Path.cwd()
design_folder = base_dir / "Design"
target_file = design_folder / "door_master.gltf"

print("-" * 30)
print(f"I am running in:   {base_dir}")
print(f"I am looking for:  {design_folder}")
print("-" * 30)

if not design_folder.exists():
    print("❌ ERROR: The 'Design' folder does not exist here!")
    print("   Here is what I see in this folder:")
    for item in base_dir.iterdir():
        print(f"   - {item.name}")
else:
    print("✅ The 'Design' folder exists.")
    print("   Contents of 'Design':")
    found = False
    for item in design_folder.iterdir():
        print(f"   - {item.name}")
        if item.name == "door_master.gltf":
            found = True
    
    print("-" * 30)
    if found:
        print("✅ SUCCESS! Python sees 'door_master.gltf'.")
        print("   If the website still fails, restart your server.")
    else:
        print("❌ FAILURE: Python cannot see 'door_master.gltf'.")
        print("   Check for double extensions (like .gltf.txt) in the list above.")