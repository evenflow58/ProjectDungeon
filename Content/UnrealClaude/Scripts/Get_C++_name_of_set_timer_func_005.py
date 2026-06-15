import unreal
f = unreal.SystemLibrary.set_timer
unreal.log(str(f))
func_name = getattr(f, "__name__", str(f))
unreal.log("func name: " + func_name)
# Try to get the underlying C++ function name
import inspect
unreal.log(str(inspect.getmembers(f))[:500])