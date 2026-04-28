import random

class Animal:
    def __init__(self, animal_type, x, y, config):
        self.config = config
        self.animal_type = animal_type
        self.x = x
        self.y = y
        
        # 获取动物配置
        animal_config = config.ANIMAL_TYPES.get(animal_type, {})
        
        self.health = animal_config.get("health", 50)
        self.max_health = animal_config.get("health", 50)
        self.damage = animal_config.get("damage", 10)
        self.speed = animal_config.get("speed", 1.0)
        self.is_aggressive = animal_config.get("aggressive", False)
        self.drop_items = animal_config.get("drop_items", [])
        self.spawn_chance = animal_config.get("spawn_chance", 0.3)
        
        # 状态
        self.is_alive = True
        self.is_chasing = False
        self.target_x = x
        self.target_y = y
    
    def update(self, delta_time, player_x, player_y, map_system, difficulty_config):
        if not self.is_alive:
            return
        
        # 检查是否发现玩家
        distance_to_player = self._get_distance(player_x, player_y)
        animal_damage = difficulty_config.get("animal_damage", 1.0)
        
        if self.is_aggressive:
            # 攻击性动物会追逐玩家
            if distance_to_player < 5:
                self.is_chasing = True
                self.target_x = player_x
                self.target_y = player_y
            else:
                self.is_chasing = False
        else:
            # 非攻击性动物会逃离玩家
            if distance_to_player < 3:
                self._flee_from(player_x, player_y)
        
        # 移动
        if self.is_chasing or self.target_x != self.x or self.target_y != self.y:
            self._move_towards_target(map_system)
        
        # 检查是否攻击玩家
        if self.is_aggressive and distance_to_player < 1.5:
            return self._attack_player(animal_damage)
        
        return None
    
    def _get_distance(self, target_x, target_y):
        return ((self.x - target_x) ** 2 + (self.y - target_y) ** 2) ** 0.5
    
    def _flee_from(self, player_x, player_y):
        # 逃离玩家
        dx = self.x - player_x
        dy = self.y - player_y
        
        # 归一化方向
        length = (dx ** 2 + dy ** 2) ** 0.5
        if length > 0:
            dx /= length
            dy /= length
        
        # 设置逃离目标
        self.target_x = int(self.x + dx * 3)
        self.target_y = int(self.y + dy * 3)
    
    def _move_towards_target(self, map_system):
        # 简单的移动逻辑
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        
        # 每次移动一格
        if abs(dx) > 0:
            new_x = self.x + (1 if dx > 0 else -1)
            if map_system.can_move_to(new_x, self.y):
                self.x = new_x
        
        if abs(dy) > 0:
            new_y = self.y + (1 if dy > 0 else -1)
            if map_system.can_move_to(self.x, new_y):
                self.y = new_y
    
    def _attack_player(self, damage_multiplier):
        # 攻击玩家
        actual_damage = int(self.damage * damage_multiplier)
        return {
            "type": "attack",
            "damage": actual_damage,
            "animal_type": self.animal_type
        }
    
    def take_damage(self, damage):
        if not self.is_alive:
            return False, "动物已经死亡"
        
        self.health -= damage
        
        if self.health <= 0:
            self.health = 0
            self.is_alive = False
            return True, "动物已被击杀"
        
        # 受伤的动物可能会逃跑或反击
        if self.is_aggressive:
            self.is_chasing = True
        else:
            self.is_chasing = False
        
        return False, f"动物受到 {damage} 点伤害"
    
    def get_drop_items(self):
        if not self.is_alive:
            # 返回掉落物品
            drops = []
            for item in self.drop_items:
                # 随机决定是否掉落
                if random.random() < 0.8:  # 80% 掉落概率
                    drops.append(item)
            return drops
        return []
    
    def to_dict(self):
        return {
            "animal_type": self.animal_type,
            "x": self.x,
            "y": self.y,
            "health": self.health,
            "max_health": self.max_health,
            "damage": self.damage,
            "speed": self.speed,
            "is_aggressive": self.is_aggressive,
            "is_alive": self.is_alive,
            "is_chasing": self.is_chasing,
            "target_x": self.target_x,
            "target_y": self.target_y
        }
    
    def from_dict(self, data):
        self.animal_type = data.get("animal_type", "狼")
        self.x = data.get("x", 0)
        self.y = data.get("y", 0)
        self.health = data.get("health", 50)
        self.max_health = data.get("max_health", 50)
        self.damage = data.get("damage", 10)
        self.speed = data.get("speed", 1.0)
        self.is_aggressive = data.get("is_aggressive", False)
        self.is_alive = data.get("is_alive", True)
        self.is_chasing = data.get("is_chasing", False)
        self.target_x = data.get("target_x", self.x)
        self.target_y = data.get("target_y", self.y)
