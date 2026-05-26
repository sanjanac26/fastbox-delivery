# FastBox Delivery System Simulator
**Nexgensis Technologies – Python Assignment 2026**

## Overview
Simulates one day of delivery operations for FastBox logistics. Reads warehouse, agent, and package data from a JSON file, assigns packages to nearest agents, simulates deliveries, and generates a performance report.

## How to Run
```bash
python3 delivery_system.py
```
Make sure `data.json` is in the same directory.

## Input Format
Supports both dict and list formats for warehouses/agents. Package key can be `"warehouse"` or `"warehouse_id"`.

## Output
- `report.json` — delivery report with packages delivered, total distance, efficiency per agent, and best agent
- `top_performer.csv` — CSV export of best agent (bonus)

## Logic & Assumptions

| Decision | Assumption Made |
|---|---|
| Nearest agent | Distance from **agent to warehouse** (not destination) |
| Agent route | agent_start → warehouse → dest1 → dest2 → ... |
| Distance | Euclidean (straight-line) |
| Efficiency | total_distance / packages_delivered (lower = better) |
| Best agent | Lowest efficiency score; tie-break by agent ID alphabetically |
| Agents with 0 packages | Excluded from best agent ranking |
| Multi-warehouse agents | Agent visits each warehouse once, delivers all packages from it before moving on |

## Bonus Features Implemented
- **Random Delivery Delays** — set `use_random_delays=True` in `run_simulation()`
- **ASCII Route Visualization** — set `show_ascii=True`
- **Dynamic Agent Joining** — pass `new_agent=("A4", [x, y])` to add agent mid-day
- **Export to CSV** — set `export_csv=True`

## File Structure
```
fastbox_delivery/
├── delivery_system.py   # Main simulation code
├── data.json            # Input data
├── report.json          # Generated report (output)
├── top_performer.csv    # CSV export (bonus output)
└── README.md            # This file
```
