# statistic.py

from datetime import datetime
import json

class Statistic:
   def __init__(self):
       self.start_time = None
       self.end_time = None
       self.agent_stats = {}

   def start_simulation(self):
       """Καταγραφή χρόνου έναρξης"""
       self.start_time = datetime.now()
       
   def end_simulation(self):
       """Καταγραφή χρόνου τερματισμού"""
       self.end_time = datetime.now()
       
   def initialize_agent(self, agent_id):
       """Αρχικοποίηση στατιστικών για νέο πράκτορα"""
       self.agent_stats[agent_id] = {
           "steps": 0,
           "knowledge_exchanges": 0,
           "energy_pots_collected": 0,
           "gold_collected": 0,
           "buildings_visited": []
       }
       
   def log_step(self, agent_id):
       """Καταγραφή βήματος πράκτορα"""
       if agent_id in self.agent_stats:
           self.agent_stats[agent_id]["steps"] += 1
           
   def log_knowledge_exchange(self, agent_id):
       """Καταγραφή ανταλλαγής γνώσης"""
       if agent_id in self.agent_stats:
           self.agent_stats[agent_id]["knowledge_exchanges"] += 1
           
   def log_resource_collection(self, agent_id, resource_type, amount=1):
       """Καταγραφή συλλογής πόρων"""
       if agent_id in self.agent_stats:
           if resource_type == "energy":
               self.agent_stats[agent_id]["energy_pots_collected"] += amount
           elif resource_type == "gold":
               self.agent_stats[agent_id]["gold_collected"] += amount
               
   def log_building_visit(self, agent_id, building):
       """Καταγραφή επίσκεψης σε κτίριο"""
       if agent_id in self.agent_stats:
           self.agent_stats[agent_id]["buildings_visited"].append(building)
           
   def save_to_file(self, filename):
       """Αποθήκευση στατιστικών σε αρχείο"""
       if not self.end_time:
           self.end_simulation()
           
       duration = (self.end_time - self.start_time).total_seconds()
       
       stats = {
           "simulation_time": duration,
           "start_time": self.start_time.strftime("%Y-%m-%d %H:%M:%S"),
           "end_time": self.end_time.strftime("%Y-%m-%d %H:%M:%S"),
           "agents": self.agent_stats
       }
       
       try:
           with open(filename, 'w', encoding='utf-8') as f:
               json.dump(stats, f, indent=4)
           return True
       except Exception as e:
           print(f"Error saving statistic: {e}")
           return False