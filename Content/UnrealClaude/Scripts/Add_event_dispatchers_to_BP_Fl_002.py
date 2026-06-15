import unreal

# Add OnTileStateChanged dispatcher to BP_FloorActor
bp_floor = unreal.load_asset('/Game/Blueprints/Grid/BP_FloorActor')
unreal.BlueprintEditorLibrary.add_event_dispatcher_to_blueprint(bp_floor, 'OnTileStateChanged')
unreal.BlueprintEditorLibrary.compile_blueprint(bp_floor)
unreal.EditorAssetLibrary.save_asset('/Game/Blueprints/Grid/BP_FloorActor', only_if_is_dirty=False)
unreal.log('BP_FloorActor: OnTileStateChanged dispatcher added.')

# Add 8 sim-tick dispatchers to BP_SimulationManager
bp_sim = unreal.load_asset('/Game/Blueprints/Simulation/BP_SimulationManager')
for disp in ['OnSimTick_ResourceProduction','OnSimTick_PowerNetwork','OnSimTick_BuildingBehavior','OnSimTick_HeroPathfinding','OnSimTick_HeroMovement','OnSimTick_CombatResolution','OnSimTick_DamageApplication','OnSimTick_Cleanup']:
    unreal.BlueprintEditorLibrary.add_event_dispatcher_to_blueprint(bp_sim, disp)
    unreal.log(f'  Added dispatcher: {disp}')
unreal.BlueprintEditorLibrary.compile_blueprint(bp_sim)
unreal.EditorAssetLibrary.save_asset('/Game/Blueprints/Simulation/BP_SimulationManager', only_if_is_dirty=False)
unreal.log('BP_SimulationManager: 8 tick dispatchers added.')