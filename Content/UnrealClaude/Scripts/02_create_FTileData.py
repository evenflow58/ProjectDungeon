# @UnrealClaude Script
# @Name: Create_FTileData
# @Description: Creates the FTileData UserDefinedStruct at /Game/Blueprints/Grid/FTileData
# @Created: 2026-06-14
#
# Run Order: 2 of 5 (requires 01_create_ETileType.py to have been run first)
# Run from UE Editor: Tools > Execute Python Script, or paste into Output Log Python console.

import unreal

PACKAGE_PATH = "/Game/Blueprints/Grid"
STRUCT_NAME  = "FTileData"
FULL_PATH    = f"{PACKAGE_PATH}/{STRUCT_NAME}"
ENUM_PATH    = f"{PACKAGE_PATH}/ETileType"

def make_pin(category, sub_obj=None, container=unreal.EPinContainerType.NONE):
    pt = unreal.EdGraphPinType()
    pt.pin_category = category
    if sub_obj is not None:
        pt.pin_sub_category_object = sub_obj
    pt.container_type = container
    return pt

def create_ftiledata():
    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    tile_type_enum = unreal.load_asset(ENUM_PATH)
    if not tile_type_enum:
        unreal.log_error(f"[FTileData] ETileType not found at {ENUM_PATH}. Run 01_create_ETileType.py first.")
        return None

    if unreal.EditorAssetLibrary.does_asset_exist(FULL_PATH):
        unreal.log_warning(f"[FTileData] Already exists at {FULL_PATH} — skipping.")
        return unreal.load_asset(FULL_PATH)

    factory = unreal.StructureFactory()
    struct_asset = asset_tools.create_asset(
        asset_name=STRUCT_NAME,
        package_path=PACKAGE_PATH,
        asset_class=unreal.UserDefinedStruct,
        factory=factory
    )

    if not struct_asset:
        unreal.log_error("[FTileData] create_asset returned None.")
        return None

    # UserDefinedStruct starts with one auto-generated variable (MemberVar_0).
    # We rename and retype it, then add the remaining five fields.
    #
    # API note: In UE5, UserDefinedStruct editing is exposed via
    # unreal.UserDefinedStructEditorUtils (UE 5.0+).
    # get_all_vars() returns a list of FGuid values (as strings in Python).
    # rename_variable and change_variable_type take (struct, guid, value).
    # add_variable() appends a new member; the new guid is always last in get_all_vars().

    all_vars = struct_asset.get_all_vars()
    if not all_vars:
        unreal.log_error("[FTileData] Struct has no initial variable — unexpected state.")
        return None

    # ── TileX : int ──────────────────────────────────────────────────────────
    guid_0 = all_vars[0]
    unreal.UserDefinedStructEditorUtils.rename_variable(struct_asset, guid_0, "TileX")
    unreal.UserDefinedStructEditorUtils.change_variable_type(
        struct_asset, guid_0, make_pin("int")
    )

    # ── TileY : int ──────────────────────────────────────────────────────────
    unreal.UserDefinedStructEditorUtils.add_variable(struct_asset)
    guid_ty = struct_asset.get_all_vars()[-1]
    unreal.UserDefinedStructEditorUtils.rename_variable(struct_asset, guid_ty, "TileY")
    unreal.UserDefinedStructEditorUtils.change_variable_type(
        struct_asset, guid_ty, make_pin("int")
    )

    # ── TileType : ETileType (byte/enum pin) ─────────────────────────────────
    # Enums in BP use pin_category="byte" with pin_sub_category_object=<UEnum>.
    unreal.UserDefinedStructEditorUtils.add_variable(struct_asset)
    guid_tt = struct_asset.get_all_vars()[-1]
    unreal.UserDefinedStructEditorUtils.rename_variable(struct_asset, guid_tt, "TileType")
    unreal.UserDefinedStructEditorUtils.change_variable_type(
        struct_asset, guid_tt, make_pin("byte", tile_type_enum)
    )

    # ── OccupantRef : Actor object reference (nullable — left unset = null) ──
    unreal.UserDefinedStructEditorUtils.add_variable(struct_asset)
    guid_occ = struct_asset.get_all_vars()[-1]
    unreal.UserDefinedStructEditorUtils.rename_variable(struct_asset, guid_occ, "OccupantRef")
    unreal.UserDefinedStructEditorUtils.change_variable_type(
        struct_asset, guid_occ, make_pin("object", unreal.Actor.static_class())
    )

    # ── bIsPowered : bool ────────────────────────────────────────────────────
    unreal.UserDefinedStructEditorUtils.add_variable(struct_asset)
    guid_pow = struct_asset.get_all_vars()[-1]
    unreal.UserDefinedStructEditorUtils.rename_variable(struct_asset, guid_pow, "bIsPowered")
    unreal.UserDefinedStructEditorUtils.change_variable_type(
        struct_asset, guid_pow, make_pin("bool")
    )

    # ── bIsPassable : bool ───────────────────────────────────────────────────
    unreal.UserDefinedStructEditorUtils.add_variable(struct_asset)
    guid_pas = struct_asset.get_all_vars()[-1]
    unreal.UserDefinedStructEditorUtils.rename_variable(struct_asset, guid_pas, "bIsPassable")
    unreal.UserDefinedStructEditorUtils.change_variable_type(
        struct_asset, guid_pas, make_pin("bool")
    )

    unreal.EditorAssetLibrary.save_asset(FULL_PATH, only_if_is_dirty=False)
    unreal.log(f"[FTileData] Created at {FULL_PATH}")
    unreal.log("  Fields: TileX(int), TileY(int), TileType(ETileType), OccupantRef(Actor*), bIsPowered(bool), bIsPassable(bool)")
    return struct_asset

create_ftiledata()
