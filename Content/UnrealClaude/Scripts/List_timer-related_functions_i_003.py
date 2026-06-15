import unreal
timer_funcs = [f for f in dir(unreal.KismetSystemLibrary) if 'timer' in f.lower() or 'Timer' in f]
unreal.log('Timer funcs: ' + str(timer_funcs))