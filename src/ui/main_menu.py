import pygame
import sys

class MainMenu:
    def __init__(self, screen, config, database, start_new_game_callback, load_game_callback, quit_callback):
        self.screen = screen
        self.config = config
        self.database = database
        self.start_new_game_callback = start_new_game_callback
        self.load_game_callback = load_game_callback
        self.quit_callback = quit_callback
        
        self.menu_state = "main"
        self.selected_difficulty = "Normal"
        self.save_name = ""
        self.selected_save_index = 0
        self.saves_list = []
        self.buttons = {}
        self.animation_frame = 0
        self.snowflakes = []
        self._init_snowflakes()
        
        self._init_fonts()
    
    def _init_fonts(self):
        try:
            self.font_title = pygame.font.Font(None, 64)
            self.font_subtitle = pygame.font.Font(None, 32)
            self.font_button = pygame.font.Font(None, 36)
            self.font_medium = pygame.font.Font(None, 28)
            self.font_small = pygame.font.Font(None, 24)
            self.font_tiny = pygame.font.Font(None, 16)
        except:
            self.font_title = pygame.font.Font(None, 64)
            self.font_subtitle = pygame.font.Font(None, 32)
            self.font_button = pygame.font.Font(None, 36)
            self.font_medium = pygame.font.Font(None, 28)
            self.font_small = pygame.font.Font(None, 24)
            self.font_tiny = pygame.font.Font(None, 16)
    
    def _init_snowflakes(self):
        import random
        for _ in range(50):
            self.snowflakes.append({
                "x": random.randint(0, self.config.SCREEN_WIDTH),
                "y": random.randint(0, self.config.SCREEN_HEIGHT),
                "speed": random.uniform(0.5, 2.0),
                "size": random.randint(2, 4)
            })
    
    def update(self, delta_time):
        self.animation_frame += delta_time
        
        import random
        for snowflake in self.snowflakes:
            snowflake["y"] += snowflake["speed"]
            snowflake["x"] += random.uniform(-0.5, 0.5)
            
            if snowflake["y"] > self.config.SCREEN_HEIGHT:
                snowflake["y"] = 0
                snowflake["x"] = random.randint(0, self.config.SCREEN_WIDTH)
    
    def render(self):
        self._render_background()
        self._render_snowflakes()
        
        if self.menu_state == "main":
            self._render_main_menu()
        elif self.menu_state == "new_game":
            self._render_new_game_menu()
        elif self.menu_state == "load_game":
            self._render_load_game_menu()
    
    def process_events(self, event):
        if event.type == pygame.QUIT:
            self.quit_callback()
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = pygame.mouse.get_pos()
            
            if self.menu_state == "main":
                self._handle_main_menu_click(mouse_pos)
            elif self.menu_state == "new_game":
                self._handle_new_game_click(mouse_pos)
            elif self.menu_state == "load_game":
                self._handle_load_game_click(mouse_pos)
        
        elif event.type == pygame.KEYDOWN:
            if self.menu_state == "new_game":
                if event.key == pygame.K_BACKSPACE:
                    self.save_name = self.save_name[:-1]
                elif event.key == pygame.K_RETURN:
                    self._start_new_game()
                else:
                    if len(self.save_name) < 20 and event.unicode.isprintable():
                        self.save_name += event.unicode
    
    def _render_background(self):
        gradient = pygame.Surface((self.config.SCREEN_WIDTH, self.config.SCREEN_HEIGHT))
        
        for y in range(self.config.SCREEN_HEIGHT):
            ratio = y / self.config.SCREEN_HEIGHT
            r = int(25 + ratio * 50)
            g = int(25 + ratio * 50)
            b = int(112 + ratio * 50)
            pygame.draw.line(gradient, (r, g, b), (0, y), (self.config.SCREEN_WIDTH, y))
        
        self.screen.blit(gradient, (0, 0))
    
    def _render_snowflakes(self):
        for snowflake in self.snowflakes:
            pygame.draw.circle(
                self.screen, 
                self.config.WHITE, 
                (int(snowflake["x"]), int(snowflake["y"])), 
                snowflake["size"]
            )
    
    def _render_main_menu(self):
        title_text = self.font_title.render("Winter Survival", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        subtitle_text = self.font_subtitle.render("Survive the harsh winter", True, self.config.LIGHT_GRAY)
        subtitle_rect = subtitle_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 200))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        buttons = [
            ("New Game", 350, "new_game"),
            ("Load Game", 420, "load_game"),
            ("Quit", 490, "quit")
        ]
        
        mouse_pos = pygame.mouse.get_pos()
        
        for text, y, action in buttons:
            button_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, y, 300, 50)
            is_hovered = button_rect.collidepoint(mouse_pos)
            
            if is_hovered:
                pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, button_rect)
            else:
                pygame.draw.rect(self.screen, self.config.DARK_GRAY, button_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, button_rect, 2)
            
            text_surface = self.font_button.render(text, True, self.config.WHITE)
            text_rect = text_surface.get_rect(center=button_rect.center)
            self.screen.blit(text_surface, text_rect)
            
            self.buttons[action] = button_rect
    
    def _render_new_game_menu(self):
        title_text = self.font_title.render("New Game", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        label_text = self.font_medium.render("Save Name:", True, self.config.WHITE)
        label_rect = label_text.get_rect(center=(self.config.SCREEN_WIDTH // 2 - 100, 200))
        self.screen.blit(label_text, label_rect)
        
        input_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2, 180, 300, 40)
        pygame.draw.rect(self.screen, self.config.DARK_GRAY, input_rect)
        pygame.draw.rect(self.screen, self.config.WHITE, input_rect, 2)
        
        display_name = self.save_name if self.save_name else "Type here..."
        name_text = self.font_medium.render(display_name, True, 
                                              self.config.WHITE if self.save_name else self.config.LIGHT_GRAY)
        name_rect = name_text.get_rect(midleft=(input_rect.x + 10, input_rect.centery))
        self.screen.blit(name_text, name_rect)
        
        difficulty_title = self.font_medium.render("Select Difficulty:", True, self.config.WHITE)
        difficulty_rect = difficulty_title.get_rect(center=(self.config.SCREEN_WIDTH // 2, 280))
        self.screen.blit(difficulty_title, difficulty_rect)
        
        mouse_pos = pygame.mouse.get_pos()
        
        difficulties = {
            "Easy": "Easy - More resources, less threats",
            "Normal": "Normal - Balanced experience",
            "Hard": "Hard - Scarce resources, more threats",
            "Hardcore": "Hardcore - Permadeath, extreme challenge"
        }
        
        difficulty_keys = ["Easy", "Normal", "Hard", "Hardcore"]
        
        for i, difficulty in enumerate(difficulty_keys):
            x = self.config.SCREEN_WIDTH // 2 - 300 + i * 160
            y = 320
            button_rect = pygame.Rect(x, y, 150, 60)
            
            is_selected = difficulty == self.selected_difficulty
            is_hovered = button_rect.collidepoint(mouse_pos)
            
            if is_selected:
                pygame.draw.rect(self.screen, self.config.GREEN, button_rect)
            elif is_hovered:
                pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, button_rect)
            else:
                pygame.draw.rect(self.screen, self.config.DARK_GRAY, button_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, button_rect, 2)
            
            name_text = self.font_medium.render(difficulty, True, self.config.WHITE)
            name_rect = name_text.get_rect(center=(button_rect.centerx, button_rect.centery - 10))
            self.screen.blit(name_text, name_rect)
            
            self.buttons[f"difficulty_{difficulty}"] = button_rect
        
        start_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, 450, 300, 50)
        is_hovered = start_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            pygame.draw.rect(self.screen, self.config.GREEN, start_rect)
        else:
            pygame.draw.rect(self.screen, self.config.DARK_GRAY, start_rect)
        
        pygame.draw.rect(self.screen, self.config.WHITE, start_rect, 2)
        
        start_text = self.font_button.render("Start Game", True, self.config.WHITE)
        start_text_rect = start_text.get_rect(center=start_rect.center)
        self.screen.blit(start_text, start_text_rect)
        
        self.buttons["start_game"] = start_rect
        
        back_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, 520, 300, 50)
        is_hovered = back_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, back_rect)
        else:
            pygame.draw.rect(self.screen, self.config.DARK_GRAY, back_rect)
        
        pygame.draw.rect(self.screen, self.config.WHITE, back_rect, 2)
        
        back_text = self.font_button.render("Back to Menu", True, self.config.WHITE)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)
        
        self.buttons["back_to_main"] = back_rect
    
    def _render_load_game_menu(self):
        title_text = self.font_title.render("Load Game", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        self.saves_list = self.database.get_all_saves()
        mouse_pos = pygame.mouse.get_pos()
        
        if not self.saves_list:
            no_saves_text = self.font_small.render("No saves available", True, self.config.LIGHT_GRAY)
            no_saves_rect = no_saves_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 300))
            self.screen.blit(no_saves_text, no_saves_rect)
        else:
            for i, save in enumerate(self.saves_list[:8]):
                y = 200 + i * 60
                button_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 300, y, 600, 50)
                
                is_selected = i == self.selected_save_index
                is_hovered = button_rect.collidepoint(mouse_pos)
                
                if is_selected:
                    pygame.draw.rect(self.screen, self.config.BLUE, button_rect)
                elif is_hovered:
                    pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, button_rect)
                else:
                    pygame.draw.rect(self.screen, self.config.DARK_GRAY, button_rect)
                
                pygame.draw.rect(self.screen, self.config.WHITE, button_rect, 2)
                
                save_id, name, difficulty, day, created_at, updated_at = save
                
                name_text = self.font_small.render(f"Name: {name}", True, self.config.WHITE)
                name_rect = name_text.get_rect(midleft=(button_rect.x + 20, button_rect.centery - 10))
                self.screen.blit(name_text, name_rect)
                
                info_text = self.font_small.render(f"Difficulty: {difficulty} | Days Survived: {day}", True, self.config.LIGHT_GRAY)
                info_rect = info_text.get_rect(midleft=(button_rect.x + 20, button_rect.centery + 10))
                self.screen.blit(info_text, info_rect)
                
                self.buttons[f"save_{i}"] = button_rect
        
        if self.saves_list:
            load_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, 700, 300, 50)
            is_hovered = load_rect.collidepoint(mouse_pos)
            
            if is_hovered:
                pygame.draw.rect(self.screen, self.config.GREEN, load_rect)
            else:
                pygame.draw.rect(self.screen, self.config.DARK_GRAY, load_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, load_rect, 2)
            
            load_text = self.font_button.render("Load Save", True, self.config.WHITE)
            load_text_rect = load_text.get_rect(center=load_rect.center)
            self.screen.blit(load_text, load_text_rect)
            
            self.buttons["load_save"] = load_rect
        
        back_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, 770 if self.saves_list else 400, 300, 50)
        is_hovered = back_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, back_rect)
        else:
            pygame.draw.rect(self.screen, self.config.DARK_GRAY, back_rect)
        
        pygame.draw.rect(self.screen, self.config.WHITE, back_rect, 2)
        
        back_text = self.font_button.render("Back to Menu", True, self.config.WHITE)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)
        
        self.buttons["back_to_main"] = back_rect
    
    def _handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit_callback()
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                
                if self.menu_state == "main":
                    self._handle_main_menu_click(mouse_pos)
                elif self.menu_state == "new_game":
                    self._handle_new_game_click(mouse_pos)
                elif self.menu_state == "load_game":
                    self._handle_load_game_click(mouse_pos)
            
            elif event.type == pygame.KEYDOWN:
                if self.menu_state == "new_game":
                    if event.key == pygame.K_BACKSPACE:
                        self.save_name = self.save_name[:-1]
                    elif event.key == pygame.K_RETURN:
                        self._start_new_game()
                    else:
                        if len(self.save_name) < 20 and event.unicode.isprintable():
                            self.save_name += event.unicode
    
    def _handle_main_menu_click(self, mouse_pos):
        for action, rect in self.buttons.items():
            if rect.collidepoint(mouse_pos):
                if action == "new_game":
                    self.menu_state = "new_game"
                    self.save_name = ""
                elif action == "load_game":
                    self.menu_state = "load_game"
                    self.selected_save_index = 0
                elif action == "quit":
                    self.quit_callback()
                break
    
    def _handle_new_game_click(self, mouse_pos):
        for action, rect in self.buttons.items():
            if rect.collidepoint(mouse_pos):
                if action.startswith("difficulty_"):
                    difficulty = action.replace("difficulty_", "")
                    self.selected_difficulty = difficulty
                elif action == "start_game":
                    self._start_new_game()
                elif action == "back_to_main":
                    self.menu_state = "main"
                break
    
    def _handle_load_game_click(self, mouse_pos):
        for action, rect in self.buttons.items():
            if rect.collidepoint(mouse_pos):
                if action.startswith("save_"):
                    index = int(action.replace("save_", ""))
                    self.selected_save_index = index
                elif action == "load_save":
                    self._load_selected_save()
                elif action == "back_to_main":
                    self.menu_state = "main"
                break
    
    def _start_new_game(self):
        if not self.save_name:
            import time
            self.save_name = f"Save_{int(time.time())}"
        
        difficulty_map = {
            "Easy": "简单",
            "Normal": "普通",
            "Hard": "困难",
            "Hardcore": "硬核"
        }
        
        actual_difficulty = difficulty_map.get(self.selected_difficulty, "普通")
        
        success = self.start_new_game_callback(actual_difficulty, self.save_name)
        if not success:
            print("Failed to create game")
    
    def _load_selected_save(self):
        if self.saves_list and 0 <= self.selected_save_index < len(self.saves_list):
            save = self.saves_list[self.selected_save_index]
            save_id = save[0]
            self.load_game_callback(save_id)
