# ProjectDungeon — CLAUDE.md

AI agent instructions. Read before taking any action on this project.

---

## Project Overview

ProjectDungeon is an isometric dungeon-builder simulation built in Unreal Engine 5.7. The player places buildings on a tile grid across multiple vertical floors to repel periodically arriving hero AI. The game simulates a power/resource network (ONI-style), a fixed-tick entity simulation, and floor-stack navigation. The primary design references are Oxygen Not Included, Dwarf Fortress, and Factorio. The authoritative design document is `docs/GDD.md` — read it before designing or implementing any system.

---

## Tech Stack

- **Engine:** Unreal Engine 5.7
- **Primary language:** Blueprints — all gameplay systems, simulation logic, building behavior, hero AI, and UI
- **C++:** Only used when Blueprint performance is demonstrably insufficient (profiled hot paths). Must be approved by orchestrator before writing any C++.
- **Input:** Enhanced Input System only — no legacy Input Actions in the old Input settings
- **Rendering:** Lumen (global illumination), Niagara (VFX), UE5 orthographic camera for isometric view
- **Level management:** Level Streaming or World Partition for floor-stack (one floor visible/active at a time, all floors simulate)
- **Networking:** None — single-player only, no multiplayer scaffolding

---

## Coding Conventions

### Naming (UE5 standard — enforce in Blueprints and any C++)
- Classes/Blueprints: descriptive PascalCase names (`BP_SpikeTrap`, `BP_HeroScout`, `BP_FloorGrid`)
- Variables: PascalCase (`IsPowered`, `CurrentHealth`, `TileSize`)
- Boolean variables: `bIsPowered`, `bIsConstructing` (b-prefix)
- Functions/Events: PascalCase verbs (`OnBuildingPlaced`, `CalculatePowerDraw`)
- Enums: `EBuildingState`, `EHeroArchetype`, `ETileType`
- Structs: `FTileData`, `FBuildingConfig`, `FPowerNetworkState`

### Blueprint Organization
- Each building type is its own Blueprint class inheriting from `BP_BuildingBase`
- Each hero archetype is its own Blueprint class inheriting from `BP_HeroBase`
- Logic lives in the Blueprint class — not in the Level Blueprint
- No gameplay logic in the Level Blueprint; use GameMode, GameInstance, or custom Actor Blueprints
- Data Tables for all tunable values (building stats, hero stats, research costs)

### Modular Inheritance Design
Every game entity (heroes, buildings, traps, hazards) must be built as a layered class hierarchy. The rule: **implement the smallest useful base, then extend — never duplicate**.

**Hero / Enemy hierarchy example:**
```
BP_HeroBase              ← shared stats, health, pathfinding interface, damage events
  BP_HeroGrounded        ← ground-movement logic, tile walking
    BP_HeroScout         ← fast, low-health ground hero
    BP_HeroWarrior       ← slow, high-health ground hero
  BP_HeroFlying          ← flight movement, ignores floor obstacles
    BP_HeroGargoyle      ← flying tank variant
```

**Building hierarchy example:**
```
BP_BuildingBase          ← grid registration, power draw interface, construction state
  BP_TrapBase            ← damage triggers, activation logic
    BP_SpikeTrap         ← ground-only spike variant
    BP_PendulumTrap      ← swinging arc variant
  BP_GeneratorBase       ← power production logic
    BP_CoalGenerator     ← fuel-based generator
```

**Rules for all developers and agents:**
- Before creating any new Blueprint, identify the nearest common ancestor and extend it
- Shared behavior (stat lookup, health, power registration) always lives in the base class — never copy it into a subclass
- Subclasses override only what differs: movement mode, ability activation, visual mesh, Data Table row reference
- A new "variant" of an existing entity (e.g., flying version of a grounded hero) must subclass the existing entity, not duplicate it
- If a base class needs a new shared feature, add it there — do not add it to individual subclasses separately

### File Organization
```
Content/
  Blueprints/
    Buildings/       -- BP_BuildingBase and all building subclasses
    Heroes/          -- BP_HeroBase and all hero archetype subclasses
    Grid/            -- BP_FloorActor, BP_FloorGridComponent, BP_DungeonManager
    Simulation/      -- BP_SimulationManager (tick), BP_PowerNetwork, BP_HeroArrivalManager
    UI/              -- WBP_HUD, WBP_BuildMenu, WBP_Inspector, WBP_FloorSwitcher
    GameFramework/   -- BP_DungeonGameMode, BP_DungeonGameInstance, BP_DungeonPlayerController
  DataTables/        -- Building stats, hero stats, research tree, arrival config
  VFX/               -- Niagara systems
  Materials/         -- All materials and material instances
```

---

## Agent Workflow

```
Orchestrator
  --> Designer     (design doc, spec, numbers)
  --> Developer    (Blueprint implementation)
  --> Code-Reviewer (correctness, UE5 conventions, performance)
  --> Tester       (manual QA checklist, UE5 Automation Framework where applicable)
```

- Designer produces specs before developer starts any system
- Developer does not make architectural decisions without designer spec or orchestrator approval
- Code-Reviewer runs after every developer delivery, before tester
- Tester validates against the spec, not just "does it crash"
- Open Questions in the GDD (OQ-*) require orchestrator sign-off before the affected system is implemented

---

## Architectural Decisions

These are locked structural choices that are expensive to reverse. Do not change without orchestrator approval.

| Decision | What it means | Why it's locked |
|---|---|---|
| Grid is a 2D tile array on `BP_FloorActor`, not a nav mesh | The floor actor owns and queries all tile state; buildings register to it | Deterministic simulation; pathfinding and power both run on the same logical grid |
| Simulation runs on a custom tick manager at 10 Hz | A `BP_SimulationManager` actor drives all simulation logic on a timer, not on Actor Tick | Enables pause/speed control without breaking physics or audio |
| Power network recalculates on topology change, not every tick | BFS runs when a building is placed or removed, not 10 times per second | Performance — buildings change infrequently; per-tick BFS is wasteful |
| Only one floor rendered at a time | Level streaming hides non-active floors; all floors still simulate | Lumen and Niagara cost is per-scene; rendering all floors simultaneously is not viable |
| No gameplay logic in the Level Blueprint | All logic lives in GameMode, GameInstance, or purpose-built Blueprints | Level Blueprints are hard to reuse, test, or share across floors |

---

## Key Files

- `docs/GDD.md` — authoritative design document; read before designing or implementing any system
- `CLAUDE.md` — this file
- `Content/Blueprints/` — all Blueprint source (to be created by developer)
- `Content/DataTables/` — building stats, hero stats, research tree (to be created by developer)

---

## What Not To Do

- Do not put gameplay logic in the Level Blueprint
- Do not use Actor Tick for simulation logic — use `BP_SimulationManager`'s timer-driven tick
- Do not store tile grid state in individual building Blueprints — the floor actor owns all grid state
- Do not use legacy input (old Input settings) — use Enhanced Input only
- Do not write C++ without orchestrator approval and a profiling justification
- Do not start implementing a system that has an open GDD question (OQ-*) blocking it
- Do not duplicate behavior across sibling Blueprints — if two classes share logic, it belongs in their shared base class
- Do not create a new hero or building Blueprint without first checking whether an existing base class (or intermediate class) already covers the shared behavior
