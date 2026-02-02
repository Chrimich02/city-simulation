import numpy as np
import random

class City:
    def __init__(self, n, m, num_energy_pots=5, num_gold_pots=5):
        self.n = n
        self.m = m
        self.grid = np.full((n, m), ' ', dtype=str)
        self.buildings = {}  # Dictionary to store building positions
        self.roads = set()  # Set to store road positions
        self.energy_pots = {}  # {(x,y): value}
        self.gold_pots = {}  # {(x,y): value}
        self.num_energy_pots = num_energy_pots
        self.num_gold_pots = num_gold_pots
        self.initial_energy_value = 20
        self.initial_gold_values = [10, 20, 30, 40, 50]  # Random gold values

    def load_map_from_file(self, filename):
        """Load map from text file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                lines = [line.strip('\n') for line in f.readlines()]
            
            height = len(lines)
            width = max(len(line) for line in lines)
            
            if height > self.n or width > self.m:
                print(f"Warning: Map dimensions ({height}x{width}) exceed grid dimensions ({self.n}x{self.m})")
                return False
            
            # Reset grid and collections
            self.grid = np.full((self.n, self.m), ' ', dtype=str)
            self.buildings.clear()
            self.roads.clear()
            
            # Load map content
            for i, line in enumerate(lines):
                for j, char in enumerate(line):
                    self.grid[i][j] = char
                    
                    if char.isalpha() and char != ' ':  # Important buildings
                        self.buildings[char] = (i, j)
                    elif char.isdigit():  # Agent houses
                        self.buildings[int(char)] = (i, j)
                    elif char == '*':  # Unimportant buildings
                        if '*' not in self.buildings:
                            self.buildings['*'] = []
                        self.buildings['*'].append((i, j))
                    elif char == ' ':  # Roads
                        self.roads.add((i, j))
            
            # Place resources
            self.place_resources()
            return True
            
        except Exception as e:
            print(f"Error loading map: {e}")
            return False

    def load_plans_from_file(self, filename):
        """Load agent plans from file"""
        plans = {}
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) >= 4 and parts[0] == 'BEGINPLAN' and parts[-1] == 'ENDPLAN':
                        agent_id = int(parts[1])
                        building_plan = parts[2:-1]
                        plans[agent_id] = building_plan
            return plans
        except Exception as e:
            print(f"Error loading plans: {e}")
            return {}

    def place_resources(self):
        """Place energy and gold pots randomly on roads"""
        self.energy_pots.clear()
        self.gold_pots.clear()
        
        available_positions = list(self.roads)
        if not available_positions:
            return

        # Place energy pots
        for _ in range(self.num_energy_pots):
            if not available_positions:
                break
            pos = random.choice(available_positions)
            available_positions.remove(pos)
            self.energy_pots[pos] = self.initial_energy_value

        # Place gold pots
        for _ in range(self.num_gold_pots):
            if not available_positions:
                break
            pos = random.choice(available_positions)
            available_positions.remove(pos)
            self.gold_pots[pos] = random.choice(self.initial_gold_values)

    def reset_resources(self):
        """Reset and replace all resources"""
        self.place_resources()

    def remove_resource(self, position):
        """Remove and return resource from position"""
        if position in self.energy_pots:
            value = self.energy_pots.pop(position)
            return ('energy', value)
        elif position in self.gold_pots:
            value = self.gold_pots.pop(position)
            return ('gold', value)
        return None

    def get_resource_at_position(self, position):
        """Get type of resource at position"""
        if position in self.energy_pots:
            return 'energy'
        elif position in self.gold_pots:
            return 'gold'
        return None

    def is_valid_position(self, x, y):
        """Check if position is within grid bounds"""
        return 0 <= x < self.n and 0 <= y < self.m

    def get_neighbors(self, x, y):
        """Get valid neighboring positions"""
        neighbors = []
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            new_x, new_y = x + dx, y + dy
            if self.is_valid_position(new_x, new_y):
                neighbors.append((new_x, new_y))
        return neighbors