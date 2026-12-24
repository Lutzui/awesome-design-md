import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from setup import *
reset(); build('rosso'); bpy.ops.wm.save_as_mainfile(filepath=HERE+'/car.blend')
