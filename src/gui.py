# gui.py

import pygame
import sys

class GUI:
    COLORS = {
        'white': (255, 255, 255),
        'black': (0, 0, 0),
        'gray': (128, 128, 128),
        'red': (255, 0, 0),
        'green': (0, 255, 0),
        'blue': (0, 0, 255),
        'yellow': (255, 255, 0),
        'fog': (200, 200, 200),
        'dim_blue': (100, 100, 255)
    }
    
    def __init__(self, city, cell_size=40):
        pygame.init()
        self.city = city
        self.cell_size = cell_size
        
        # Υπολογισμός μεγέθους παραθύρου
        self.width = city.m * cell_size
        self.height = city.n * cell_size
        
        # Προσθήκη επιπλέον χώρου για το UI panel
        self.ui_panel_height = 100
        
        # Δημιουργία παραθύρου
        self.screen = pygame.display.set_mode((self.width, self.height + self.ui_panel_height))
        pygame.display.set_caption("City Simulation")
        
        # Επιλεγμένος πράκτορας
        self.selected_agent = None
        
        # Κουμπιά ελέγχου με μεγαλύτερο μέγεθος
        button_width = 120
        button_height = 40
        gap = 20
        start_x = 10
        
        self.buttons = {
            'start': pygame.Rect(start_x, self.height + 10, button_width, button_height),
            'pause': pygame.Rect(start_x + button_width + gap, self.height + 10, button_width, button_height),
            'step': pygame.Rect(start_x + (button_width + gap) * 2, self.height + 10, button_width, button_height),
            'reset': pygame.Rect(start_x + (button_width + gap) * 3, self.height + 10, button_width, button_height)
        }

    def draw_cell(self, x, y, color, char=None):
        rect = pygame.Rect(y * self.cell_size, x * self.cell_size, 
                         self.cell_size, self.cell_size)
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, self.COLORS['black'], rect, 1)
        
        if char:
            font = pygame.font.Font(None, self.cell_size - 10)
            text = font.render(char, True, self.COLORS['black'])
            text_rect = text.get_rect(center=rect.center)
            self.screen.blit(text, text_rect)
            
    def draw_button(self, text, rect, active=True):
        shadow_rect = rect.copy()
        shadow_rect.y += 2
        pygame.draw.rect(self.screen, (100, 100, 100), shadow_rect)
        
        color = (200, 200, 200) if active else (150, 150, 150)
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, self.COLORS['black'], rect, 2)
        
        mouse_pos = pygame.mouse.get_pos()
        if rect.collidepoint(mouse_pos):
            pygame.draw.rect(self.screen, (180, 180, 180), rect)
        
        font = pygame.font.Font(None, 30)
        text_surface = font.render(text, True, self.COLORS['black'])
        text_rect = text_surface.get_rect(center=rect.center)
        self.screen.blit(text_surface, text_rect)

    def draw_resource(self, x, y, char, color):
        center_x = y * self.cell_size + self.cell_size // 2
        center_y = x * self.cell_size + self.cell_size // 2
        radius = self.cell_size // 4
        
        pygame.draw.circle(self.screen, color, (center_x, center_y), radius)
        font = pygame.font.Font(None, self.cell_size - 15)
        text = font.render(char, True, self.COLORS['black'])
        text_rect = text.get_rect(center=(center_x, center_y))
        self.screen.blit(text, text_rect)

    def draw(self, agents):
        self.screen.fill(self.COLORS['white'])
        
        known_positions = set()
        if self.selected_agent:
            known_positions = self.selected_agent.known_map
        
        # Σχεδίαση του grid και των κτιρίων
        for i in range(self.city.n):
            for j in range(self.city.m):
                pos = (i, j)
                char = self.city.grid[i][j]
                
                if self.selected_agent and pos not in known_positions:
                    self.draw_cell(i, j, self.COLORS['fog'])
                    continue
                
                if char == '*':
                    self.draw_cell(i, j, self.COLORS['gray'], char)
                elif char.isalpha():
                    if self.selected_agent and char in self.selected_agent.discovered_buildings:
                        self.draw_cell(i, j, self.COLORS['dim_blue'], char)
                    else:
                        self.draw_cell(i, j, self.COLORS['blue'], char)
                elif char.isdigit():
                    self.draw_cell(i, j, self.COLORS['green'], char)
                else:
                    self.draw_cell(i, j, self.COLORS['white'])
                
                if not self.selected_agent or pos in known_positions:
                    if pos in self.city.energy_pots:
                        self.draw_resource(i, j, 'E', self.COLORS['blue'])
                    elif pos in self.city.gold_pots:
                        self.draw_resource(i, j, 'G', self.COLORS['yellow'])
        
        # Σχεδίαση των πρακτόρων
        for agent in agents:
            x, y = agent.position
            color = self.COLORS['red'] if agent == self.selected_agent else self.COLORS['yellow']
            self.draw_cell(x, y, color, str(agent.id))
        
        # Σχεδίαση των κουμπιών
        for text, rect in self.buttons.items():
            self.draw_button(text, rect)
            
        # Πληροφορίες επιλεγμένου πράκτορα
        if self.selected_agent:
            font = pygame.font.Font(None, 24)
            y_pos = self.height + 60
            
            info_lines = [
                f"Agent {self.selected_agent.id} - Energy: {self.selected_agent.energy}",
                f"Gold: {self.selected_agent.gold} - Energy Pots: {self.selected_agent.energy_pots}",
                f"State: {self.selected_agent.state}"
            ]
            
            if self.selected_agent.plan:
                info_lines.append(f"Plan: {' -> '.join(self.selected_agent.plan)}")
            
            for line in info_lines:
                text = font.render(line, True, self.COLORS['black'])
                self.screen.blit(text, (10, y_pos))
                y_pos += 20
            
        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                # Έλεγχος για κλικ σε κουμπιά
                for button_name, button_rect in self.buttons.items():
                    if button_rect.collidepoint(mouse_pos):
                        print(f"Button clicked: {button_name}")
                        return button_name
                        
                # Έλεγχος για κλικ στο grid
                if mouse_pos[1] < self.height:
                    grid_x = mouse_pos[1] // self.cell_size
                    grid_y = mouse_pos[0] // self.cell_size
                    return ('grid_click', (grid_x, grid_y))
                    
            elif event.type == pygame.KEYDOWN:
                if event.unicode.isdigit():
                    return ('select_agent', int(event.unicode))
                    
        return True
        
    def quit(self):
        pygame.quit()