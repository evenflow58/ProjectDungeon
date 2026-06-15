import unreal

# Probe what graph/pin APIs exist
bp_lib = [f for f in dir(unreal.BlueprintEditorLibrary) if 'graph' in f.lower() or 'pin' in f.lower() or 'node' in f.lower() or 'link' in f.lower() or 'break' in f.lower()]
unreal.log("BlueprintEditorLibrary graph/pin/node methods: " + str(bp_lib))

bp = unreal.load_asset("/Game/Blueprints/Simulation/BP_SimulationManager")
bp_attrs = [a for a in dir(bp) if 'graph' in a.lower() or 'function' in a.lower()]
unreal.log("Blueprint attrs: " + str(bp_attrs))