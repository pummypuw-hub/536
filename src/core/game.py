import pygame
import sys
import os
from datetime import datetime

from src.core.config import Config
from src.core.database import Database
from src.entities.player import Player
from src.entities.animal import Animal
from src.systems.map_system import MapSystem
from src.systems.weather_system import WeatherSystem
from src.systems.building_system import BuildingSystem, CraftingSystem
from src.ui.main_menu import MainMenu
from src.ui.game_ui import GameUI

class Game:
    def __init__(self, config):
        self.config = config
        self.screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        pygame.display.set_caption(config.TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        
        # 游戏状态
        self.game_state = "menu"  # menu, playing, paused, game_over
        
        # 数据库
        self.database = Database()
        
        # 游戏系统
        self.map_system = None
        self.weather_system = None
        self.building_system = None
        self.crafting_system = None
        
        # 玩家
        self.player = None
        
        # 动物
        self.animals = []
        
        # 游戏时间
        self.game_time = 0.0
        self.day = 1
        self.hour = 6
        self.minute = 0
        
        # 难度配置
        self.current_difficulty = "普通"
        self.difficulty_config = None
        
        # UI
        self.main_menu = None
        self.game_ui = None
        
        # 当前存档ID
        self.current_save_id = None
        
        # 事件日志
        self.event_log = []
        
        # 字体
        self.font_small = None
        self.font_medium = None
        self.font_large = None
        self.font_title = None
    
    def _init_fonts(self):
        # 初始化字体 - 使用默认字体避免 SysFont bug
        try:
            self.font_small = pygame.font.Font(None, self.config.font_size_small)
            self.font_medium = pygame.font.Font(None, self.config.font_size_medium)
            self.font_large = pygame.font.Font(None, self.config.font_size_large)
            self.font_title = pygame.font.Font(None, self.config.font_size_title)
        except:
            self.font_small = pygame.font.Font(None, self.config.font_size_small)
            self.font_medium = pygame.font.Font(None, self.config.font_size_medium)
            self.font_large = pygame.font.Font(None, self.config.font_size_large)
            self.font_title = pygame.font.Font(None, self.config.font_size_title)
    
    def run(self):
        self._init_fonts()
        
        while self.running:
            delta_time = self.clock.tick(self.config.FPS) / 1000.0
            
            self._handle_events()
            self._update(delta_time)
            self._render()
            
            pygame.display.flip()
    
    def _handle_events(self):
        for event in pygame.event.get():
            if self.game_state == "menu":
                # 菜单状态下，让 main_menu 处理事件
                if self.main_menu:
                    self.main_menu.process_events(event)
            else:
                # 游戏状态下，游戏处理事件
                if event.type == pygame.QUIT:
                    self.running = False
                
                elif event.type == pygame.KEYDOWN:
                    if self.game_state == "playing":
                        self._handle_game_input(event)
                    elif self.game_state == "paused":
                        self._handle_pause_input(event)
    
    def _handle_game_input(self, event):
        # 首先处理 UI 事件（背包、制作、建造界面）
        if self.game_ui:
            # 如果 UI 界面打开，优先处理 UI 事件
            if self.game_ui.show_inventory or self.game_ui.show_crafting or self.game_ui.show_building:
                self.game_ui.handle_input(event)
                return
        
        # 游戏中的输入处理
        if event.key == pygame.K_ESCAPE:
            self._toggle_pause()
        
        elif event.key == pygame.K_UP or event.key == pygame.K_w:
            self._move_player(0, -1)
        
        elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
            self._move_player(0, 1)
        
        elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
            self._move_player(-1, 0)
        
        elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
            self._move_player(1, 0)
        
        elif event.key == pygame.K_e:
            # 交互键 - 收集资源
            self._collect_resources()
        
        elif event.key == pygame.K_i:
            # 打开/关闭背包
            if self.game_ui:
                self.game_ui.toggle_inventory()
        
        elif event.key == pygame.K_c:
            # 打开制作界面
            if self.game_ui:
                self.game_ui.toggle_crafting()
        
        elif event.key == pygame.K_b:
            # 打开建造界面
            if self.game_ui:
                self.game_ui.toggle_building()
        
        elif event.key == pygame.K_F5:
            # 快速保存
            self._quick_save()
        
        elif event.key == pygame.K_F9:
            # 快速加载
            self._quick_load()
    
    def _handle_menu_input(self, event):
        # 菜单输入处理
        pass
    
    def _handle_pause_input(self, event):
        # 暂停菜单输入处理
        if event.key == pygame.K_ESCAPE:
            self._toggle_pause()
    
    def _toggle_pause(self):
        if self.game_state == "playing":
            self.game_state = "paused"
        elif self.game_state == "paused":
            self.game_state = "playing"
    
    def _move_player(self, dx, dy):
        if not self.player or not self.map_system:
            return
        
        # 计算新位置
        new_x = self.player.x + dx
        new_y = self.player.y + dy
        
        # 检查是否可以移动到新位置
        if not self.map_system.can_move_to(new_x, new_y):
            return
        
        # 获取地形移动成本
        terrain_cost = self.map_system.get_movement_cost(new_x, new_y)
        
        # 移动玩家
        success, message = self.player.move(dx, dy, terrain_cost)
        
        if success:
            # 探索新区域
            self.map_system.explore(new_x, new_y)
            
            # 添加事件日志
            terrain = self.map_system.get_terrain(new_x, new_y)
            self._add_event_log("Move", f"Moved to {terrain} ({new_x}, {new_y})")
            
            # 检查是否有动物
            self._check_animal_encounter()
    
    def _collect_resources(self):
        if not self.player or not self.map_system:
            return
        
        # 收集当前位置的资源
        success, result = self.map_system.collect_resources(self.player.x, self.player.y)
        
        if success:
            # 添加资源到背包
            for resource in result:
                item_name = resource["name"]
                amount = resource["amount"]
                
                # 检查是否有工具加成
                tool_bonus = 1.0
                if self.player.equipment.get("工具"):
                    tool_bonus = 1.5
                
                actual_amount = int(amount * tool_bonus)
                
                add_success, add_message = self.player.add_item(item_name, actual_amount)
                if add_success:
                    self._add_event_log("Gather", f"Gathered {actual_amount} x {item_name}")
                    if self.game_ui:
                        self.game_ui.add_message(f"Gathered {actual_amount} x {item_name}", self.config.GREEN)
                else:
                    self._add_event_log("Gather", add_message)
        else:
            self._add_event_log("Gather", result)
            if self.game_ui:
                self.game_ui.add_message(result, self.config.YELLOW)
    
    def _check_animal_encounter(self):
        if not self.player or not self.difficulty_config:
            return
        
        # 随机生成动物
        animal_spawn_rate = self.difficulty_config.get("animal_spawn_rate", 0.5)
        
        import random
        if random.random() < animal_spawn_rate * 0.1:  # 降低生成概率
            # 选择动物类型
            animal_types = list(self.config.ANIMAL_TYPES.keys())
            animal_weights = [self.config.ANIMAL_TYPES[atype]["spawn_chance"] for atype in animal_types]
            
            animal_type = random.choices(animal_types, weights=animal_weights, k=1)[0]
            
            # 生成在玩家附近
            dx = random.choice([-2, -1, 1, 2])
            dy = random.choice([-2, -1, 1, 2])
            
            x = self.player.x + dx
            y = self.player.y + dy
            
            # 检查是否可以生成
            if self.map_system.can_move_to(x, y):
                animal = Animal(animal_type, x, y, self.config)
                self.animals.append(animal)
                
                self._add_event_log("Encounter", f"Encountered a {animal_type}!")
                if self.game_ui:
                    self.game_ui.add_message(f"WARNING: Encountered a {animal_type}!", self.config.RED)
    
    def _update(self, delta_time):
        if self.game_state == "menu":
            self._update_menu(delta_time)
        
        elif self.game_state == "playing":
            self._update_game(delta_time)
        
        elif self.game_state == "paused":
            self._update_pause(delta_time)
        
        elif self.game_state == "game_over":
            self._update_game_over(delta_time)
    
    def _update_menu(self, delta_time):
        # 更新菜单
        if not self.main_menu:
            self.main_menu = MainMenu(self.screen, self.config, self.database, self._init_new_game, self._load_game, self._quit_game)
        
        self.main_menu.update(delta_time)
    
    def _update_game(self, delta_time):
        # 更新游戏时间
        self._update_game_time(delta_time)
        
        # 更新 UI
        if self.game_ui:
            self.game_ui.update(delta_time)
        
        # 更新天气系统
        if self.weather_system:
            self.weather_system.update(delta_time, self.hour, self.day, self.difficulty_config)
        
        # 更新玩家
        if self.player and self.weather_system:
            weather_info = self.weather_system.get_weather_info()
            temp_modifier = weather_info["temperature_modifier"]
            
            # 计算建筑隔热加成
            insulation_bonus = 0
            if self.building_system:
                insulation_bonus = self.building_system.get_insulation_bonus(self.player.x, self.player.y)
            
            # 计算实际温度影响
            actual_temp_modifier = max(0, temp_modifier + insulation_bonus)
            
            self.player.update(delta_time, self.difficulty_config, actual_temp_modifier)
            
            # 检查玩家是否死亡
            if self.player.is_dead():
                self._game_over()
        
        # 更新动物
        for animal in self.animals[:]:
            if animal.is_alive and self.player:
                attack_result = animal.update(delta_time, self.player.x, self.player.y, self.map_system, self.difficulty_config)
                
                if attack_result and attack_result["type"] == "attack":
                    # 动物攻击玩家
                    damage = attack_result["damage"]
                    self.player.health -= damage
                    
                    self._add_event_log("Combat", f"{animal.animal_type} attacked you for {damage} damage!")
                    if self.game_ui:
                        self.game_ui.add_message(f"{animal.animal_type} attacked you for {damage} damage!", self.config.RED)
                    
                    # 检查玩家是否死亡
                    if self.player.is_dead():
                        self._game_over()
    
    def _update_game_time(self, delta_time):
        # 更新游戏时间
        self.game_time += delta_time
        
        # 每1秒 = 1游戏分钟
        seconds_per_game_minute = 1.0
        minutes_per_game_hour = 60
        hours_per_game_day = 24
        
        # 计算游戏时间
        game_minutes = int(self.game_time / seconds_per_game_minute)
        self.minute = game_minutes % minutes_per_game_hour
        
        game_hours = game_minutes // minutes_per_game_hour
        self.hour = game_hours % hours_per_game_day
        
        game_days = game_hours // hours_per_game_day
        if game_days + 1 > self.day:
            # 新的一天
            self.day = game_days + 1
            self._add_event_log("System", f"Day {self.day} begins!")
            if self.game_ui:
                self.game_ui.add_message(f"Day {self.day} begins!", self.config.GREEN)
    
    def _update_pause(self, delta_time):
        # 暂停时不更新游戏逻辑
        pass
    
    def _update_game_over(self, delta_time):
        # 游戏结束状态
        pass
    
    def _render(self):
        if self.game_state == "menu":
            self._render_menu()
        
        elif self.game_state == "playing":
            self._render_game()
        
        elif self.game_state == "paused":
            self._render_game()  # 先渲染游戏背景
            self._render_pause()
        
        elif self.game_state == "game_over":
            self._render_game_over()
    
    def _render_menu(self):
        if self.main_menu:
            self.main_menu.render()
    
    def _render_game(self):
        # 渲染游戏背景
        self._render_background()
        
        # 渲染地图
        self._render_map()
        
        # 渲染动物
        self._render_animals()
        
        # 渲染玩家
        self._render_player()
        
        # 渲染UI
        if self.game_ui:
            self.game_ui.render()
    
    def _render_background(self):
        # 根据时间和天气渲染背景
        if self.weather_system:
            weather_info = self.weather_system.get_weather_info()
            weather_color = weather_info["color"]
            
            # 根据时间调整亮度
            day_factor = 1.0
            if self.hour < self.config.DAY_START_HOUR or self.hour >= self.config.NIGHT_START_HOUR:
                day_factor = 0.5
            
            # 混合颜色
            r = int(weather_color[0] * day_factor)
            g = int(weather_color[1] * day_factor)
            b = int(weather_color[2] * day_factor)
            
            self.screen.fill((r, g, b))
        else:
            self.screen.fill(self.config.DAY_COLOR)
    
    def _render_map(self):
        if not self.map_system or not self.player:
            return
        
        # 计算视口
        tile_size = self.config.TILE_SIZE
        view_width = self.config.SCREEN_WIDTH // tile_size
        view_height = self.config.SCREEN_HEIGHT // tile_size
        
        # 以玩家为中心
        start_x = max(0, self.player.x - view_width // 2)
        start_y = max(0, self.player.y - view_height // 2)
        
        end_x = min(self.map_system.width, start_x + view_width)
        end_y = min(self.map_system.height, start_y + view_height)
        
        # 渲染地图
        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                # 计算屏幕位置
                screen_x = (x - start_x) * tile_size
                screen_y = (y - start_y) * tile_size
                
                # 检查是否已探索
                if self.map_system.is_explored(x, y):
                    # 获取地形颜色
                    terrain = self.map_system.get_terrain(x, y)
                    terrain_config = self.config.TERRAIN_TYPES.get(terrain, {})
                    color = terrain_config.get("color", self.config.GRAY)
                    
                    # 根据时间调整亮度
                    day_factor = 1.0
                    if self.hour < self.config.DAY_START_HOUR or self.hour >= self.config.NIGHT_START_HOUR:
                        day_factor = 0.6
                    
                    # 混合颜色
                    r = int(color[0] * day_factor)
                    g = int(color[1] * day_factor)
                    b = int(color[2] * day_factor)
                    
                    # 绘制地形
                    pygame.draw.rect(self.screen, (r, g, b), (screen_x, screen_y, tile_size, tile_size))
                    
                    # 绘制边框
                    pygame.draw.rect(self.screen, self.config.DARK_GRAY, (screen_x, screen_y, tile_size, tile_size), 1)
                    
                    # 检查是否有资源
                    resources = self.map_system.get_resources(x, y)
                    if resources and resources["amount"] > 0:
                        # 绘制资源指示器
                        center_x = screen_x + tile_size // 2
                        center_y = screen_y + tile_size // 2
                        
                        pygame.draw.circle(self.screen, self.config.YELLOW, (center_x, center_y), 5)
                    
                    # 检查是否有建筑
                    if self.building_system:
                        building = self.building_system.get_building_at(x, y)
                        if building:
                            # 绘制建筑
                            center_x = screen_x + tile_size // 2
                            center_y = screen_y + tile_size // 2
                            
                            building_type = building["type"]
                            if building_type == "简易帐篷":
                                color = self.config.BROWN
                            elif building_type == "木屋":
                                color = self.config.DARK_BROWN
                            elif building_type == "石屋":
                                color = self.config.GRAY
                            elif building_type == "火炉":
                                color = self.config.ORANGE
                            else:
                                color = self.config.PURPLE
                            
                            pygame.draw.rect(self.screen, color, (screen_x + 5, screen_y + 5, tile_size - 10, tile_size - 10))
                else:
                    # 未探索区域
                    pygame.draw.rect(self.screen, self.config.DARK_GRAY, (screen_x, screen_y, tile_size, tile_size))
    
    def _render_animals(self):
        if not self.map_system or not self.player:
            return
        
        tile_size = self.config.TILE_SIZE
        view_width = self.config.SCREEN_WIDTH // tile_size
        view_height = self.config.SCREEN_HEIGHT // tile_size
        
        start_x = max(0, self.player.x - view_width // 2)
        start_y = max(0, self.player.y - view_height // 2)
        
        for animal in self.animals:
            if not animal.is_alive:
                continue
            
            # 检查是否在视口中
            if start_x <= animal.x < start_x + view_width and start_y <= animal.y < start_y + view_height:
                screen_x = (animal.x - start_x) * tile_size
                screen_y = (animal.y - start_y) * tile_size
                
                center_x = screen_x + tile_size // 2
                center_y = screen_y + tile_size // 2
                
                # 根据动物类型绘制不同颜色
                if animal.animal_type == "狼":
                    color = self.config.GRAY
                elif animal.animal_type == "熊":
                    color = self.config.BROWN
                elif animal.animal_type == "兔子":
                    color = self.config.WHITE
                elif animal.animal_type == "鹿":
                    color = self.config.LIGHT_GRAY
                else:
                    color = self.config.PINK
                
                # 绘制动物
                pygame.draw.circle(self.screen, color, (center_x, center_y), 10)
                
                # 绘制血条
                health_percent = animal.health / animal.max_health
                bar_width = 20
                bar_height = 4
                
                pygame.draw.rect(self.screen, self.config.RED, 
                                (center_x - bar_width // 2, center_y - 15, bar_width, bar_height))
                pygame.draw.rect(self.screen, self.config.GREEN, 
                                (center_x - bar_width // 2, center_y - 15, int(bar_width * health_percent), bar_height))
    
    def _render_player(self):
        if not self.player or not self.map_system:
            return
        
        tile_size = self.config.TILE_SIZE
        view_width = self.config.SCREEN_WIDTH // tile_size
        view_height = self.config.SCREEN_HEIGHT // tile_size
        
        start_x = max(0, self.player.x - view_width // 2)
        start_y = max(0, self.player.y - view_height // 2)
        
        # 计算玩家屏幕位置
        screen_x = (self.player.x - start_x) * tile_size
        screen_y = (self.player.y - start_y) * tile_size
        
        center_x = screen_x + tile_size // 2
        center_y = screen_y + tile_size // 2
        
        # 绘制玩家
        pygame.draw.circle(self.screen, self.config.BLUE, (center_x, center_y), 12)
        
        # 绘制玩家指示
        pygame.draw.circle(self.screen, self.config.WHITE, (center_x, center_y), 6)
    
    def _render_pause(self):
        # 渲染暂停菜单
        overlay = pygame.Surface((self.config.SCREEN_WIDTH, self.config.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(self.config.BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # 渲染暂停文本
        pause_text = self.font_title.render("Game Paused", True, self.config.WHITE)
        text_rect = pause_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, self.config.SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(pause_text, text_rect)
        
        # 渲染继续提示
        continue_text = self.font_medium.render("Press ESC to continue", True, self.config.WHITE)
        continue_rect = continue_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, self.config.SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(continue_text, continue_rect)
    
    def _render_game_over(self):
        # 渲染游戏结束画面
        self.screen.fill(self.config.BLACK)
        
        # 游戏结束文本
        game_over_text = self.font_title.render("Game Over", True, self.config.RED)
        text_rect = game_over_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, self.config.SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(game_over_text, text_rect)
        
        # 存活天数
        days_text = self.font_large.render(f"You survived {self.day} days", True, self.config.WHITE)
        days_rect = days_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, self.config.SCREEN_HEIGHT // 2))
        self.screen.blit(days_text, days_rect)
        
        # 返回菜单提示
        menu_text = self.font_medium.render("Press any key to return to menu", True, self.config.WHITE)
        menu_rect = menu_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, self.config.SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(menu_text, menu_rect)
    
    def _init_new_game(self, difficulty, save_name):
        # 初始化新游戏
        self.current_difficulty = difficulty
        self.difficulty_config = self.config.DIFFICULTIES[difficulty]
        
        # 创建存档
        save_id, message = self.database.create_save(save_name, difficulty)
        if not save_id:
            print(f"创建存档失败: {message}")
            return False
        
        self.current_save_id = save_id
        
        # 初始化游戏系统
        self.map_system = MapSystem(self.config)
        self.weather_system = WeatherSystem(self.config)
        self.building_system = BuildingSystem(self.config)
        self.crafting_system = CraftingSystem(self.config)
        
        # 初始化玩家
        starting_stats = self.difficulty_config.get("starting_stats", {
            "体温": 100,
            "饥饿": 100,
            "口渴": 100,
            "体力": 100,
            "精神": 100
        })
        starting_items = self.difficulty_config.get("starting_items", [])
        
        self.player = Player(self.config, starting_stats, starting_items)
        
        # 重置游戏时间
        self.game_time = 0.0
        self.day = 1
        self.hour = 6
        self.minute = 0
        
        # 重置动物列表
        self.animals = []
        
        # 初始化事件日志
        self.event_log = []
        self._add_event_log("System", f"Game started, difficulty: {difficulty}")
        self._add_event_log("Story", "You wake up in a harsh wilderness...")
        self._add_event_log("Story", "The cold wind cuts through your clothes.")
        self._add_event_log("Hint", "Use WASD or Arrow keys to move")
        self._add_event_log("Hint", "Press E to gather resources")
        self._add_event_log("Hint", "Press I to open inventory")
        
        # 初始化UI
        self.game_ui = GameUI(self.screen, self.config, self, self.font_small, self.font_medium, self.font_large)
        
        # 添加欢迎消息
        self.game_ui.add_message("You wake up in a harsh wilderness...", self.config.YELLOW)
        self.game_ui.add_message("The cold wind cuts through your clothes.", self.config.CYAN)
        self.game_ui.add_message("Use WASD/Arrow keys to move, E to gather, I for inventory", self.config.GREEN)
        
        # 切换到游戏状态
        self.game_state = "playing"
        
        return True
    
    def _load_game(self, save_id):
        # 加载游戏
        save_data = self.database.load_save(save_id)
        if not save_data:
            print("加载存档失败")
            return False
        
        self.current_save_id = save_id
        self.current_difficulty = save_data.get("difficulty", "普通")
        self.difficulty_config = self.config.DIFFICULTIES[self.current_difficulty]
        
        # 加载游戏时间
        self.game_time = save_data.get("game_time", 0.0)
        self.day = save_data.get("day", 1)
        self.hour = save_data.get("hour", 6)
        self.minute = save_data.get("minute", 0)
        
        # 加载地图系统
        map_data = save_data.get("map_data")
        if map_data:
            self.map_system = MapSystem(self.config)
            self.map_system.from_dict(map_data)
        else:
            self.map_system = MapSystem(self.config)
        
        # 加载天气系统
        weather_data = save_data.get("weather_data")
        if weather_data:
            self.weather_system = WeatherSystem(self.config)
            self.weather_system.from_dict(weather_data)
        else:
            self.weather_system = WeatherSystem(self.config)
        
        # 加载建造系统
        building_data = save_data.get("building_data")
        if building_data:
            self.building_system = BuildingSystem(self.config)
            self.building_system.from_dict(building_data)
        else:
            self.building_system = BuildingSystem(self.config)
        
        self.crafting_system = CraftingSystem(self.config)
        
        # 加载玩家
        player_data = save_data.get("player_data")
        if player_data:
            self.player = Player(self.config)
            self.player.from_dict(player_data)
        else:
            starting_stats = self.difficulty_config.get("starting_stats", {
                "体温": 100,
                "饥饿": 100,
                "口渴": 100,
                "体力": 100,
                "精神": 100
            })
            starting_items = self.difficulty_config.get("starting_items", [])
            self.player = Player(self.config, starting_stats, starting_items)
        
        # 加载事件日志
        self.event_log = save_data.get("event_log", [])
        
        # 重置动物列表（简化处理，不保存动物状态）
        self.animals = []
        
        # 初始化UI
        self.game_ui = GameUI(self.screen, self.config, self, self.font_small, self.font_medium, self.font_large)
        
        # 切换到游戏状态
        self.game_state = "playing"
        
        self._add_event_log("System", "Save loaded successfully")
        if self.game_ui:
            self.game_ui.add_message("Save loaded successfully!", self.config.GREEN)
        
        return True
    
    def _quick_save(self):
        # 快速保存
        if not self.current_save_id:
            self._add_event_log("System", "No save to save")
            if self.game_ui:
                self.game_ui.add_message("No save to save!", self.config.YELLOW)
            return
        
        game_state = self._get_game_state()
        self.database.save_game(self.current_save_id, game_state)
        
        self._add_event_log("System", "Game saved")
        if self.game_ui:
            self.game_ui.add_message("Game saved!", self.config.GREEN)
    
    def _quick_load(self):
        # 快速加载
        if not self.current_save_id:
            return
        
        self._load_game(self.current_save_id)
    
    def _get_game_state(self):
        # 获取当前游戏状态
        return {
            "day": self.day,
            "hour": self.hour,
            "minute": self.minute,
            "game_time": self.game_time,
            "player_data": self.player.to_dict() if self.player else None,
            "map_data": self.map_system.to_dict() if self.map_system else None,
            "inventory_data": self.player.inventory if self.player else None,
            "building_data": self.building_system.to_dict() if self.building_system else None,
            "weather_data": self.weather_system.to_dict() if self.weather_system else None,
            "event_log": self.event_log
        }
    
    def _add_event_log(self, event_type, message):
        # 添加事件日志
        log_entry = {
            "day": self.day,
            "hour": self.hour,
            "minute": self.minute,
            "type": event_type,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        
        self.event_log.append(log_entry)
        
        # 限制日志数量
        if len(self.event_log) > 100:
            self.event_log = self.event_log[-100:]
        
        # 同时保存到数据库
        if self.current_save_id:
            self.database.add_event_log(
                self.current_save_id,
                self.day,
                self.hour,
                self.minute,
                event_type,
                message
            )
    
    def _game_over(self):
        # 游戏结束
        self.game_state = "game_over"
        
        # 检查是否是硬核模式（永久死亡）
        if self.difficulty_config.get("permadeath", False):
            # 删除存档
            if self.current_save_id:
                self.database.delete_save(self.current_save_id)
                self.current_save_id = None
        
        self._add_event_log("System", "You died...")
    
    def _quit_game(self):
        # 退出游戏
        self.running = False
