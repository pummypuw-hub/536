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
        
        # 菜单状态
        self.menu_state = "main"  # main, new_game, load_game, difficulty
        
        # 选中的难度
        self.selected_difficulty = "普通"
        self.save_name = ""
        
        # 选中的存档
        self.selected_save_index = 0
        self.saves_list = []
        
        # 按钮
        self.buttons = {}
        
        # 动画效果
        self.animation_frame = 0
        
        # 雪花效果
        self.snowflakes = []
        self._init_snowflakes()
    
    def _init_snowflakes(self):
        # 初始化雪花
        import random
        for _ in range(50):
            self.snowflakes.append({
                "x": random.randint(0, self.config.SCREEN_WIDTH),
                "y": random.randint(0, self.config.SCREEN_HEIGHT),
                "speed": random.uniform(0.5, 2.0),
                "size": random.randint(2, 4)
            })
    
    def update(self, delta_time):
        # 更新动画
        self.animation_frame += delta_time
        
        # 更新雪花
        import random
        for snowflake in self.snowflakes:
            snowflake["y"] += snowflake["speed"]
            snowflake["x"] += random.uniform(-0.5, 0.5)
            
            if snowflake["y"] > self.config.SCREEN_HEIGHT:
                snowflake["y"] = 0
                snowflake["x"] = random.randint(0, self.config.SCREEN_WIDTH)
    
    def render(self):
        # 渲染背景
        self._render_background()
        
        # 渲染雪花
        self._render_snowflakes()
        
        # 根据菜单状态渲染不同内容
        if self.menu_state == "main":
            self._render_main_menu()
        elif self.menu_state == "new_game":
            self._render_new_game_menu()
        elif self.menu_state == "load_game":
            self._render_load_game_menu()
        elif self.menu_state == "difficulty":
            self._render_difficulty_menu()
        
        # 处理输入
        self._handle_input()
    
    def _render_background(self):
        # 渲染渐变背景
        import math
        gradient = pygame.Surface((self.config.SCREEN_WIDTH, self.config.SCREEN_HEIGHT))
        
        for y in range(self.config.SCREEN_HEIGHT):
            # 从深蓝色到浅蓝色的渐变
            ratio = y / self.config.SCREEN_HEIGHT
            r = int(25 + ratio * 50)
            g = int(25 + ratio * 50)
            b = int(112 + ratio * 50)
            
            pygame.draw.line(gradient, (r, g, b), (0, y), (self.config.SCREEN_WIDTH, y))
        
        self.screen.blit(gradient, (0, 0))
    
    def _render_snowflakes(self):
        # 渲染雪花
        for snowflake in self.snowflakes:
            pygame.draw.circle(
                self.screen, 
                self.config.WHITE, 
                (int(snowflake["x"]), int(snowflake["y"])), 
                snowflake["size"]
            )
    
    def _get_font(self, size):
        # 安全获取字体
        try:
            # 尝试使用系统中文字体
            chinese_fonts = ["simhei", "msyh", "simsun", "SimHei", "Microsoft YaHei"]
            for font_name in chinese_fonts:
                try:
                    return pygame.font.SysFont(font_name, size)
                except:
                    continue
            # 如果中文字体都不可用，使用默认字体
            return pygame.font.Font(None, size)
        except:
            # 任何错误都使用默认字体
            return pygame.font.Font(None, size)
    
    def _render_main_menu(self):
        # 渲染标题
        title_font = self._get_font(64)
        title_text = title_font.render("寒冬求生", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        subtitle_font = self._get_font(32)
        subtitle_text = subtitle_font.render("Winter Survival", True, self.config.LIGHT_GRAY)
        subtitle_rect = subtitle_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 200))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # 渲染菜单按钮
        button_font = self._get_font(36)
        
        buttons = [
            ("新游戏", 350, "new_game"),
            ("加载游戏", 420, "load_game"),
            ("退出游戏", 490, "quit")
        ]
        
        mouse_pos = pygame.mouse.get_pos()
        
        for text, y, action in buttons:
            button_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, y, 300, 50)
            
            # 检查鼠标是否悬停
            is_hovered = button_rect.collidepoint(mouse_pos)
            
            # 绘制按钮背景
            if is_hovered:
                pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, button_rect)
            else:
                pygame.draw.rect(self.screen, self.config.DARK_GRAY, button_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, button_rect, 2)
            
            # 绘制按钮文字
            text_surface = button_font.render(text, True, self.config.WHITE)
            text_rect = text_surface.get_rect(center=button_rect.center)
            self.screen.blit(text_surface, text_rect)
            
            # 保存按钮信息
            self.buttons[action] = button_rect
    
    def _render_new_game_menu(self):
        # 渲染标题
        title_font = self._get_font(48)
        title_text = title_font.render("创建新游戏", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # 渲染存档名称输入
        input_font = self._get_font(28)
        
        # 标签
        label_text = input_font.render("存档名称:", True, self.config.WHITE)
        label_rect = label_text.get_rect(center=(self.config.SCREEN_WIDTH // 2 - 100, 200))
        self.screen.blit(label_text, label_rect)
        
        # 输入框
        input_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2, 180, 300, 40)
        pygame.draw.rect(self.screen, self.config.DARK_GRAY, input_rect)
        pygame.draw.rect(self.screen, self.config.WHITE, input_rect, 2)
        
        # 输入的文字
        name_text = input_font.render(self.save_name if self.save_name else "点击输入...", True, 
                                        self.config.WHITE if self.save_name else self.config.LIGHT_GRAY)
        name_rect = name_text.get_rect(midleft=(input_rect.x + 10, input_rect.centery))
        self.screen.blit(name_text, name_rect)
        
        # 渲染难度选择
        difficulty_title = input_font.render("选择难度:", True, self.config.WHITE)
        difficulty_rect = difficulty_title.get_rect(center=(self.config.SCREEN_WIDTH // 2, 280))
        self.screen.blit(difficulty_title, difficulty_rect)
        
        # 难度按钮
        mouse_pos = pygame.mouse.get_pos()
        difficulties = list(self.config.DIFFICULTIES.keys())
        
        for i, difficulty in enumerate(difficulties):
            x = self.config.SCREEN_WIDTH // 2 - 300 + i * 160
            y = 320
            button_rect = pygame.Rect(x, y, 150, 60)
            
            is_selected = difficulty == self.selected_difficulty
            is_hovered = button_rect.collidepoint(mouse_pos)
            
            # 绘制按钮
            if is_selected:
                pygame.draw.rect(self.screen, self.config.GREEN, button_rect)
            elif is_hovered:
                pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, button_rect)
            else:
                pygame.draw.rect(self.screen, self.config.DARK_GRAY, button_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, button_rect, 2)
            
            # 难度名称
            name_text = input_font.render(difficulty, True, self.config.WHITE)
            name_rect = name_text.get_rect(center=(button_rect.centerx, button_rect.centery - 10))
            self.screen.blit(name_text, name_rect)
            
            # 难度描述
            desc_font = self._get_font(16)
            desc_text = desc_font.render(self.config.DIFFICULTIES[difficulty]["description"], True, self.config.LIGHT_GRAY)
            desc_rect = desc_text.get_rect(center=(button_rect.centerx, button_rect.centery + 15))
            self.screen.blit(desc_text, desc_rect)
            
            # 保存按钮信息
            self.buttons[f"difficulty_{difficulty}"] = button_rect
        
        # 开始游戏和返回按钮
        button_font = self._get_font(32)
        
        # 开始游戏按钮
        start_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, 450, 300, 50)
        is_hovered = start_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            pygame.draw.rect(self.screen, self.config.GREEN, start_rect)
        else:
            pygame.draw.rect(self.screen, self.config.DARK_GRAY, start_rect)
        
        pygame.draw.rect(self.screen, self.config.WHITE, start_rect, 2)
        
        start_text = button_font.render("开始游戏", True, self.config.WHITE)
        start_text_rect = start_text.get_rect(center=start_rect.center)
        self.screen.blit(start_text, start_text_rect)
        
        self.buttons["start_game"] = start_rect
        
        # 返回按钮
        back_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, 520, 300, 50)
        is_hovered = back_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, back_rect)
        else:
            pygame.draw.rect(self.screen, self.config.DARK_GRAY, back_rect)
        
        pygame.draw.rect(self.screen, self.config.WHITE, back_rect, 2)
        
        back_text = button_font.render("返回主菜单", True, self.config.WHITE)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)
        
        self.buttons["back_to_main"] = back_rect
    
    def _render_load_game_menu(self):
        # 渲染标题
        title_font = self._get_font(48)
        title_text = title_font.render("加载游戏", True, self.config.WHITE)
        title_rect = title_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # 获取存档列表
        self.saves_list = self.database.get_all_saves()
        
        # 渲染存档列表
        list_font = self._get_font(24)
        mouse_pos = pygame.mouse.get_pos()
        
        if not self.saves_list:
            # 没有存档
            no_saves_text = list_font.render("没有可用的存档", True, self.config.LIGHT_GRAY)
            no_saves_rect = no_saves_text.get_rect(center=(self.config.SCREEN_WIDTH // 2, 300))
            self.screen.blit(no_saves_text, no_saves_rect)
        else:
            # 渲染存档列表
            for i, save in enumerate(self.saves_list[:8]):  # 最多显示8个存档
                y = 200 + i * 60
                button_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 300, y, 600, 50)
                
                is_selected = i == self.selected_save_index
                is_hovered = button_rect.collidepoint(mouse_pos)
                
                # 绘制背景
                if is_selected:
                    pygame.draw.rect(self.screen, self.config.BLUE, button_rect)
                elif is_hovered:
                    pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, button_rect)
                else:
                    pygame.draw.rect(self.screen, self.config.DARK_GRAY, button_rect)
                
                pygame.draw.rect(self.screen, self.config.WHITE, button_rect, 2)
                
                # 存档信息
                save_id, name, difficulty, day, created_at, updated_at = save
                
                # 存档名称
                name_text = list_font.render(f"名称: {name}", True, self.config.WHITE)
                name_rect = name_text.get_rect(midleft=(button_rect.x + 20, button_rect.centery - 10))
                self.screen.blit(name_text, name_rect)
                
                # 难度和天数
                info_text = list_font.render(f"难度: {difficulty} | 存活天数: {day}", True, self.config.LIGHT_GRAY)
                info_rect = info_text.get_rect(midleft=(button_rect.x + 20, button_rect.centery + 10))
                self.screen.blit(info_text, info_rect)
                
                # 保存按钮信息
                self.buttons[f"save_{i}"] = button_rect
        
        # 加载和返回按钮
        button_font = self._get_font(32)
        
        # 加载按钮
        if self.saves_list:
            load_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, 700, 300, 50)
            is_hovered = load_rect.collidepoint(mouse_pos)
            
            if is_hovered:
                pygame.draw.rect(self.screen, self.config.GREEN, load_rect)
            else:
                pygame.draw.rect(self.screen, self.config.DARK_GRAY, load_rect)
            
            pygame.draw.rect(self.screen, self.config.WHITE, load_rect, 2)
            
            load_text = button_font.render("加载存档", True, self.config.WHITE)
            load_text_rect = load_text.get_rect(center=load_rect.center)
            self.screen.blit(load_text, load_text_rect)
            
            self.buttons["load_save"] = load_rect
        
        # 返回按钮
        back_rect = pygame.Rect(self.config.SCREEN_WIDTH // 2 - 150, 770 if self.saves_list else 400, 300, 50)
        is_hovered = back_rect.collidepoint(mouse_pos)
        
        if is_hovered:
            pygame.draw.rect(self.screen, self.config.LIGHT_GRAY, back_rect)
        else:
            pygame.draw.rect(self.screen, self.config.DARK_GRAY, back_rect)
        
        pygame.draw.rect(self.screen, self.config.WHITE, back_rect, 2)
        
        back_text = button_font.render("返回主菜单", True, self.config.WHITE)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        self.screen.blit(back_text, back_text_rect)
        
        self.buttons["back_to_main"] = back_rect
    
    def _render_difficulty_menu(self):
        # 这个方法暂时不需要，因为难度选择已经在新游戏菜单中
        pass
    
    def _handle_input(self):
        # 处理鼠标点击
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
                    # 处理输入框
                    if event.key == pygame.K_BACKSPACE:
                        self.save_name = self.save_name[:-1]
                    elif event.key == pygame.K_RETURN:
                        # 开始游戏
                        self._start_new_game()
                    else:
                        # 限制名称长度
                        if len(self.save_name) < 20:
                            self.save_name += event.unicode
    
    def _handle_main_menu_click(self, mouse_pos):
        # 处理主菜单点击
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
        # 处理新游戏菜单点击
        for action, rect in self.buttons.items():
            if rect.collidepoint(mouse_pos):
                if action.startswith("difficulty_"):
                    # 选择难度
                    difficulty = action.replace("difficulty_", "")
                    self.selected_difficulty = difficulty
                elif action == "start_game":
                    # 开始游戏
                    self._start_new_game()
                elif action == "back_to_main":
                    # 返回主菜单
                    self.menu_state = "main"
                break
    
    def _handle_load_game_click(self, mouse_pos):
        # 处理加载游戏菜单点击
        for action, rect in self.buttons.items():
            if rect.collidepoint(mouse_pos):
                if action.startswith("save_"):
                    # 选择存档
                    index = int(action.replace("save_", ""))
                    self.selected_save_index = index
                elif action == "load_save":
                    # 加载存档
                    self._load_selected_save()
                elif action == "back_to_main":
                    # 返回主菜单
                    self.menu_state = "main"
                break
    
    def _start_new_game(self):
        # 开始新游戏
        if not self.save_name:
            # 使用默认名称
            import time
            self.save_name = f"存档_{int(time.time())}"
        
        success = self.start_new_game_callback(self.selected_difficulty, self.save_name)
        if not success:
            print("创建游戏失败")
    
    def _load_selected_save(self):
        # 加载选中的存档
        if self.saves_list and 0 <= self.selected_save_index < len(self.saves_list):
            save = self.saves_list[self.selected_save_index]
            save_id = save[0]
            self.load_game_callback(save_id)
