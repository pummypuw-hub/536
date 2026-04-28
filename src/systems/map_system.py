import random

class MapSystem:
    def __init__(self, config, width=None, height=None):
        self.config = config
        self.width = width or config.MAP_WIDTH
        self.height = height or config.MAP_HEIGHT
        self.tiles = []
        self.explored = []
        self.resources = {}
        
        # 初始化地图
        self._generate_map()
    
    def _generate_map(self):
        # 生成随机地图
        terrain_types = list(self.config.TERRAIN_TYPES.keys())
        terrain_weights = {
            "草地": 30,
            "森林": 25,
            "雪地": 20,
            "岩石": 10,
            "湖泊": 10,
            "废弃营地": 3,
            "洞穴": 2
        }
        
        # 创建权重列表
        weights = []
        for terrain in terrain_types:
            weights.append(terrain_weights.get(terrain, 10))
        
        # 生成地图
        for y in range(self.height):
            row = []
            explored_row = []
            for x in range(self.width):
                # 随机选择地形
                terrain = random.choices(terrain_types, weights=weights, k=1)[0]
                row.append(terrain)
                explored_row.append(False)
                
                # 为有资源的地形生成资源
                if self.config.TERRAIN_TYPES[terrain]["resources"]:
                    key = (x, y)
                    self.resources[key] = {
                        "terrain": terrain,
                        "resources": self.config.TERRAIN_TYPES[terrain]["resources"],
                        "amount": random.randint(1, 5)
                    }
            
            self.tiles.append(row)
            self.explored.append(explored_row)
        
        # 确保玩家起始位置是安全的
        # 将 (0, 0) 附近的地形改为草地
        for y in range(min(3, self.height)):
            for x in range(min(3, self.width)):
                if x == 0 and y == 0:
                    self.tiles[y][x] = "草地"
                    self.explored[y][x] = True
        
        # 标记玩家起始位置周围的地形为已探索
        self._explore_area(0, 0, 2)
    
    def _explore_area(self, center_x, center_y, radius):
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                x = center_x + dx
                y = center_y + dy
                
                if 0 <= x < self.width and 0 <= y < self.height:
                    self.explored[y][x] = True
    
    def get_terrain(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.tiles[y][x]
        return None
    
    def is_explored(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.explored[y][x]
        return False
    
    def explore(self, x, y):
        if 0 <= x < self.width and 0 <= y < self.height:
            if not self.explored[y][x]:
                self.explored[y][x] = True
                return True
        return False
    
    def get_resources(self, x, y):
        key = (x, y)
        if key in self.resources:
            return self.resources[key]
        return None
    
    def collect_resources(self, x, y, amount=1):
        key = (x, y)
        if key not in self.resources:
            return False, "该位置没有可收集的资源"
        
        resource_data = self.resources[key]
        if resource_data["amount"] <= 0:
            return False, "该位置的资源已耗尽"
        
        # 收集资源
        collected = min(amount, resource_data["amount"])
        resource_data["amount"] -= collected
        
        # 如果资源耗尽，移除
        if resource_data["amount"] <= 0:
            del self.resources[key]
        
        # 返回收集到的资源类型和数量
        resources = resource_data["resources"]
        collected_resources = []
        
        for resource in resources:
            collected_resources.append({
                "name": resource,
                "amount": collected
            })
        
        return True, collected_resources
    
    def get_movement_cost(self, x, y):
        terrain = self.get_terrain(x, y)
        if terrain:
            return self.config.TERRAIN_TYPES[terrain]["movement_cost"]
        return 1.0
    
    def can_move_to(self, x, y):
        # 检查是否在地图范围内
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        
        # 检查地形是否可通行
        terrain = self.get_terrain(x, y)
        if terrain == "湖泊":
            # 湖泊不可通行
            return False
        
        return True
    
    def get_adjacent_tiles(self, x, y):
        adjacent = []
        directions = [
            (0, -1),  # 上
            (0, 1),   # 下
            (-1, 0),  # 左
            (1, 0),   # 右
            (-1, -1), # 左上
            (1, -1),  # 右上
            (-1, 1),  # 左下
            (1, 1)    # 右下
        ]
        
        for dx, dy in directions:
            nx = x + dx
            ny = y + dy
            
            if 0 <= nx < self.width and 0 <= ny < self.height:
                adjacent.append({
                    "x": nx,
                    "y": ny,
                    "terrain": self.tiles[ny][nx],
                    "explored": self.explored[ny][nx]
                })
        
        return adjacent
    
    def to_dict(self):
        return {
            "width": self.width,
            "height": self.height,
            "tiles": self.tiles,
            "explored": self.explored,
            "resources": {str(k): v for k, v in self.resources.items()}
        }
    
    def from_dict(self, data):
        self.width = data.get("width", self.config.MAP_WIDTH)
        self.height = data.get("height", self.config.MAP_HEIGHT)
        self.tiles = data.get("tiles", [])
        self.explored = data.get("explored", [])
        
        # 转换资源键从字符串到元组
        resources = data.get("resources", {})
        self.resources = {}
        for key_str, value in resources.items():
            # 解析 "(x, y)" 格式的字符串
            key_str = key_str.strip("()")
            x, y = map(int, key_str.split(","))
            self.resources[(x, y)] = value
