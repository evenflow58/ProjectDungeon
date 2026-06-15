import unreal
import re

# Find the actual function name in KismetSystemLibrary
ksl = unreal.SystemLibrary.static_class()
funcs = []
for attr in dir(unreal.SystemLibrary):
    if 'timer' in attr.lower():
        funcs.append(attr)
unreal.log('Python timer funcs: ' + str(funcs))