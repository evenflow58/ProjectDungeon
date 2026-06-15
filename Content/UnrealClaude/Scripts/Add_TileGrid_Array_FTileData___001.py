import unreal

struct = unreal.load_asset('/Game/Blueprints/Grid/FTileData')
unreal.log(f'FTileData loaded: {struct}')

bp = unreal.load_asset('/Game/Blueprints/Grid/BP_FloorActor')
unreal.log(f'BP_FloorActor loaded: {bp}')

pt = unreal.EdGraphPinType()
pt.pin_category = 'struct'
pt.pin_sub_category_object = struct
pt.container_type = unreal.EPinContainerType.ARRAY

ok = unreal.BlueprintEditorLibrary.add_member_variable_to_blueprint(bp, 'TileGrid', pt)
unreal.log(f'TileGrid add result: {ok}')

unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_asset('/Game/Blueprints/Grid/BP_FloorActor', only_if_is_dirty=False)
unreal.log('Done.')