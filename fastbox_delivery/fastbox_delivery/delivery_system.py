"""
FastBox Delivery System Simulator
Nexgensis Technologies - Python Assignment 2026

Author: Sanjana
Description:
    Simulates one day of delivery operations for FastBox logistics company.
    Reads warehouse/agent/package data from a JSON file, assigns packages
    to the nearest agent, simulates deliveries, and generates a report.

Assumptions made (documented as required):
    1. "Nearest agent" = agent closest to the WAREHOUSE (not the destination).
    2. Each agent picks up ALL their assigned packages from the warehouse in
       one trip, then delivers them one by one in the order assigned.
    3. Distance = Euclidean distance (straight-line).
    4. Agent route: start_pos -> warehouse -> dest1 -> dest2 -> ...
    5. Efficiency = total_distance / packages_delivered (lower is better).
    6. best_agent = agent with lowest efficiency score (most efficient).
    7. Tie-breaking for nearest agent: agent with lower ID (alphabetical) wins.
    8. Input JSON supports both formats:
       - dict format: {"W1": [x, y], ...}
       - list format: [{"id": "W1", "location": [x, y]}, ...]
       - package key can be "warehouse" or "warehouse_id"
"""

import json
import math
import csv
import random
import os
import sys


# ─────────────────────────────────────────────
# Utility: Euclidean Distance
# ─────────────────────────────────────────────
def euclidean(p1, p2):
    """Calculate straight-line distance between two [x, y] points."""
    return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)


# ─────────────────────────────────────────────
# Step 1: Parse JSON input (handles both formats)
# ─────────────────────────────────────────────
def parse_input(data):
    """
    Parse input JSON into normalized dicts.
    Supports:
      - warehouses as dict {"W1": [x,y]} or list [{"id":"W1","location":[x,y]}]
      - agents same as above
      - packages with "warehouse" or "warehouse_id" key
    Returns:
      warehouses: {"W1": [x, y], ...}
      agents:     {"A1": [x, y], ...}
      packages:   [{"id": "P1", "warehouse": "W1", "destination": [x, y]}, ...]
    """
    # Parse warehouses
    raw_w = data["warehouses"]
    if isinstance(raw_w, dict):
        warehouses = {k: v for k, v in raw_w.items()}
    else:
        warehouses = {w["id"]: w["location"] for w in raw_w}

    # Parse agents
    raw_a = data["agents"]
    if isinstance(raw_a, dict):
        agents = {k: v for k, v in raw_a.items()}
    else:
        agents = {a["id"]: a["location"] for a in raw_a}

    # Parse packages — normalize warehouse key
    packages = []
    for p in data["packages"]:
        warehouse_key = p.get("warehouse") or p.get("warehouse_id")
        packages.append({
            "id": p["id"],
            "warehouse": warehouse_key,
            "destination": p["destination"]
        })

    return warehouses, agents, packages


# ─────────────────────────────────────────────
# Step 2: Assign packages to nearest agent
# ─────────────────────────────────────────────
def assign_packages(warehouses, agents, packages):
    """
    For each package, find the agent nearest to the package's warehouse.
    Assumption: tie-breaking by agent ID (alphabetical order).
    Returns: dict {agent_id: [package, ...]}
    """
    assignments = {agent_id: [] for agent_id in agents}

    for package in packages:
        warehouse_loc = warehouses[package["warehouse"]]

        # Find nearest agent to this warehouse
        nearest_agent = None
        min_dist = float("inf")

        for agent_id in sorted(agents.keys()):  # sorted for tie-breaking
            dist = euclidean(agents[agent_id], warehouse_loc)
            if dist < min_dist:
                min_dist = dist
                nearest_agent = agent_id

        assignments[nearest_agent].append(package)

    return assignments


# ─────────────────────────────────────────────
# Step 3: Simulate delivery & compute distances
# ─────────────────────────────────────────────
def simulate_deliveries(warehouses, agents, assignments, use_random_delays=False):
    """
    Simulate each agent's route:
      agent_start -> warehouse -> destination1 -> destination2 -> ...
    Assumption: agent visits warehouse once, then delivers all packages.
    Returns: dict {agent_id: {"packages_delivered": int, "total_distance": float, "efficiency": float}}
    """
    results = {}

    for agent_id, pkgs in assignments.items():
        agent_start = agents[agent_id]
        total_dist = 0.0
        current_pos = agent_start

        # Group packages by warehouse to minimize warehouse trips
        warehouse_groups = {}
        for pkg in pkgs:
            wh = pkg["warehouse"]
            warehouse_groups.setdefault(wh, []).append(pkg)

        for warehouse_id, group in warehouse_groups.items():
            warehouse_loc = warehouses[warehouse_id]

            # Travel from current position to warehouse
            total_dist += euclidean(current_pos, warehouse_loc)
            current_pos = warehouse_loc

            # Deliver each package from this warehouse
            for pkg in group:
                dest = pkg["destination"]

                # Bonus: random delivery delay (simulated as extra 0-5 distance units)
                if use_random_delays:
                    delay = random.uniform(0, 5)
                    total_dist += delay

                total_dist += euclidean(current_pos, dest)
                current_pos = dest

        pkg_count = len(pkgs)
        efficiency = round(total_dist / pkg_count, 2) if pkg_count > 0 else 0.0

        results[agent_id] = {
            "packages_delivered": pkg_count,
            "total_distance": round(total_dist, 2),
            "efficiency": efficiency
        }

    return results


# ─────────────────────────────────────────────
# Step 4: Find best agent (lowest efficiency = most efficient)
# ─────────────────────────────────────────────
def find_best_agent(results):
    """
    Best agent = lowest efficiency score (distance per package).
    Assumption: agents with 0 packages are excluded from ranking.
    Tie-breaking: alphabetical agent ID.
    """
    eligible = {aid: r for aid, r in results.items() if r["packages_delivered"] > 0}
    if not eligible:
        return None
    return min(sorted(eligible.keys()), key=lambda a: eligible[a]["efficiency"])


# ─────────────────────────────────────────────
# Bonus: ASCII Route Visualization
# ─────────────────────────────────────────────
def ascii_visualization(warehouses, agents, assignments):
    """
    Print a simple ASCII grid showing warehouse (W), agent (A), and destination (D) positions.
    Grid is scaled to 40x20 characters.
    """
    GRID_W, GRID_H = 60, 25

    # Find coordinate bounds
    all_points = list(warehouses.values()) + list(agents.values())
    for pkgs in assignments.values():
        for p in pkgs:
            all_points.append(p["destination"])

    max_x = max(p[0] for p in all_points) or 1
    max_y = max(p[1] for p in all_points) or 1

    grid = [["." for _ in range(GRID_W)] for _ in range(GRID_H)]

    def place(x, y, char):
        gx = int((x / max_x) * (GRID_W - 1))
        gy = GRID_H - 1 - int((y / max_y) * (GRID_H - 1))
        gx = max(0, min(GRID_W - 1, gx))
        gy = max(0, min(GRID_H - 1, gy))
        grid[gy][gx] = char

    for wid, loc in warehouses.items():
        place(loc[0], loc[1], "W")
    for aid, loc in agents.items():
        place(loc[0], loc[1], "A")
    for pkgs in assignments.values():
        for p in pkgs:
            place(p["destination"][0], p["destination"][1], "D")

    print("\n=== ASCII Route Map ===")
    print("  W=Warehouse  A=Agent  D=Destination\n")
    for row in grid:
        print("  " + "".join(row))
    print()


# ─────────────────────────────────────────────
# Bonus: Dynamic Agent Joining Mid-Day
# ─────────────────────────────────────────────
def add_new_agent(agents, assignments, warehouses, new_agent_id, new_agent_location, undelivered_packages):
    """
    Add a new agent mid-day and reassign any undelivered packages to them if they are closer.
    Assumption: new agent takes over packages only if they are closer to the warehouse.
    """
    agents[new_agent_id] = new_agent_location
    assignments[new_agent_id] = []

    reassigned = []
    for pkg in undelivered_packages:
        warehouse_loc = warehouses[pkg["warehouse"]]
        new_dist = euclidean(new_agent_location, warehouse_loc)

        # Find current assigned agent
        current_agent = None
        for aid, pkgs in assignments.items():
            if aid == new_agent_id:
                continue
            if pkg in pkgs:
                current_agent = aid
                break

        if current_agent:
            current_dist = euclidean(agents[current_agent], warehouse_loc)
            if new_dist < current_dist:
                assignments[current_agent].remove(pkg)
                assignments[new_agent_id].append(pkg)
                reassigned.append(pkg["id"])

    if reassigned:
        print(f"  New agent {new_agent_id} took over packages: {reassigned}")
    return agents, assignments


# ─────────────────────────────────────────────
# Bonus: Export top performer to CSV
# ─────────────────────────────────────────────
def export_to_csv(results, best_agent, filename="top_performer.csv"):
    """Export the best agent's stats to a CSV file."""
    with open(filename, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["agent_id", "packages_delivered", "total_distance", "efficiency"])
        r = results[best_agent]
        writer.writerow([best_agent, r["packages_delivered"], r["total_distance"], r["efficiency"]])
    print(f"  Top performer exported to {filename}")


# ─────────────────────────────────────────────
# Main Simulation Runner
# ─────────────────────────────────────────────
def run_simulation(input_file="data.json", output_file="report.json",
                   use_random_delays=False, show_ascii=False,
                   new_agent=None, export_csv=False):
    """
    Full pipeline:
      1. Load JSON
      2. Parse input
      3. Assign packages
      4. Simulate deliveries
      5. Generate report
      6. Save report.json
    """
    print(f"\n{'='*50}")
    print("  FastBox Delivery System Simulator")
    print(f"{'='*50}")

    # Load input
    if not os.path.exists(input_file):
        print(f"[ERROR] Input file '{input_file}' not found.")
        sys.exit(1)

    with open(input_file, "r") as f:
        data = json.load(f)

    # Parse
    warehouses, agents, packages = parse_input(data)
    print(f"\n  Warehouses : {len(warehouses)}")
    print(f"  Agents     : {len(agents)}")
    print(f"  Packages   : {len(packages)}")

    # Assign packages to agents
    assignments = assign_packages(warehouses, agents, packages)

    # Bonus: new agent joining mid-day
    if new_agent:
        new_id, new_loc = new_agent
        print(f"\n  [Bonus] New agent {new_id} joined at {new_loc}")
        agents, assignments = add_new_agent(
            agents, assignments, warehouses, new_id, new_loc, packages
        )

    # Show assignment summary
    print("\n  Package Assignments:")
    for aid, pkgs in assignments.items():
        pkg_ids = [p["id"] for p in pkgs]
        print(f"    {aid} -> {pkg_ids if pkg_ids else 'No packages'}")

    # Bonus: ASCII visualization
    if show_ascii:
        ascii_visualization(warehouses, agents, assignments)

    # Simulate
    results = simulate_deliveries(warehouses, agents, assignments, use_random_delays)

    # Find best agent
    best_agent = find_best_agent(results)
    results["best_agent"] = best_agent

    # Print report
    print("\n  Delivery Report:")
    for aid, r in results.items():
        if aid == "best_agent":
            continue
        print(f"    {aid}: delivered={r['packages_delivered']}, "
              f"distance={r['total_distance']}, efficiency={r['efficiency']}")
    print(f"\n  Best Agent: {best_agent}")

    # Save report.json
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\n  Report saved to '{output_file}'")

    # Bonus: export CSV
    if export_csv and best_agent:
        export_to_csv(results, best_agent)

    print(f"{'='*50}\n")
    return results


# ─────────────────────────────────────────────
# Entry Point
# ─────────────────────────────────────────────
if __name__ == "__main__":
    # Run with base case
    run_simulation(
        input_file="data.json",
        output_file="report.json",
        use_random_delays=False,   # Bonus: set True for random delays
        show_ascii=True,           # Bonus: ASCII visualization
        new_agent=None,            # Bonus: ("A4", [50, 50]) to add new agent
        export_csv=True            # Bonus: export top performer to CSV
    )
