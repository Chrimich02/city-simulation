import random
from collections import deque

class Agent:
    def __init__(self, agent_id, start_position, initial_energy=100, statistic=None):
        self.id = agent_id
        self.position = start_position
        self.home_position = start_position
        self.energy = initial_energy
        self.known_map = set()  # Θέσεις που έχει ανακαλύψει
        self.known_map.add(start_position)
        self.plan = []  # Κτίρια προς επίσκεψη
        self.gold = 0
        self.energy_pots = 0
        self.discovered_buildings = {}  # Ανακαλυμμένα κτίρια
        self.path = []  # Τρέχον μονοπάτι
        self.state = 'exploring'  # exploring, moving_to_target, returning_home
        self.statistic = statistic
        if statistic:
            statistic.initialize_agent(agent_id)

    def add_to_plan(self, buildings):
        """Προσθήκη κτιρίων στο πλάνο"""
        if isinstance(buildings, list):
            self.plan.extend(buildings)
        else:
            self.plan.append(buildings)

    def move(self, new_position):
        """Κίνηση σε νέα θέση"""
        if self.energy > 0:
            self.position = new_position
            self.energy -= 1
            if self.statistic:
                self.statistic.log_step(self.id)
            return True
        return False

    def collect_energy_pot(self):
        """Συλλογή energy pot"""
        self.energy_pots += 1
        if self.statistic:
            self.statistic.log_resource_collection(self.id, "energy")

    def use_energy_pot(self):
        """Χρήση energy pot"""
        if self.energy_pots > 0:
            self.energy_pots -= 1
            self.energy += 20
            print(f"Agent {self.id} used energy pot. New energy: {self.energy}")
            return True
        return False

    def collect_gold(self, amount):
        """Συλλογή χρυσού"""
        self.gold += amount
        if self.statistic:
            self.statistic.log_resource_collection(self.id, "gold", amount)

    def discover_area(self, positions):
        """Ανακάλυψη νέων περιοχών"""
        self.known_map.update(positions)

    def discover_building(self, building_type, position):
        """Ανακάλυψη κτιρίου"""
        self.discovered_buildings[building_type] = position
        if self.statistic:
            self.statistic.log_building_visit(self.id, building_type)
        print(f"Agent {self.id} discovered building {building_type} at {position}")

    def is_alive(self):
        """Έλεγχος αν ο πράκτορας είναι ζωντανός"""
        return self.energy > 0

    def needs_energy(self):
        """Έλεγχος αν χρειάζεται ενέργεια"""
        return self.energy < 30

    def has_completed_plan(self):
        """Έλεγχος αν ολοκληρώθηκε το πλάνο"""
        return len(self.plan) == 0

    def find_path_to(self, target, city):
        """Εύρεση μονοπατιού με BFS"""
        queue = deque([(self.position, [self.position])])
        visited = {self.position}
        
        while queue:
            current, path = queue.popleft()
            if current == target:
                return path[1:]
            
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                new_x = current[0] + dx
                new_y = current[1] + dy
                new_pos = (new_x, new_y)
                
                if (city.is_valid_position(new_x, new_y) and 
                    new_pos not in visited and 
                    city.grid[new_x][new_y] != '*'):
                    visited.add(new_pos)
                    new_path = path + [new_pos]
                    queue.append((new_pos, new_path))
        return None

    def decide_action(self, city, agents):
        """Απόφαση επόμενης ενέργειας"""
        if not self.is_alive():
            return None

        # Έλεγχος για χαμηλή ενέργεια
        if self.needs_energy():
            if self.energy_pots > 0:
                print(f"Agent {self.id} using energy pot")
                self.use_energy_pot()
                return None
            
            # Αναζήτηση κοντινού energy pot
            for pos in city.energy_pots:
                if pos in self.known_map:
                    path = self.find_path_to(pos, city)
                    if path:
                        print(f"Agent {self.id} moving to energy pot")
                        return path[0]

        # Έλεγχος για αλληλεπίδραση με άλλους πράκτορες
        for other_agent in agents:
            if other_agent != self and self.can_interact_with(other_agent):
                if len(other_agent.known_map) > len(self.known_map):
                    self.share_knowledge(other_agent)
                    print(f"Agent {self.id} shared knowledge with Agent {other_agent.id}")

        # Ακολουθία πλάνου
        if self.plan:
            target_building = self.plan[0]
            if target_building in self.discovered_buildings:
                target_pos = self.discovered_buildings[target_building]
                if self.position == target_pos:
                    print(f"Agent {self.id} reached building {target_building}")
                    self.plan.pop(0)
                else:
                    path = self.find_path_to(target_pos, city)
                    if path:
                        return path[0]

        # Εξερεύνηση
        unexplored_moves = []
        possible_moves = []
        
        for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            new_x = self.position[0] + dx
            new_y = self.position[1] + dy
            new_pos = (new_x, new_y)
            
            if city.is_valid_position(new_x, new_y) and city.grid[new_x][new_y] != '*':
                if new_pos not in self.known_map:
                    unexplored_moves.append(new_pos)
                possible_moves.append(new_pos)

        if unexplored_moves:
            return random.choice(unexplored_moves)
        elif possible_moves:
            return random.choice(possible_moves)
            
        return None

    def share_knowledge(self, other_agent, map_price=20):
        """Ανταλλαγή γνώσης με άλλο πράκτορα"""
        if self.gold >= map_price:
            self.gold -= map_price
            other_agent.gold += map_price
            self.known_map.update(other_agent.known_map)
            self.discovered_buildings.update(other_agent.discovered_buildings)
            if self.statistic:
                self.statistic.log_knowledge_exchange(self.id)
            return True
        return False

    def can_interact_with(self, other_agent):
        """Έλεγχος αν μπορεί να αλληλεπιδράσει με άλλο πράκτορα"""
        dx = abs(self.position[0] - other_agent.position[0])
        dy = abs(self.position[1] - other_agent.position[1])
        return dx + dy == 1