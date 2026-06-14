# @UnrealClaude Script
# @Name: Create_ETileType
# @Description: Creates the ETileType UserDefinedEnum asset at /Game/Blueprints/Grid/ETileType
# @Created: 2026-06-14
#
# Run Order: 1 of 5 (run before 02_create_FTileData.py)
# Run from UE Editor: Tools > Execute Python Script, or paste into Output Log Python console.

import unreal

PACKAGE_PATH = "/Game/Blueprints/Grid"
ENUM_NAME    = "ETileType"
FULL_PATH    = f"{PACKAGE_PATH}/{ENUM_NAME}"

def create_etiletype():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    if unreal.EditorAssetLibrary.does_asset_exist(FULL_PATH):
        unreal.log_warning(f"[ETileType] Already exists at {FULL_PATH} — skipping.")
        return unreal.load_asset(FULL_PATH)

    factory = unreal.EnumFactory()
    enum_asset = asset_tools.create_asset(
        asset_name=ENUM_NAME,
        package_path=PACKAGE_PATH,
        asset_class=unreal.UserDefinedEnum,
        factory=factory
    )

    if not enum_asset:
        unreal.log_error("[ETileType] create_asset returned None — asset creation failed.")
        return None

    # UserDefinedEnum always starts with "NewEnumerator0" at index 0.
    # Rename it and add the remaining values.
    enum_asset.set_enumerator_name(
        enum_asset.get_enumerator_by_name("NewEnumerator0"), "Empty"
    )

    enum_asset.add_enumerator()
    enum_asset.set_enumerator_name(
        enum_asset.get_enumerator_by_name("NewEnumerator1"), "Wall"
    )

    enum_asset.add_enumerator()
    enum_asset.set_enumerator_name(
        enum_asset.get_enumerator_by_name("NewEnumerator2"), "Floor"
    )

    enum_asset.add_enumerator()
    enum_asset.set_enumerator_name(
        enum_asset.get_enumerator_by_name("NewEnumerator3"), "Occupied"
    )

    unreal.EditorAssetLibrary.save_asset(FULL_PATH, only_if_is_dirty=False)
    unreal.log(f"[ETileType] Created at {FULL_PATH}  (Empty=0, Wall=1, Floor=2, Occupied=3)")
    return enum_asset

create_etiletype()
