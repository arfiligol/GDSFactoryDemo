import sys

import gmsh

# 預設開啟 mesh.msh，也可以透過參數傳入檔名
filename = sys.argv[1] if len(sys.argv) > 1 else "notebooks/self-learning/mesh.msh"

gmsh.initialize()
gmsh.open(filename)
print(f"Opened {filename}")
gmsh.fltk.run()
gmsh.finalize()
