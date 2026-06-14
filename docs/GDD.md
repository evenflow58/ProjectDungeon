# ProjectDungeon — Game Design Document

**Version:** 0.4 (Pre-production)
**Date:** 2026-06-13
**Status:** Draft — pending orchestrator sign-off before developer starts

---

## 1. Concept Statement

ProjectDungeon is an isometric dungeon-builder simulation where the player is the dungeon's architect and operator. The core gameplay loop is **building, not fighting** — the player designs, powers, and expands a multi-floor dungeon. Heroes arrive periodically on their own schedule and attempt to reach the Dungeon Heart; the player's job is to have built a dungeon capable of stopping them before they arrive, not to react in real time to combat. The dungeon runs itself. The player plans, builds, and watches their creation work.

Success requires layering offensive traps, supporting them with a functional power grid, managing resources across multiple vertical floors, and making smart placement decisions — all of which are simulated on a discrete tick loop.

---

## 2. Core Pillars

| Pillar | Description |
|---|---|
| **Building is the Game** | The primary joy is designing and expanding the dungeon. Hero arrivals are pressure that motivates good design, not the main event. |
| **Systems over Scripting** | Every outcome emerges from simulated systems — power actually flows, heroes actually pathfind. Nothing is faked or scripted. |
| **Meaningful Placement** | Tile placement decisions have lasting consequences. Positioning, adjacency, and power routing all matter. |
| **Legible Complexity** | Depth is revealed progressively. A new player can place a spike trap and succeed. An expert routes tiered power, exploits hero behavior, and chains synergies. The simulation must never hide why something failed. |
| **Vertical Exploration** | The dungeon is a stack of floors. Floor transitions are chokepoints and opportunities, not just elevators. |

---

## 3. Player Role

The player is the **Dungeon Architect** — they do not control units or fight directly. Their actions are:

- Placing and upgrading buildings on the tile grid
- Routing power/resource networks between buildings
- Managing floor-level resource budgets (power draw, structural integrity — TBD)
- Opening the dungeon to heroes when ready (see Section 5.4)
- Researching new building unlocks through a persistent progression tree

The player never directly controls the dungeon's defenders. All combat outcomes are simulation-driven.

---

## 4. Win and Lose Conditions

### Win Condition
- The dungeon has no fixed "win" — the goal is to build a dungeon that survives indefinitely
- Players earn a **Dungeon Rating** based on: how long the dungeon survived, how many heroes were repelled, floors constructed
- Higher ratings unlock cosmetic skins and starting bonuses for future runs

### Lose Condition
- A hero reaches and destroys the **Dungeon Heart** — a core structure on Floor 1
- The Heart is always on Floor 1 (ground level entry), heroes navigate toward it as their target
- It cannot be moved once placed
- *Optional soft-fail (TBD):* Heart takes damage but survives; player continues at a resource penalty

---

## 5. Core Systems

### 5.1 Grid and Floor System

**Grid**
- Each floor is a 2D tile grid, configurable per floor (default: 32x32 tiles)
- Tiles are categorized: Empty, Wall, Floor, Void (impassable by default)
- Buildings occupy 1x1 to NxM tile footprints (defined per building)
- Grid state is authoritative — all pathfinding and power simulation operates on the grid, not world-space coordinates

**Floor Stack**
- Dungeon is a vertical stack of floors (Z-levels), minimum 1, no hard cap (soft cap TBD)
- Only one floor is rendered/visible at a time (level streaming manages this)
- Floor transitions via Staircase or Elevator buildings — bidirectional traversal links between adjacent floors
- Heroes determine their current floor and query only that floor's grid for pathfinding
- The player switches floors via UI; the simulation ticks all floors regardless of visibility

**Adjacency**
- Buildings may declare adjacency bonuses with compatible neighbor types (e.g., Generator adjacent to Power Conduit gains +10% efficiency)
- Adjacency is checked at placement and on neighbor change, not every tick

### 5.2 Resource and Power System

**Design Intent:** Power is a hard constraint, not a soft suggestion. An unpowered building does nothing. The player routes and balances power the same way ONI players route oxygen.

**Resources (initial set)**

| Resource | Description | Analogy |
|---|---|---|
| **Power** | Energy consumed per tick by active buildings | ONI wattage |
| **Gold** | Currency earned by repelling heroes; spent on buildings/research | Factorio coins |
| **Materials** | Spent to construct/upgrade buildings | DF construction materials |
| **Essence** | Rare resource from elite heroes; unlocks advanced buildings | Prestige currency |

**Power Network**
- Power produced by Generator buildings, consumed by powered buildings
- Power flows through Wire/Conduit tiles placed by the player
- Networks are distinct — a building not connected to a generator receives zero power
- Network state recalculates on topology change (placement, removal, connection break), not every tick
- Overload: if draw exceeds supply, the network shuts all buildings down for a configurable penalty duration (default: 5 seconds), then resumes at 50% efficiency until draw is reduced
- Buildings may have Standby Mode: active at reduced capability when power is below minimum threshold

**Power Budget UI**
- Per-floor power bar: supply vs. draw
- Network highlighting: mouseover a wire highlights its connected buildings and their draw values
- Overload warning appears before projected overload based on current draw trajectory

### 5.3 Building System

**Building Archetypes**

| Archetype | Role | Examples |
|---|---|---|
| **Offensive** | Damage or slow heroes | Spike Trap, Arrow Turret, Poison Vent |
| **Barrier** | Block or redirect hero paths | Reinforced Wall, Locked Door, Portcullis |
| **Support** | Enable or amplify other buildings | Power Generator, Power Conduit, Power Buffer |
| **Utility** | Indirect benefit | Gold Vault, Research Chamber, Observation Post |
| **Transition** | Connect floors | Staircase (1-tile, bidirectional), Elevator (2x1, faster, power-dependent) |

**Building Lifecycle**

1. **Blueprint** — Player selects a building from the build menu; ghost preview renders on grid (green = valid, red = blocked, yellow = valid but unpowered)
2. **Placement** — Confirmed on click; Materials deducted; building enters Constructing state
3. **Constructing** — Duration varies by building. During construction the building does not function.
4. **Active** — Fully operational if powered (or power-independent)
5. **Damaged** — Hero attacks reduce building HP; damaged buildings operate at reduced efficiency
6. **Destroyed** — Building removed from grid; tile reverts to Empty; power topology recalculates

**Upgrade Path**
- Buildings have 3 upgrade tiers (Tier 1 = base, Tier 3 = maximum)
- Upgrade costs scale at 2x base cost per tier
- Upgrades improve primary stats (damage, power output, HP) by defined multipliers — see building Data Tables
- Upgrades are in-place; brief animation plays

### 5.4 Hero Arrival System

**Design Intent:** Heroes are not a scripted event — they arrive organically when the dungeon is "open." The player controls the pacing by deciding when to open the dungeon. The challenge comes from accumulated dungeon depth (more floors = more entry points, harder-to-reach Heart) and growing hero strength over time.

**How It Works**
- The player has an **Open/Closed** toggle for the dungeon
- While Open: hero parties arrive at randomized intervals (configurable, default: 90–180 seconds real time)
- While Closed: no heroes arrive; the player can build freely
- Closing the dungeon mid-arrival does not despawn heroes already inside
- Arrival frequency and hero strength increase gradually based on total elapsed Open time (a global Threat Level value)

**Hero Goal:** Reach the Dungeon Heart on Floor 1. Heroes pathfind toward it using A* on the tile grid. They navigate floor transitions as traversal nodes.

**Hero Behavior States**

| State | Trigger | Behavior |
|---|---|---|
| **Navigating** | Default | A* path to Heart; move along path |
| **Attacking** | Building in attack range | Stop moving; attack target building |
| **Retreating** | HP below 25% | Pathfind toward dungeon exit |
| **Dead** | HP = 0 | Drop loot; remove from simulation; award Gold |
| **Stunned** | Crowd-control applied | Cannot act for duration; resume after |

**Hero Archetypes (initial set)**

| Archetype | HP | Speed | Attack | Special |
|---|---|---|---|---|
| Scout | 50 | 1.5x | 5 | Ignores locked doors |
| Fighter | 200 | 1.0x | 20 | Can attack walls |
| Mage | 100 | 0.8x | 40 AoE | Attacks power conduits preferentially |
| Healer | 80 | 0.9x | 5 | Heals adjacent heroes each tick |
| Berserker | 300 | 1.2x | 35 | Never retreats |

**Pathfinding Notes**
- Pathfinding computed on logical tile grid, not nav mesh
- Recomputed when: a building is placed/destroyed that changes tile traversability, or a hero's current path is blocked
- Heroes each maintain individual paths; path cache shared for heroes on same floor targeting same destination

### 5.5 Simulation Tick

**Tick Architecture**
- Simulation runs on a fixed logical tick rate: **10 ticks/second** (100ms per tick)
- All resource flows, power network state, hero behavior state machines, and building effects evaluate on the simulation tick
- Visual interpolation (hero movement, VFX) runs at render frame rate, sampling between tick states
- The player may **Pause** the simulation at any time; unpausing resumes from exact tick state
- Speed control: 0.5x, 1x, 2x, 3x (modifies tick rate multiplier, not engine time dilation)
- Floors not currently visible still tick — the dungeon is always live

**Tick Evaluation Order (per tick)**

1. Power network resolve (supply/draw balance, overload check)
2. Building active effects (traps fire, generators produce)
3. Hero behavior state evaluation (pathfind if needed, attack if in range)
4. Hero movement (advance along path by speed * tick_delta)
5. Damage resolution (apply queued damage to buildings and heroes)
6. Loot and resource credit
7. Hero arrival check (if dungeon is Open and arrival timer elapsed, spawn next party)
8. UI dirty flags set (floors with changed state notify UI)

### 5.6 Dungeon Generation and Biomes

**Design Intent:** Every new run begins with a procedurally generated dungeon seed. The player is not handed a blank slate — they inherit a dungeon shaped by terrain, biome, and resource distribution. This creates meaningful variety between runs while keeping the building challenge intact.

**New Game Flow**
1. Player starts a new run → seed is generated (or manually entered for sharing)
2. The generation algorithm creates a floor stack with:
   - Pre-carved cave geometry (which tiles are Wall vs. Void vs. traversable)
   - Resource node placement (ore veins, mana springs, etc.) scattered across floors
   - Biome assignment per floor (some runs may span 2 biomes across floors)
   - Dungeon Heart chamber pre-carved on Floor 1 (fixed anchor point, never randomized)
3. The player begins with the Dungeon Heart placed and a small cleared area on Floor 1; everything else must be excavated and built

**Procedural Generation Rules**
- Each floor is generated as a cave network using **cellular automata** — birth/survival rules applied over several passes, then a corridor post-pass guarantees at least one connected path between the stairwell entry and the deepest room on each floor
- Minimum traversable path must always exist from the Floor 1 entry to the Dungeon Heart (guaranteed by generation pass)
- Resource nodes are seeded per biome rarity table; richer resources appear deeper (higher floor index = deeper underground)
- Floor 1 always has a clear entry corridor (heroes must have a spawnable entry point)

**Biomes**

Biomes determine the environmental character of a floor — its tile aesthetics, available resources, hazards, and which hero types it attracts. A run is assigned a primary biome on generation; deep floors may shift to a secondary biome.

| Biome | Theme | Unique Resources | Environmental Effect | Hero Affinity |
|---|---|---|---|---|
| **Stone Depths** | Generic underground; starter biome | Iron Ore, Coal | None — baseline | All archetypes |
| **Fungal Warren** | Bioluminescent mushroom caves | Spore Dust, Mycelium | Organic buildings gain passive HP regen; fire-type traps have reduced range | Scout, Healer |
| **Magma Fissure** | Deep volcanic rock, lava channels | Magma Stone, Sulfur | Lava tiles deal damage to heroes moving over them; buildings near lava vents gain free heat power | Berserker |
| **Glacial Vault** | Frozen cavern, ice-crystal formations | Ice Crystal, Permafrost | Heroes move slower on ice tiles; some conduit types freeze if not insulated | Fighter, Mage |
| **Arcane Ruin** | Ancient magical structure | Essence Shards, Runed Stone | Magical buildings gain bonus efficiency; Mage heroes deal increased damage to buildings here | Mage |

**Resource Nodes**
- Nodes appear as tile-anchored objects on the grid; buildings of type **Extractor** must be placed adjacent to harvest them
- Node richness is finite — once depleted, the tile reverts to empty (no respawn)
- Biome-specific resources are required to build advanced buildings of that biome's branch (e.g., Magma Stone required for Lava Trap)
- Deeper floors always yield higher quantities of richer resources (design tension: venturing deeper is more rewarding but harder to defend)

**Seed Sharing**
- The run seed is always displayed in the save file and on the lose/retire screen
- Entering a known seed at new-game start reproduces the exact same floor geometry, biome, and resource placement

---

### 5.7 Progression System

**Research Tree**
- Buildings and upgrades are locked behind a Research Tree
- Research is purchased with Essence and (later tiers) Gold
- Tree organized into branches: Offense, Defense, Support, Utility
- **Research persists across runs (meta-progression)** — unlocks carry forward permanently
- Initial tree depth: 3 tiers per branch, approximately 30 total nodes

**Save System**
- The dungeon can be saved at any time (like ONI) — including mid-run, while paused, or between hero arrivals
- Full simulation state is serialized: grid state, buildings, hero positions, power network, resources, research progress
- Load resumes from exact saved state

**Dungeon Rating**
- Each run session awards a Dungeon Rating based on survival time, heroes repelled, and floors built
- Ratings unlock cosmetic building skins and starting bonuses for future runs
- No stat-inflation prestige — horizontal unlock only, no power creep

---

## 6. Camera and View

- **Projection:** Isometric (orthographic), fixed angle — 45 degrees rotated, ~30 degrees elevation
- **Pan:** WASD or middle-mouse drag, clamped to current floor bounds
- **Zoom:** Scroll wheel, 3 discrete levels (Overview, Normal, Detail)
- **Floor Switch:** UI buttons or Page Up/Page Down; crossfade transition preferred
- **No rotation:** Camera angle is fixed

---

## 7. UI/UX Principles

- **Never hide simulation state.** Every number a player might need to diagnose a problem must be accessible within 2 clicks.
- **Build menu:** Sidebar panel, filterable by archetype. Shows build cost, power draw, and a one-sentence description.
- **Inspection:** Click any building or tile to open an Inspector panel showing stats, HP, power state, connected network, and upgrade options.
- **Alert system:** Non-blocking toast notifications for: imminent overload, building destroyed, hero reached a new floor, Dungeon Heart under attack.
- **Pause-and-plan:** Full pause always available. Build mode functions while paused.
- **Open/Closed indicator:** Always-visible dungeon status toggle in the HUD.

---

## 8. Inspirations

| Game | What We Borrow |
|---|---|
| **Oxygen Not Included** | Power/resource network simulation, grid-based placement, per-tile logic, pause to plan, save anywhere |
| **Dwarf Fortress** | Z-level floor stacks, emergent complexity from simulation, hero entity variety |
| **Factorio** | Resource routing satisfaction, build-menu UX, the joy of a humming efficient machine |
| **Dungeon Keeper** | Dungeon-builder perspective, trapping heroes, adversarial hero AI |

---

## 9. Scope Guardrails (Pre-production)

Explicitly OUT of scope for first playable prototype:

- Multiplayer of any kind
- Dynamic weather or environmental effects
- Voice acting
- More than 5 hero archetypes (expand in Alpha)
- More than 15 building types (expand in Alpha)
- More than 2 biomes (Stone Depths + one secondary; full biome set is Alpha scope)
- Biome secondary effects / environmental hazard tiles (lava, ice) — biomes affect aesthetics and resources only in prototype

---

## 10. Open Questions

| # | Question | Status | Notes |
|---|---|---|---|
| OQ-1 | Is Research Tree meta-progression or per-run? | **Resolved: Meta-progression** | Research persists across runs permanently |
| OQ-2 | Does the dungeon have a pre-built starter layout or does the player build from scratch? | **Resolved: Procedural generation** | New game seeds a floor stack with cave geometry, biomes, and resource nodes. Dungeon Heart chamber pre-carved on Floor 1. Player builds outward from there. See Section 5.6. |
| OQ-3 | Is there a heat/entropy simulation (a la ONI's heat system)? | Deferred | Not in prototype; candidate for Alpha if power alone proves insufficiently complex |
| OQ-4 | How does the player first learn the game? Tutorial, sandbox, or guided first run? | Open — needs sign-off | Recommendation: guided first run with contextual tooltips |
| OQ-5 | What is the maximum number of simultaneous hero entities? | Deferred — revisit at prototype | Determines whether performance optimization is needed; start small and measure |
| OQ-6 | What triggers the end of a run? Is there a lose-only state, or can the player "retire" a dungeon? | Open — needs sign-off | Current design is lose-only (Heart destroyed); retirement option TBD |
| OQ-7 | Which algorithm generates floor cave geometry — cellular automata or BSP? | **Resolved** — cellular automata with a post-pass corridor guarantee | Organic, geological feel; matches biome aesthetic better than structured BSP rooms. |

---

## 11. Developer Handoff — Priority Order

Items the developer should implement in this order for the first playable prototype:

1. **Dungeon generator** — seed-based procedural floor stack; cellular automata cave carving; biome assignment (Stone Depths only for prototype); resource node seeding; guaranteed entry corridor and Dungeon Heart chamber on Floor 1
2. **Tile grid system** — floor as a 2D array of tile data; support placement, removal, and tile type queries; initialize from generated floor data
3. **Building placement** — ghost preview, validity check, placement confirmation, Material deduction
4. **Floor stack** — minimum 2 floors; floor switching via UI; level streaming to hide non-active floors
5. **Hero spawner + pathfinding** — single Scout archetype, A* on tile grid, navigates to Dungeon Heart
6. **Simulation tick manager** — 10 Hz fixed tick via timer; pause/resume; hero movement per tick
7. **Power network** — Generator + Wire + powered building; overload state; power bar UI
8. **Open/Closed dungeon toggle** — hero arrival timer activates when Open; heroes spawn at Floor 1 entry
9. **Combat resolution** — trap fires on tick when hero in range; hero HP depletion; loot/Gold drop
10. **Inspector UI** — click any building to see stats, HP, power state
11. **Lose detection + rating** — Heart destroyed = lose screen with Dungeon Rating calculation
12. **Save/Load** — full simulation state serialization including seed and generated floor data; load resumes exact state

---

*This document is a living spec. Designer sign-off required before any system moves to implementation. All numerical values are design targets — tuning pass occurs after first playable prototype.*
