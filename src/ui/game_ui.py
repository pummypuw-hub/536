import pygame

class GameUI:
    def __init__(self, screen, config, game, font_small, font_medium, font_large):
        self.screen = screen
        self.config = config
        self.game = game
        self.font_small = font_small
        self.font_medium = font_medium
        self.font_large = font_large
        
        self.show_inventory = False
        self.show_crafting = False
        self.show_building = False
        
        self.selected_inventory_index = 0
        self.selected_crafting_index = 0
        self.selected_building_index = 0
        
        self.messages = []
        self.message_duration = 3.0
        
        self.inventory_scroll = 0
        self.crafting_scroll = 0
        self.building_scroll = 0
    
    def update(self, delta_time):
        for message in self.messages[:]:
            message["duration"] -= delta_time
            if message["duration"] <= 0:
                self.messages.remove(message)
    
    def render(self):
        self._render_hud()
        self._render_event_log()
        self._render_messages()
        
        if self.show_inventory:
            self._render_inventory()
        
        if self.show_crafting:
            self._render_crafting()
        
        if self.show_building:
            self._render_building()
    
    def _render_hud(self):
        hud_height = 100
        hud_rect = pygame.Rect(0, 0, self.config.SCREEN_WIDTH, hud_height)
        
        hud_surface = pygame.Surface((self.config.SCREEN_WIDTH, hud_height))
        hud_surface.set_alpha(180)
        hud_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(hud_surface, (0, 0))
        
        pygame.draw.rect(self.screen, self.config.WHITE, hud_rect, 2)
        
        self._render_time_and_weather()
        self._render_player_stats()
        self._render_hotkeys()
    
    def _render_time_and_weather(self):
        time_text = self.font_medium.render(
            f"Day {self.game.day}  {self.game.hour:02d}:{self.game.minute:02d}",
            True, self.config.WHITE
        )
        time_rect = time_text.get_rect(topleft=(20, 15))
        self.screen.blit(time_text, time_rect)
        
        if self.game.weather_system:
            weather_info = self.game.weather_system.get_weather_info()
            weather_text = self.font_small.render(
                f"Weather: {weather_info['name']}",
                True, self.config.LIGHT_GRAY
            )
            weather_rect = weather_text.get_rect(topleft=(20, 45))
            self.screen.blit(weather_text, weather_rect)
            
            temp_effect, temp_rate = self.game.weather_system.get_temperature_effect()
            temp_text = self.font_small.render(
                f"Temp Effect: {temp_effect}",
                True, self.config.RED if temp_rate > 1 else self.config.YELLOW
            )
            temp_rect = temp_text.get_rect(topleft=(20, 65))
            self.screen.blit(temp_text, temp_rect)
        
        difficulty_text = self.font_small.render(
            f"Difficulty: {self.game.current_difficulty}",
            True, self.config.LIGHT_GRAY
        )
        difficulty_rect = difficulty_text.get_rect(topright=(self.config.SCREEN_WIDTH - 20, 15))
        self.screen.blit(difficulty_text, difficulty_rect)
    
    def _render_player_stats(self):
        start_x = 300
        start_y = 20
        bar_width = 150
        bar_height = 20
        spacing = 30
        
        if not self.game.player:
            return
        
        stats = self.game.player.get_stats()
        
        stats_to_render = [
            ("Health", stats["健康"], stats["最大健康"], self.config.GREEN),
            ("Temp", stats["体温"], 100, self.config.ORANGE),
            ("Hunger", stats["饥饿"], 100, self.config.BROWN),
            ("Thirst", stats["口渴"], 100, self.config.CYAN),
            ("Stamina", stats["体力"], 100, self.config.YELLOW),
            ("Mental", stats["精神"], 100, self.config.PINK)
        ]
        
        for i, (name, value, max_value, color) in enumerate(stats_to_render):
            x = start_x + (i % 3) * (bar_width + 40)
            y = start_y + (i // 3) * spacing
            
            name_text = self.font_small.render(f"{name}:", True, self.config.WHITE)
            name_rect = name_text.get_rect(topleft=(x, y))
            self.screen.blit(name_text, name_rect)
            
            bar_rect = pygame.Rect(x + 60, y, bar_width, bar_height)
            pygame.draw.rect(self.screen, self.config.DARK_GRAY, bar_rect)
            pygame.draw.rect(self.screen, self.config.WHITE, bar_rect, 1)
            
            fill_width = int(bar_width * (value / max_value))
            fill_rect = pygame.Rect(x + 60, y, fill_width, bar_height)
            
            if value < 30:
                color = self.config.RED
            elif value < 60:
                color = self.config.YELLOW
            
            pygame.draw.rect(self.screen, color, fill_rect)
            
            value_text = self.font_small.render(
                f"{int(value)}/{max_value}",
                True, self.config.WHITE
            )
            value_rect = value_text.get_rect(center=bar_rect.center)
            self.screen.blit(value_text, value_rect)
    
    def _render_hotkeys(self):
        hotkeys = [
            ("I", "Inventory"),
            ("C", "Crafting"),
            ("B", "Building"),
            ("E", "Gather"),
            ("ESC", "Pause")
        ]
        
        start_x = self.config.SCREEN_WIDTH - 200
        start_y = 50
        spacing = 20
        
        for i, (key, action) in enumerate(hotkeys):
            y = start_y + i * spacing
            
            key_text = self.font_small.render(f"[{key}]", True, self.config.YELLOW)
            key_rect = key_text.get_rect(topright=(start_x + 60, y))
            self.screen.blit(key_text, key_rect)
            
            action_text = self.font_small.render(action, True, self.config.LIGHT_GRAY)
            action_rect = action_text.get_rect(topleft=(start_x + 70, y))
            self.screen.blit(action_text, action_rect)
    
    def _render_event_log(self):
        log_width = 350
        log_height = 200
        log_x = self.config.SCREEN_WIDTH - log_width - 10
        log_y = self.config.SCREEN_HEIGHT - log_height - 10
        
        log_surface = pygame.Surface((log_width, log_height))
        log_surface.set_alpha(150)
        log_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(log_surface, (log_x, log_y))
        
        log_rect = pygame.Rect(log_x, log_y, log_width, log_height)
        pygame.draw.rect(self.screen, self.config.WHITE, log_rect, 2)
        
        title_text = self.font_medium.render("Event Log", True, self.config.WHITE)
        title_rect = title_text.get_rect(topleft=(log_x + 10, log_y + 5))
        self.screen.blit(title_text, title_rect)
        
        if self.game.event_log:
            recent_logs = self.game.event_log[-10:]
            
            for i, log in enumerate(reversed(recent_logs)):
                y = log_y + 35 + i * 18
                
                if y > log_y + log_height - 20:
                    break
                
                time_text = self.font_small.render(
                    f"[Day{log['day']} {log['hour']:02d}:{log['minute']:02d}]",
                    True, self.config.LIGHT_GRAY
                )
                time_rect = time_text.get_rect(topleft=(log_x + 10, y))
                self.screen.blit(time_text, time_rect)
                
                message_text = self.font_small.render(
                    log["message"],
                    True, self.config.WHITE
                )
                message_rect = message_text.get_rect(topleft=(log_x + 140, y))
                self.screen.blit(message_text, message_rect)
    
    def _render_messages(self):
        if not self.messages:
            return
        
        for i, message in enumerate(self.messages[-5:]):
            y = self.config.SCREEN_HEIGHT // 2 + i * 30 - 60
            
            alpha = min(255, int(message["duration"] / self.message_duration * 255))
            
            message_surface = self.font_medium.render(message["text"], True, message.get("color", self.config.WHITE))
            message_surface.set_alpha(alpha)
            
            message_rect = message_surface.get_rect(center=(self.config.SCREEN_WIDTH // 2, y))
            self.screen.blit(message_surface, message_rect)
    
    def _render_inventory(self):
        inv_width = 600
        inv_height = 500
        inv_x = (self.config.SCREEN_WIDTH - inv_width) // 2
        inv_y = (self.config.SCREEN_HEIGHT - inv_height) // 2
        
        inv_surface = pygame.Surface((inv_width, inv_height))
        inv_surface.set_alpha(220)
        inv_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(inv_surface, (inv_x, inv_y))
        
        inv_rect = pygame.Rect(inv_x, inv_y, inv_width, inv_height)
        pygame.draw.rect(self.screen, self.config.WHITE, inv_rect, 3)
        
        title_text = self.font_large.render("Inventory", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(inv_x + inv_width // 2, inv_y + 30))
        self.screen.blit(title_text, title_rect)
        
        if self.game.player:
            weight_text = self.font_medium.render(
                f"Weight: {self.game.player.current_weight:.1f} / {self.game.player.max_inventory_weight:.1f}",
                True, self.config.LIGHT_GRAY
            )
            weight_rect = weight_text.get_rect(center=(inv_x + inv_width // 2, inv_y + 70))
            self.screen.blit(weight_text, weight_rect)
        
        items_start_y = inv_y + 100
        item_height = 50
        max_items_visible = 7
        
        if self.game.player and self.game.player.inventory:
            items = list(self.game.player.inventory.items())
            
            start_index = max(0, min(self.inventory_scroll, len(items) - max_items_visible))
            
            for i in range(start_index, min(start_index + max_items_visible, len(items))):
                item_name, count = items[i]
                y = items_start_y + (i - start_index) * item_height
                
                is_selected = i == self.selected_inventory_index
                item_rect = pygame.Rect(inv_x + 20, y, inv_width - 40, item_height - 5)
                
                if is_selected:
                    pygame.draw.rect(self.screen, self.config.BLUE, item_rect)
                else:
                    pygame.draw.rect(self.screen, self.config.GRAY, item_rect)
                
                pygame.draw.rect(self.screen, self.config.WHITE, item_rect, 2)
                
                name_text = self.font_medium.render(item_name, True, self.config.WHITE)
                name_rect = name_text.get_rect(midleft=(inv_x + 40, item_rect.centery))
                self.screen.blit(name_text, name_rect)
                
                count_text = self.font_medium.render(f"x{count}", True, self.config.YELLOW)
                count_rect = count_text.get_rect(midright=(inv_x + inv_width - 40, item_rect.centery))
                self.screen.blit(count_text, count_rect)
                
                item_config = self.config.ITEM_TYPES.get(item_name, {})
                if item_config.get("effects"):
                    effect_text = self.font_small.render(
                        f"Effect: {item_config['effects']}",
                        True, self.config.LIGHT_GRAY
                    )
                    effect_rect = effect_text.get_rect(midleft=(inv_x + 200, item_rect.centery))
                    self.screen.blit(effect_text, effect_rect)
        else:
            empty_text = self.font_medium.render("Inventory is empty", True, self.config.LIGHT_GRAY)
            empty_rect = empty_text.get_rect(center=(inv_x + inv_width // 2, items_start_y + 100))
            self.screen.blit(empty_text, empty_rect)
        
        hint_text = self.font_small.render(
            "Press I to close | Arrow keys to select | Enter to use | Delete to drop",
            True, self.config.LIGHT_GRAY
        )
        hint_rect = hint_text.get_rect(center=(inv_x + inv_width // 2, inv_y + inv_height - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def _render_crafting(self):
        craft_width = 600
        craft_height = 500
        craft_x = (self.config.SCREEN_WIDTH - craft_width) // 2
        craft_y = (self.config.SCREEN_HEIGHT - craft_height) // 2
        
        craft_surface = pygame.Surface((craft_width, craft_height))
        craft_surface.set_alpha(220)
        craft_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(craft_surface, (craft_x, craft_y))
        
        craft_rect = pygame.Rect(craft_x, craft_y, craft_width, craft_height)
        pygame.draw.rect(self.screen, self.config.WHITE, craft_rect, 3)
        
        title_text = self.font_large.render("Crafting", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(craft_x + craft_width // 2, craft_y + 30))
        self.screen.blit(title_text, title_rect)
        
        recipes_start_y = craft_y + 80
        recipe_height = 60
        max_recipes_visible = 6
        
        recipes = list(self.config.CRAFTING_RECIPES.items())
        
        start_index = max(0, min(self.crafting_scroll, len(recipes) - max_recipes_visible))
        
        for i in range(start_index, min(start_index + max_recipes_visible, len(recipes))):
            item_name, recipe = recipes[i]
            y = recipes_start_y + (i - start_index) * recipe_height
            
            is_selected = i == self.selected_crafting_index
            recipe_rect = pygame.Rect(craft_x + 20, y, craft_width - 40, recipe_height - 5)
            
            if is_selected:
                pygame.draw.rect(self.screen, self.config.BLUE, recipe_rect)
            else:
                pygame.draw.rect(self.screen, self.config.GRAY, recipe_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, recipe_rect, 2)
            
            name_text = self.font_medium.render(item_name, True, self.config.WHITE)
            name_rect = name_text.get_rect(topleft=(craft_x + 40, y + 5))
            self.screen.blit(name_text, name_rect)
            
            materials = recipe.get("materials", {})
            materials_text = ", ".join([f"{k}x{v}" for k, v in materials.items()])
            
            has_materials = True
            if self.game.player:
                for material, amount in materials.items():
                    if material not in self.game.player.inventory or self.game.player.inventory[material] < amount:
                        has_materials = False
                        break
            
            materials_color = self.config.GREEN if has_materials else self.config.RED
            
            materials_surface = self.font_small.render(f"Materials: {materials_text}", True, materials_color)
            materials_rect = materials_surface.get_rect(topleft=(craft_x + 40, y + 30))
            self.screen.blit(materials_surface, materials_rect)
        
        hint_text = self.font_small.render(
            "Press C to close | Arrow keys to select | Enter to craft",
            True, self.config.LIGHT_GRAY
        )
        hint_rect = hint_text.get_rect(center=(craft_x + craft_width // 2, craft_y + craft_height - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def _render_building(self):
        build_width = 600
        build_height = 500
        build_x = (self.config.SCREEN_WIDTH - build_width) // 2
        build_y = (self.config.SCREEN_HEIGHT - build_height) // 2
        
        build_surface = pygame.Surface((build_width, build_height))
        build_surface.set_alpha(220)
        build_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(build_surface, (build_x, build_y))
        
        build_rect = pygame.Rect(build_x, build_y, build_width, build_height)
        pygame.draw.rect(self.screen, self.config.WHITE, build_rect, 3)
        
        title_text = self.font_large.render("Building", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(build_x + build_width // 2, build_y + 30))
        self.screen.blit(title_text, title_rect)
        
        buildings_start_y = build_y + 80
        building_height = 70
        max_buildings_visible = 5
        
        buildings = list(self.config.BUILDING_RECIPES.items())
        
        start_index = max(0, min(self.building_scroll, len(buildings) - max_buildings_visible))
        
        for i in range(start_index, min(start_index + max_buildings_visible, len(buildings))):
            building_name, recipe = buildings[i]
            y = buildings_start_y + (i - start_index) * building_height
            
            is_selected = i == self.selected_building_index
            building_rect = pygame.Rect(build_x + 20, y, build_width - 40, building_height - 5)
            
            if is_selected:
                pygame.draw.rect(self.screen, self.config.BLUE, building_rect)
            else:
                pygame.draw.rect(self.screen, self.config.GRAY, building_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, building_rect, 2)
            
            name_text = self.font_medium.render(building_name, True, self.config.WHITE)
            name_rect = name_text.get_rect(topleft=(build_x + 40, y + 5))
            self.screen.blit(name_text, name_rect)
            
            desc_text = self.font_small.render(recipe.get("description", ""), True, self.config.LIGHT_GRAY)
            desc_rect = desc_text.get_rect(topleft=(build_x + 40, y + 25))
            self.screen.blit(desc_text, desc_rect)
            
            materials = recipe.get("materials", {})
            materials_text = ", ".join([f"{k}x{v}" for k, v in materials.items()])
            
            has_materials = True
            if self.game.player:
                for material, amount in materials.items():
                    if material not in self.game.player.inventory or self.game.player.inventory[material] < amount:
                        has_materials = False
                        break
            
            materials_color = self.config.GREEN if has_materials else self.config.RED
            
            materials_surface = self.font_small.render(f"Materials: {materials_text}", True, materials_color)
            materials_rect = materials_surface.get_rect(topleft=(build_x + 40, y + 42))
            self.screen.blit(materials_surface, materials_rect)
        
        hint_text = self.font_small.render(
            "Press B to close | Arrow keys to select | Enter to build",
            True, self.config.LIGHT_GRAY
        )
        hint_rect = hint_text.get_rect(center=(build_x + build_width // 2, build_y + build_height - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def add_message(self, text, color=None):
        self.messages.append({
            "text": text,
            "color": color or self.config.WHITE,
            "duration": self.message_duration
        })
    
    def toggle_inventory(self):
        self.show_inventory = not self.show_inventory
        if self.show_inventory:
            self.show_crafting = False
            self.show_building = False
    
    def toggle_crafting(self):
        self.show_crafting = not self.show_crafting
        if self.show_crafting:
            self.show_inventory = False
            self.show_building = False
    
    def toggle_building(self):
        self.show_building = not self.show_building
        if self.show_building:
            self.show_inventory = False
            self.show_crafting = False
    
    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if self.show_inventory:
                if event.key == pygame.K_UP:
                    self.selected_inventory_index = max(0, self.selected_inventory_index - 1)
                elif event.key == pygame.K_DOWN:
                    if self.game.player and self.game.player.inventory:
                        self.selected_inventory_index = min(
                            len(self.game.player.inventory) - 1,
                            self.selected_inventory_index + 1
                        )
                elif event.key == pygame.K_RETURN:
                    self._use_selected_item()
                elif event.key == pygame.K_DELETE:
                    self._drop_selected_item()
            
            elif self.show_crafting:
                if event.key == pygame.K_UP:
                    self.selected_crafting_index = max(0, self.selected_crafting_index - 1)
                elif event.key == pygame.K_DOWN:
                    self.selected_crafting_index = min(
                        len(self.config.CRAFTING_RECIPES) - 1,
                        self.selected_crafting_index + 1
                    )
                elif event.key == pygame.K_RETURN:
                    self._craft_selected_item()
            
            elif self.show_building:
                if event.key == pygame.K_UP:
                    self.selected_building_index = max(0, self.selected_building_index - 1)
                elif event.key == pygame.K_DOWN:
                    self.selected_building_index = min(
                        len(self.config.BUILDING_RECIPES) - 1,
                        self.selected_building_index + 1
                    )
                elif event.key == pygame.K_RETURN:
                    self._build_selected_building()
    
    def _use_selected_item(self):
        if not self.game.player or not self.game.player.inventory:
            return
        
        items = list(self.game.player.inventory.keys())
        if 0 <= self.selected_inventory_index < len(items):
            item_name = items[self.selected_inventory_index]
            
            item_config = self.config.ITEM_TYPES.get(item_name, {})
            if item_config.get("effects"):
                success, message = self.game.player.use_item(item_name)
                if success:
                    self.add_message(f"Used {item_name}", self.config.GREEN)
                else:
                    self.add_message(message, self.config.RED)
            else:
                self.add_message(f"{item_name} cannot be used directly", self.config.YELLOW)
    
    def _drop_selected_item(self):
        if not self.game.player or not self.game.player.inventory:
            return
        
        items = list(self.game.player.inventory.keys())
        if 0 <= self.selected_inventory_index < len(items):
            item_name = items[self.selected_inventory_index]
            success, message = self.game.player.remove_item(item_name, 1)
            
            if success:
                self.add_message(f"Dropped {item_name}", self.config.YELLOW)
                self.selected_inventory_index = max(0, self.selected_inventory_index - 1)
            else:
                self.add_message(message, self.config.RED)
    
    def _craft_selected_item(self):
        if not self.game.player or not self.game.crafting_system:
            return
        
        recipes = list(self.config.CRAFTING_RECIPES.keys())
        if 0 <= self.selected_crafting_index < len(recipes):
            item_name = recipes[self.selected_crafting_index]
            
            success, result = self.game.crafting_system.craft(
                item_name,
                self.game.player.inventory,
                self.game.difficulty_config
            )
            
            if success:
                crafted_item = result["item_name"]
                add_success, add_message = self.game.player.add_item(crafted_item, result["amount"])
                
                if add_success:
                    self.add_message(f"Crafted {crafted_item}", self.config.GREEN)
                    self.game._add_event_log("Crafting", f"Crafted {crafted_item}")
                else:
                    self.add_message(add_message, self.config.RED)
            else:
                self.add_message(result, self.config.RED)
    
    def _build_selected_building(self):
        if not self.game.player or not self.game.building_system:
            return
        
        buildings = list(self.config.BUILDING_RECIPES.keys())
        if 0 <= self.selected_building_index < len(buildings):
            building_name = buildings[self.selected_building_index]
            
            success, message = self.game.building_system.start_building(
                building_name,
                self.game.player.x,
                self.game.player.y,
                self.game.player.inventory,
                self.game.difficulty_config
            )
            
            if success:
                self.add_message(f"Built {building_name}", self.config.GREEN)
                self.game._add_event_log("Building", f"Built {building_name}")
            else:
                self.add_message(message, self.config.RED)
