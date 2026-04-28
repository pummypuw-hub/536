import pygame

class GameUI:
    def __init__(self, screen, config, game, font_small, font_medium, font_large):
        self.screen = screen
        self.config = config
        self.game = game
        self.font_small = font_small
        self.font_medium = font_medium
        self.font_large = font_large
        
        # UI状态
        self.show_inventory = False
        self.show_crafting = False
        self.show_building = False
        
        # 选中的物品
        self.selected_inventory_index = 0
        self.selected_crafting_index = 0
        self.selected_building_index = 0
        
        # 消息提示
        self.messages = []
        self.message_duration = 3.0  # 秒
        
        # 滚动位置
        self.inventory_scroll = 0
        self.crafting_scroll = 0
        self.building_scroll = 0
    
    def update(self, delta_time):
        # 更新消息
        for message in self.messages[:]:
            message["duration"] -= delta_time
            if message["duration"] <= 0:
                self.messages.remove(message)
    
    def render(self):
        # 渲染HUD
        self._render_hud()
        
        # 渲染事件日志
        self._render_event_log()
        
        # 渲染消息
        self._render_messages()
        
        # 渲染背包
        if self.show_inventory:
            self._render_inventory()
        
        # 渲染制作界面
        if self.show_crafting:
            self._render_crafting()
        
        # 渲染建造界面
        if self.show_building:
            self._render_building()
    
    def _render_hud(self):
        # 渲染顶部HUD
        hud_height = 100
        hud_rect = pygame.Rect(0, 0, self.config.SCREEN_WIDTH, hud_height)
        
        # 半透明背景
        hud_surface = pygame.Surface((self.config.SCREEN_WIDTH, hud_height))
        hud_surface.set_alpha(180)
        hud_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(hud_surface, (0, 0))
        
        # 边框
        pygame.draw.rect(self.screen, self.config.WHITE, hud_rect, 2)
        
        # 渲染时间和天气
        self._render_time_and_weather()
        
        # 渲染玩家属性
        self._render_player_stats()
        
        # 渲染快捷提示
        self._render_hotkeys()
    
    def _render_time_and_weather(self):
        # 渲染时间
        time_text = self.font_medium.render(
            f"第 {self.game.day} 天  {self.game.hour:02d}:{self.game.minute:02d}",
            True, self.config.WHITE
        )
        time_rect = time_text.get_rect(topleft=(20, 15))
        self.screen.blit(time_text, time_rect)
        
        # 渲染天气
        if self.game.weather_system:
            weather_info = self.game.weather_system.get_weather_info()
            weather_text = self.font_small.render(
                f"天气: {weather_info['name']}",
                True, self.config.LIGHT_GRAY
            )
            weather_rect = weather_text.get_rect(topleft=(20, 45))
            self.screen.blit(weather_text, weather_rect)
            
            # 温度效果
            temp_effect, temp_rate = self.game.weather_system.get_temperature_effect()
            temp_text = self.font_small.render(
                f"温度影响: {temp_effect}",
                True, self.config.RED if temp_rate > 1 else self.config.YELLOW
            )
            temp_rect = temp_text.get_rect(topleft=(20, 65))
            self.screen.blit(temp_text, temp_rect)
        
        # 渲染难度
        difficulty_text = self.font_small.render(
            f"难度: {self.game.current_difficulty}",
            True, self.config.LIGHT_GRAY
        )
        difficulty_rect = difficulty_text.get_rect(topright=(self.config.SCREEN_WIDTH - 20, 15))
        self.screen.blit(difficulty_text, difficulty_rect)
    
    def _render_player_stats(self):
        # 玩家属性位置
        start_x = 300
        start_y = 20
        bar_width = 150
        bar_height = 20
        spacing = 30
        
        if not self.game.player:
            return
        
        stats = self.game.player.get_stats()
        
        # 渲染各个属性条
        stats_to_render = [
            ("健康", stats["健康"], stats["最大健康"], self.config.GREEN),
            ("体温", stats["体温"], 100, self.config.ORANGE),
            ("饥饿", stats["饥饿"], 100, self.config.BROWN),
            ("口渴", stats["口渴"], 100, self.config.CYAN),
            ("体力", stats["体力"], 100, self.config.YELLOW),
            ("精神", stats["精神"], 100, self.config.PINK)
        ]
        
        for i, (name, value, max_value, color) in enumerate(stats_to_render):
            x = start_x + (i % 3) * (bar_width + 40)
            y = start_y + (i // 3) * spacing
            
            # 属性名称
            name_text = self.font_small.render(f"{name}:", True, self.config.WHITE)
            name_rect = name_text.get_rect(topleft=(x, y))
            self.screen.blit(name_text, name_rect)
            
            # 属性条背景
            bar_rect = pygame.Rect(x + 60, y, bar_width, bar_height)
            pygame.draw.rect(self.screen, self.config.DARK_GRAY, bar_rect)
            pygame.draw.rect(self.screen, self.config.WHITE, bar_rect, 1)
            
            # 属性条填充
            fill_width = int(bar_width * (value / max_value))
            fill_rect = pygame.Rect(x + 60, y, fill_width, bar_height)
            
            # 根据值的大小改变颜色
            if value < 30:
                color = self.config.RED
            elif value < 60:
                color = self.config.YELLOW
            
            pygame.draw.rect(self.screen, color, fill_rect)
            
            # 属性值文本
            value_text = self.font_small.render(
                f"{int(value)}/{max_value}",
                True, self.config.WHITE
            )
            value_rect = value_text.get_rect(center=bar_rect.center)
            self.screen.blit(value_text, value_rect)
    
    def _render_hotkeys(self):
        # 渲染快捷提示
        hotkeys = [
            ("I", "背包"),
            ("C", "制作"),
            ("B", "建造"),
            ("E", "采集"),
            ("ESC", "暂停")
        ]
        
        start_x = self.config.SCREEN_WIDTH - 200
        start_y = 50
        spacing = 20
        
        for i, (key, action) in enumerate(hotkeys):
            y = start_y + i * spacing
            
            # 按键
            key_text = self.font_small.render(f"[{key}]", True, self.config.YELLOW)
            key_rect = key_text.get_rect(topright=(start_x + 60, y))
            self.screen.blit(key_text, key_rect)
            
            # 操作
            action_text = self.font_small.render(action, True, self.config.LIGHT_GRAY)
            action_rect = action_text.get_rect(topleft=(start_x + 70, y))
            self.screen.blit(action_text, action_rect)
    
    def _render_event_log(self):
        # 渲染事件日志（右下角）
        log_width = 350
        log_height = 200
        log_x = self.config.SCREEN_WIDTH - log_width - 10
        log_y = self.config.SCREEN_HEIGHT - log_height - 10
        
        # 半透明背景
        log_surface = pygame.Surface((log_width, log_height))
        log_surface.set_alpha(150)
        log_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(log_surface, (log_x, log_y))
        
        # 边框
        log_rect = pygame.Rect(log_x, log_y, log_width, log_height)
        pygame.draw.rect(self.screen, self.config.WHITE, log_rect, 2)
        
        # 标题
        title_text = self.font_medium.render("事件日志", True, self.config.WHITE)
        title_rect = title_text.get_rect(topleft=(log_x + 10, log_y + 5))
        self.screen.blit(title_text, title_rect)
        
        # 渲染日志条目
        if self.game.event_log:
            # 显示最近的10条
            recent_logs = self.game.event_log[-10:]
            
            for i, log in enumerate(reversed(recent_logs)):
                y = log_y + 35 + i * 18
                
                if y > log_y + log_height - 20:
                    break
                
                # 时间
                time_text = self.font_small.render(
                    f"[{log['day']}天 {log['hour']:02d}:{log['minute']:02d}]",
                    True, self.config.LIGHT_GRAY
                )
                time_rect = time_text.get_rect(topleft=(log_x + 10, y))
                self.screen.blit(time_text, time_rect)
                
                # 消息
                message_text = self.font_small.render(
                    log["message"],
                    True, self.config.WHITE
                )
                message_rect = message_text.get_rect(topleft=(log_x + 120, y))
                self.screen.blit(message_text, message_rect)
    
    def _render_messages(self):
        # 渲染屏幕中央的消息
        if not self.messages:
            return
        
        for i, message in enumerate(self.messages[-5:]):
            y = self.config.SCREEN_HEIGHT // 2 + i * 30 - 60
            
            # 计算透明度
            alpha = min(255, int(message["duration"] / self.message_duration * 255))
            
            # 渲染消息
            message_surface = self.font_medium.render(message["text"], True, message.get("color", self.config.WHITE))
            message_surface.set_alpha(alpha)
            
            message_rect = message_surface.get_rect(center=(self.config.SCREEN_WIDTH // 2, y))
            self.screen.blit(message_surface, message_rect)
    
    def _render_inventory(self):
        # 渲染背包界面
        inv_width = 600
        inv_height = 500
        inv_x = (self.config.SCREEN_WIDTH - inv_width) // 2
        inv_y = (self.config.SCREEN_HEIGHT - inv_height) // 2
        
        # 半透明背景
        inv_surface = pygame.Surface((inv_width, inv_height))
        inv_surface.set_alpha(220)
        inv_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(inv_surface, (inv_x, inv_y))
        
        # 边框
        inv_rect = pygame.Rect(inv_x, inv_y, inv_width, inv_height)
        pygame.draw.rect(self.screen, self.config.WHITE, inv_rect, 3)
        
        # 标题
        title_text = self.font_large.render("背包", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(inv_x + inv_width // 2, inv_y + 30))
        self.screen.blit(title_text, title_rect)
        
        # 背包重量
        if self.game.player:
            weight_text = self.font_medium.render(
                f"重量: {self.game.player.current_weight:.1f} / {self.game.player.max_inventory_weight:.1f}",
                True, self.config.LIGHT_GRAY
            )
            weight_rect = weight_text.get_rect(center=(inv_x + inv_width // 2, inv_y + 70))
            self.screen.blit(weight_text, weight_rect)
        
        # 物品列表
        items_start_y = inv_y + 100
        item_height = 50
        max_items_visible = 7
        
        if self.game.player and self.game.player.inventory:
            items = list(self.game.player.inventory.items())
            
            # 计算可见范围
            start_index = max(0, min(self.inventory_scroll, len(items) - max_items_visible))
            
            for i in range(start_index, min(start_index + max_items_visible, len(items))):
                item_name, count = items[i]
                y = items_start_y + (i - start_index) * item_height
                
                # 选中高亮
                is_selected = i == self.selected_inventory_index
                item_rect = pygame.Rect(inv_x + 20, y, inv_width - 40, item_height - 5)
                
                if is_selected:
                    pygame.draw.rect(self.screen, self.config.BLUE, item_rect)
                else:
                    pygame.draw.rect(self.screen, self.config.GRAY, item_rect)
                
                pygame.draw.rect(self.screen, self.config.WHITE, item_rect, 2)
                
                # 物品名称
                name_text = self.font_medium.render(item_name, True, self.config.WHITE)
                name_rect = name_text.get_rect(midleft=(inv_x + 40, item_rect.centery))
                self.screen.blit(name_text, name_rect)
                
                # 物品数量
                count_text = self.font_medium.render(f"x{count}", True, self.config.YELLOW)
                count_rect = count_text.get_rect(midright=(inv_x + inv_width - 40, item_rect.centery))
                self.screen.blit(count_text, count_rect)
                
                # 物品描述
                item_config = self.config.ITEM_TYPES.get(item_name, {})
                if item_config.get("effects"):
                    effect_text = self.font_small.render(
                        f"效果: {item_config['effects']}",
                        True, self.config.LIGHT_GRAY
                    )
                    effect_rect = effect_text.get_rect(midleft=(inv_x + 200, item_rect.centery))
                    self.screen.blit(effect_text, effect_rect)
        
        else:
            # 空背包
            empty_text = self.font_medium.render("背包是空的", True, self.config.LIGHT_GRAY)
            empty_rect = empty_text.get_rect(center=(inv_x + inv_width // 2, items_start_y + 100))
            self.screen.blit(empty_text, empty_rect)
        
        # 操作提示
        hint_text = self.font_small.render(
            "按 I 关闭背包 | 方向键选择 | 回车使用物品 | 删除键丢弃物品",
            True, self.config.LIGHT_GRAY
        )
        hint_rect = hint_text.get_rect(center=(inv_x + inv_width // 2, inv_y + inv_height - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def _render_crafting(self):
        # 渲染制作界面
        craft_width = 600
        craft_height = 500
        craft_x = (self.config.SCREEN_WIDTH - craft_width) // 2
        craft_y = (self.config.SCREEN_HEIGHT - craft_height) // 2
        
        # 半透明背景
        craft_surface = pygame.Surface((craft_width, craft_height))
        craft_surface.set_alpha(220)
        craft_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(craft_surface, (craft_x, craft_y))
        
        # 边框
        craft_rect = pygame.Rect(craft_x, craft_y, craft_width, craft_height)
        pygame.draw.rect(self.screen, self.config.WHITE, craft_rect, 3)
        
        # 标题
        title_text = self.font_large.render("制作", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(craft_x + craft_width // 2, craft_y + 30))
        self.screen.blit(title_text, title_rect)
        
        # 配方列表
        recipes_start_y = craft_y + 80
        recipe_height = 60
        max_recipes_visible = 6
        
        recipes = list(self.config.CRAFTING_RECIPES.items())
        
        # 计算可见范围
        start_index = max(0, min(self.crafting_scroll, len(recipes) - max_recipes_visible))
        
        for i in range(start_index, min(start_index + max_recipes_visible, len(recipes))):
            item_name, recipe = recipes[i]
            y = recipes_start_y + (i - start_index) * recipe_height
            
            # 选中高亮
            is_selected = i == self.selected_crafting_index
            recipe_rect = pygame.Rect(craft_x + 20, y, craft_width - 40, recipe_height - 5)
            
            if is_selected:
                pygame.draw.rect(self.screen, self.config.BLUE, recipe_rect)
            else:
                pygame.draw.rect(self.screen, self.config.GRAY, recipe_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, recipe_rect, 2)
            
            # 物品名称
            name_text = self.font_medium.render(item_name, True, self.config.WHITE)
            name_rect = name_text.get_rect(topleft=(craft_x + 40, y + 5))
            self.screen.blit(name_text, name_rect)
            
            # 材料
            materials = recipe.get("materials", {})
            materials_text = ", ".join([f"{k}x{v}" for k, v in materials.items()])
            
            # 检查是否有足够的材料
            has_materials = True
            if self.game.player:
                for material, amount in materials.items():
                    if material not in self.game.player.inventory or self.game.player.inventory[material] < amount:
                        has_materials = False
                        break
            
            materials_color = self.config.GREEN if has_materials else self.config.RED
            
            materials_surface = self.font_small.render(f"材料: {materials_text}", True, materials_color)
            materials_rect = materials_surface.get_rect(topleft=(craft_x + 40, y + 30))
            self.screen.blit(materials_surface, materials_rect)
        
        # 操作提示
        hint_text = self.font_small.render(
            "按 C 关闭制作界面 | 方向键选择 | 回车制作",
            True, self.config.LIGHT_GRAY
        )
        hint_rect = hint_text.get_rect(center=(craft_x + craft_width // 2, craft_y + craft_height - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def _render_building(self):
        # 渲染建造界面
        build_width = 600
        build_height = 500
        build_x = (self.config.SCREEN_WIDTH - build_width) // 2
        build_y = (self.config.SCREEN_HEIGHT - build_height) // 2
        
        # 半透明背景
        build_surface = pygame.Surface((build_width, build_height))
        build_surface.set_alpha(220)
        build_surface.fill(self.config.DARK_GRAY)
        self.screen.blit(build_surface, (build_x, build_y))
        
        # 边框
        build_rect = pygame.Rect(build_x, build_y, build_width, build_height)
        pygame.draw.rect(self.screen, self.config.WHITE, build_rect, 3)
        
        # 标题
        title_text = self.font_large.render("建造", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(build_x + build_width // 2, build_y + 30))
        self.screen.blit(title_text, title_rect)
        
        # 建筑列表
        buildings_start_y = build_y + 80
        building_height = 70
        max_buildings_visible = 5
        
        buildings = list(self.config.BUILDING_RECIPES.items())
        
        # 计算可见范围
        start_index = max(0, min(self.building_scroll, len(buildings) - max_buildings_visible))
        
        for i in range(start_index, min(start_index + max_buildings_visible, len(buildings))):
            building_name, recipe = buildings[i]
            y = buildings_start_y + (i - start_index) * building_height
            
            # 选中高亮
            is_selected = i == self.selected_building_index
            building_rect = pygame.Rect(build_x + 20, y, build_width - 40, building_height - 5)
            
            if is_selected:
                pygame.draw.rect(self.screen, self.config.BLUE, building_rect)
            else:
                pygame.draw.rect(self.screen, self.config.GRAY, building_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, building_rect, 2)
            
            # 建筑名称
            name_text = self.font_medium.render(building_name, True, self.config.WHITE)
            name_rect = name_text.get_rect(topleft=(build_x + 40, y + 5))
            self.screen.blit(name_text, name_rect)
            
            # 建筑描述
            desc_text = self.font_small.render(recipe.get("description", ""), True, self.config.LIGHT_GRAY)
            desc_rect = desc_text.get_rect(topleft=(build_x + 40, y + 25))
            self.screen.blit(desc_text, desc_rect)
            
            # 材料
            materials = recipe.get("materials", {})
            materials_text = ", ".join([f"{k}x{v}" for k, v in materials.items()])
            
            # 检查是否有足够的材料
            has_materials = True
            if self.game.player:
                for material, amount in materials.items():
                    if material not in self.game.player.inventory or self.game.player.inventory[material] < amount:
                        has_materials = False
                        break
            
            materials_color = self.config.GREEN if has_materials else self.config.RED
            
            materials_surface = self.font_small.render(f"材料: {materials_text}", True, materials_color)
            materials_rect = materials_surface.get_rect(topleft=(build_x + 40, y + 42))
            self.screen.blit(materials_surface, materials_rect)
        
        # 操作提示
        hint_text = self.font_small.render(
            "按 B 关闭建造界面 | 方向键选择 | 回车建造",
            True, self.config.LIGHT_GRAY
        )
        hint_rect = hint_text.get_rect(center=(build_x + build_width // 2, build_y + build_height - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def add_message(self, text, color=None):
        # 添加消息
        self.messages.append({
            "text": text,
            "color": color or self.config.WHITE,
            "duration": self.message_duration
        })
    
    def toggle_inventory(self):
        # 切换背包显示
        self.show_inventory = not self.show_inventory
        if self.show_inventory:
            self.show_crafting = False
            self.show_building = False
    
    def toggle_crafting(self):
        # 切换制作界面显示
        self.show_crafting = not self.show_crafting
        if self.show_crafting:
            self.show_inventory = False
            self.show_building = False
    
    def toggle_building(self):
        # 切换建造界面显示
        self.show_building = not self.show_building
        if self.show_building:
            self.show_inventory = False
            self.show_crafting = False
    
    def handle_input(self, event):
        # 处理UI输入
        if event.type == pygame.KEYDOWN:
            # 背包控制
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
                    # 使用物品
                    self._use_selected_item()
                elif event.key == pygame.K_DELETE:
                    # 丢弃物品
                    self._drop_selected_item()
            
            # 制作控制
            elif self.show_crafting:
                if event.key == pygame.K_UP:
                    self.selected_crafting_index = max(0, self.selected_crafting_index - 1)
                elif event.key == pygame.K_DOWN:
                    self.selected_crafting_index = min(
                        len(self.config.CRAFTING_RECIPES) - 1,
                        self.selected_crafting_index + 1
                    )
                elif event.key == pygame.K_RETURN:
                    # 制作物品
                    self._craft_selected_item()
            
            # 建造控制
            elif self.show_building:
                if event.key == pygame.K_UP:
                    self.selected_building_index = max(0, self.selected_building_index - 1)
                elif event.key == pygame.K_DOWN:
                    self.selected_building_index = min(
                        len(self.config.BUILDING_RECIPES) - 1,
                        self.selected_building_index + 1
                    )
                elif event.key == pygame.K_RETURN:
                    # 建造建筑
                    self._build_selected_building()
    
    def _use_selected_item(self):
        # 使用选中的物品
        if not self.game.player or not self.game.player.inventory:
            return
        
        items = list(self.game.player.inventory.keys())
        if 0 <= self.selected_inventory_index < len(items):
            item_name = items[self.selected_inventory_index]
            
            # 检查物品是否有使用效果
            item_config = self.config.ITEM_TYPES.get(item_name, {})
            if item_config.get("effects"):
                success, message = self.game.player.use_item(item_name)
                if success:
                    self.add_message(f"使用了 {item_name}", self.config.GREEN)
                else:
                    self.add_message(message, self.config.RED)
            else:
                self.add_message(f"{item_name} 不能直接使用", self.config.YELLOW)
    
    def _drop_selected_item(self):
        # 丢弃选中的物品
        if not self.game.player or not self.game.player.inventory:
            return
        
        items = list(self.game.player.inventory.keys())
        if 0 <= self.selected_inventory_index < len(items):
            item_name = items[self.selected_inventory_index]
            success, message = self.game.player.remove_item(item_name, 1)
            
            if success:
                self.add_message(f"丢弃了 {item_name}", self.config.YELLOW)
                # 调整选中索引
                self.selected_inventory_index = max(0, self.selected_inventory_index - 1)
            else:
                self.add_message(message, self.config.RED)
    
    def _craft_selected_item(self):
        # 制作选中的物品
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
                # 添加制作的物品到背包
                crafted_item = result["item_name"]
                add_success, add_message = self.game.player.add_item(crafted_item, result["amount"])
                
                if add_success:
                    self.add_message(f"制作了 {crafted_item}", self.config.GREEN)
                    self.game._add_event_log("制作", f"制作了 {crafted_item}")
                else:
                    self.add_message(add_message, self.config.RED)
            else:
                self.add_message(result, self.config.RED)
    
    def _build_selected_building(self):
        # 建造选中的建筑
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
                self.add_message(f"建造了 {building_name}", self.config.GREEN)
                self.game._add_event_log("建造", f"建造了 {building_name}")
            else:
                self.add_message(message, self.config.RED)
