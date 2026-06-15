# @UnrealClaude Script
# @Name: Sprint1_RunAll
# @Description: Runs all Sprint 1 setup scripts in order: ETileType -> FTileData -> BP_FloorActor -> BP_SimulationManager -> BP_DungeonGameMode
# @Created: 2026-06-14
#
# Run this single file to create all Sprint 1 foundational assets in one pass.
# Run from UE Editor: Tools > Execute Python Script and select this file.
#
# Prerequisites:
#   - Python Script Plugin must be enabled in the project
#   - Unreal Engine 5.7 must be open with the ProjectDungeon project loaded
#   - All /Game/Blueprints/* folders must exist (they are created on first open)

import unreal
import os

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))

def run_script(filename):
    path = os.path.join(SCRIPTS_DIR, filename)
    unreal.log(f"\n{'='*60}")
    unreal.log(f"Running: {filename}")
    unreal.log(f"{'='*60}")
    with open(path, "r", encoding="utf-8") as f:
        code = f.read()
    exec(compile(code, path, "exec"), {"__file__": path})

scripts = [
    "01_create_ETileType.py",
    "02_create_FTileData.py",
    "03_create_BP_FloorActor.py",
    "04_create_BP_SimulationManager.py",
    "05_create_BP_DungeonGameMode.py",
]

unreal.log("\n" + "="*60)
unreal.log("ProjectDungeon Sprint 1 — Asset Creation")
unreal.log("="*60)

for script in scripts:
    try:
        run_script(script)
    except Exception as e:
        unreal.log_error(f"FAILED in {script}: {e}")
        import traceback
        unreal.log_error(traceback.format_exc())
        unreal.log_error("Stopping. Fix the error above and re-run.")
        break
else:
    unreal.log("\n" + "="*60)
    unreal.log("Sprint 1 asset creation COMPLETE.")
    unreal.log("")
    unreal.log("NEXT STEPS (manual, in UE Editor):")
    unreal.log("")
    unreal.log("1. Set variable defaults in BP_FloorActor (Details panel, My Blueprint tab):")
    unreal.log("   FloorIndex=0, GridWidth=32, GridHeight=32, TileSize=200.0")
    unreal.log("")
    unreal.log("2. Set variable defaults in BP_SimulationManager:")
    unreal.log("   SimulationInterval=0.1, SimulationSpeed=1.0, bIsPaused=false, CurrentTick=0")
    unreal.log("")
    unreal.log("3. Implement BeginPlay in BP_FloorActor -> call InitializeGrid")
    unreal.log("")
    unreal.log("4. Implement function bodies in BP_FloorActor:")
    unreal.log("   - InitializeGrid: For loop GridWidth*GridHeight, create FTileData per tile,")
    unreal.log("     set TileX/TileY/TileType=Floor/bIsPassable=true, Add to TileGrid")
    unreal.log("   - GetTileAtXY(TileX,TileY)->FTileData: bounds check (0<=X<GridWidth, 0<=Y<GridHeight),")
    unreal.log("     return TileGrid[TileY*GridWidth + TileX] or empty struct if OOB")
    unreal.log("   - SetTileState(TileX,TileY,ETileType,OccupantRef): compute index, update TileGrid entry,")
    unreal.log("     broadcast OnTileStateChanged(TileX, TileY, updated FTileData)")
    unreal.log("   - WorldToTile(WorldLocation)->TileX,TileY: divide X,Y by TileSize, clamp to [0,GridWidth-1] / [0,GridHeight-1]")
    unreal.log("   - TileToWorld(TileX,TileY)->WorldLocation: multiply TileX*TileSize + ActorLocation.X, same for Y")
    unreal.log("")
    unreal.log("5. Implement function bodies in BP_SimulationManager:")
    unreal.log("   - StartSimulation: Set Timer by Function Name (SimulationTick), Rate=SimulationInterval/SimulationSpeed, Looping=true")
    unreal.log("   - SimulationTick: Branch on bIsPaused (return if true), else Increment CurrentTick,")
    unreal.log("     then call all 8 dispatchers in order")
    unreal.log("   - PauseSimulation: Set bIsPaused=true")
    unreal.log("   - ResumeSimulation: Set bIsPaused=false")
    unreal.log("   - SetSimulationSpeed(NewSpeed): Set SimulationSpeed=NewSpeed, call StopSimulation, call StartSimulation")
    unreal.log("   - StopSimulation: Clear Timer by Handle (SimTimerHandle)")
    unreal.log("   - BeginPlay: Call StartSimulation")
    unreal.log("")
    unreal.log("6. Implement BeginPlay in BP_DungeonGameMode (boot sequence):")
    unreal.log("   Step 1: SpawnActor(BP_SimulationManager, FTransform identity) -> SimulationManagerRef")
    unreal.log("   Step 2: SpawnActor(BP_FloorActor, FTransform identity) -> set FloorIndex=0,")
    unreal.log("           call InitializeGrid, Add to Array (RegisteredFloors), set ActiveFloorRef")
    unreal.log("   Step 3: SimulationManagerRef -> StartSimulation()")
    unreal.log("")
    unreal.log("7. Implement registry functions in BP_DungeonGameMode:")
    unreal.log("   - GetSimulationManager: Return node -> SimulationManagerRef")
    unreal.log("   - GetActiveFloor: Return node -> ActiveFloorRef")
    unreal.log("   - RegisterFloor(FloorActor): Add FloorActor to Array -> RegisteredFloors")
    unreal.log("   - GetFloorByIndex(Index): ForEachLoop over RegisteredFloors,")
    unreal.log("     Branch: FloorActor.FloorIndex == Index -> Return FloorActor (cast to BP_FloorActor)")
    unreal.log("     After loop with no match -> Return null / empty ref")
    unreal.log("")
    unreal.log("8. Set BP_DungeonGameMode as default GameMode:")
    unreal.log("   Edit > Project Settings > Maps & Modes > Default GameMode")
    unreal.log("   Set to: BP_DungeonGameMode")
    unreal.log("   (Or: already done in DefaultGame.ini by the setup script if you ran it)")
    unreal.log("")
    unreal.log("="*60)
