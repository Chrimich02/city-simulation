# main.py

from src.city import City
from src.agent import Agent
from src.gui import GUI
from src.statistic import Statistic
import time

def main():
   # Αρχικοποίηση
   stats = Statistic()
   city = City(10, 10, num_energy_pots=5, num_gold_pots=5)
   
   if not city.load_map_from_file('data/map.txt'):
       print("Failed to load map!")
       return

   # Φόρτωση πλάνων
   plans = city.load_plans_from_file('data/plans.txt')
   if not plans:
       print("Failed to load plans!")
       return

   # Δημιουργία πρακτόρων με τα πλάνα τους
   agents = []
   for agent_id, plan in plans.items():
       if agent_id in city.buildings:
           agent = Agent(agent_id, city.buildings[agent_id], statistic=stats)
           agent.add_to_plan(plan)
           print(f"Created Agent {agent_id} with plan: {plan}")
           agents.append(agent)

   # Δημιουργία GUI
   gui = GUI(city)
   
   # Έναρξη καταγραφής
   stats.start_simulation()

   # Κατάσταση προσομοίωσης
   running = True
   paused = True
   simulation_complete = False
   
   # Κύριος βρόχος
   while running:
       event = gui.handle_events()
       
       if event == False:
           running = False
       elif event == 'start':
           print("Starting simulation")
           paused = False
       elif event == 'pause':
           print("Pausing simulation")
           paused = True
       elif event == 'step':
           paused = False
           time.sleep(0.5)
           paused = True
       elif event == 'reset':
           # Επαναφορά πρακτόρων και προσομοίωσης
           agents.clear()
           for agent_id, plan in plans.items():
               if agent_id in city.buildings:
                   agent = Agent(agent_id, city.buildings[agent_id], statistic=stats)
                   agent.add_to_plan(plan)
                   agents.append(agent)
           paused = True
           simulation_complete = False
           city.reset_resources()
           gui.selected_agent = None
       elif isinstance(event, tuple) and event[0] == 'select_agent':
           agent_id = event[1]
           for agent in agents:
               if agent.id == agent_id:
                   gui.selected_agent = agent
                   print(f"Selected Agent {agent_id}")
                   print(f"Current plan: {agent.plan}")
                   print(f"Energy: {agent.energy}")
                   print(f"Gold: {agent.gold}")
                   print(f"Energy Pots: {agent.energy_pots}")
                   break

       # Ενημέρωση πρακτόρων αν δεν έχει ολοκληρωθεί η προσομοίωση
       if not paused and not simulation_complete:
           for agent in agents:
               if not agent.is_alive():
                   continue

               next_pos = agent.decide_action(city, agents)
               if next_pos:
                   # Έλεγχος για πόρους
                   if next_pos in city.energy_pots:
                       agent.collect_energy_pot()
                       city.remove_resource(next_pos)
                       print(f"Agent {agent.id} collected energy pot")
                   elif next_pos in city.gold_pots:
                       gold_value = city.gold_pots[next_pos]
                       agent.collect_gold(gold_value)
                       city.remove_resource(next_pos)
                       print(f"Agent {agent.id} collected {gold_value} gold")

                   # Κίνηση του πράκτορα
                   agent.move(next_pos)
                   agent.discover_area([next_pos])
                   
                   # Έλεγχος για κτίρια
                   if city.grid[next_pos[0]][next_pos[1]].isalpha():
                       agent.discover_building(city.grid[next_pos[0]][next_pos[1]], next_pos)

               # Έλεγχος για ολοκλήρωση αποστολής
               if agent.has_completed_plan() and agent.position == agent.home_position and agent.energy > 0:
                   print(f"Agent {agent.id} completed mission and returned home!")
                   simulation_complete = True
                   paused = True
                   break

       # Ανανέωση οθόνης
       gui.draw(agents)
       time.sleep(0.1)

   # Τερματισμός και αποθήκευση στατιστικών
   stats.end_simulation()
   stats.save_to_file('data/simulation_stats.json')
   
   gui.quit()

if __name__ == "__main__":
   main()