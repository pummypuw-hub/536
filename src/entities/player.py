class Player:
    def __init__(self, config, starting_stats=None, starting_items=None):
        self.config = config
        
        # 玩家属性
        self.health = 100
        self.max_health = 100
        self.temperature = starting_stats.get("体温", 100) if starting_stats else 100
        self.hunger = starting_stats.get("饥饿", 100) if starting_stats else 100
        self.thirst = starting_stats.get("口渴", 100) if starting_stats else 100
        self.stamina = starting_stats.get("体力", 100) if starting_stats else 100
        self.mental = starting_stats.get("精神", 100) if starting_stats else 100
        
        # 玩家位置
        self.x = 0
        self.y = 0
        
        # 玩家背包
        self.inventory = {}
        self.max_inventory_weight = 50.0
        self.current_weight = 0.0
        
        # 玩家装备
        self.equipment = {
            "武器": None,
            "工具": None,
            "火把": None
        }
        
        # 初始化物品
        if starting_items:
            for item_str in starting_items:
                item_name, count = self._parse_item_string(item_str)
                self.add_item(item_name, count)
        
        # 玩家状态
        self.is_sleeping = False
        self.is_eating = False
        self.is_drinking = False
        self.is_crafting = False
        self.is_building = False
        self.is_fighting = False
        
        # 状态效果
        self.status_effects = []
        
        # 经验和技能
        self.experience = 0
        self.level = 1
        self.skills = {
            "采集": 0,
            "建造": 0,
            "战斗": 0,
            "生存": 0
        }
    
    def _parse_item_string(self, item_str):
        # 解析像 "木材x20" 这样的字符串
        if "x" in item_str:
            parts = item_str.split("x")
            item_name = parts[0].strip()
            count = int(parts[1].strip())
        else:
            item_name = item_str.strip()
            count = 1
        return item_name, count
    
    def update(self, delta_time, difficulty_config, weather_modifier=0):
        # 根据难度配置更新属性
        hunger_rate = difficulty_config.get("hunger_rate", 0.5)
        thirst_rate = difficulty_config.get("thirst_rate", 0.6)
        temperature_rate = difficulty_config.get("temperature_rate", 0.4)
        stamina_rate = difficulty_config.get("stamina_rate", 0.7)
        mental_rate = difficulty_config.get("mental_rate", 0.2)
        
        # 更新饥饿值
        self.hunger -= hunger_rate * delta_time
        if self.hunger < 0:
            self.hunger = 0
            self.health -= 0.5 * delta_time
        
        # 更新口渴值
        self.thirst -= thirst_rate * delta_time
        if self.thirst < 0:
            self.thirst = 0
            self.health -= 0.8 * delta_time
        
        # 更新体温（受天气影响）
        base_temp_loss = temperature_rate * delta_time
        weather_temp_loss = weather_modifier * delta_time
        self.temperature -= (base_temp_loss + weather_temp_loss)
        
        # 检查是否在庇护所或有火炉
        # 这里简化处理，实际游戏中需要检查位置
        if self.temperature < 0:
            self.temperature = 0
            self.health -= 1.0 * delta_time
        
        # 恢复体力（如果没有消耗）
        if not self.is_fighting and not self.is_crafting and not self.is_building:
            self.stamina = min(self.stamina + stamina_rate * delta_time * 0.5, 100)
        
        # 更新精神值
        # 精神值受多种因素影响，这里简化处理
        if self.health < 30 or self.hunger < 30 or self.thirst < 30 or self.temperature < 30:
            self.mental -= mental_rate * delta_time
        else:
            # 休息时恢复精神值
            if self.is_sleeping:
                self.mental = min(self.mental + mental_rate * delta_time * 2, 100)
            else:
                self.mental = min(self.mental + mental_rate * delta_time * 0.1, 100)
        
        if self.mental < 0:
            self.mental = 0
            # 精神值过低会影响健康
            self.health -= 0.3 * delta_time
        
        # 更新状态效果
        self._update_status_effects(delta_time)
    
    def _update_status_effects(self, delta_time):
        # 这里可以实现状态效果系统，如中毒、燃烧等
        pass
    
    def add_item(self, item_name, count=1):
        # 检查物品是否存在于配置中
        item_config = self.config.ITEM_TYPES.get(item_name)
        if not item_config:
            return False, f"物品 {item_name} 不存在"
        
        # 检查重量
        item_weight = item_config.get("weight", 0.5)
        total_weight = item_weight * count
        
        if self.current_weight + total_weight > self.max_inventory_weight:
            return False, "背包已满"
        
        # 可堆叠物品
        if item_config.get("stackable", True):
            if item_name in self.inventory:
                current_count = self.inventory[item_name]
                max_stack = item_config.get("max_stack", 99)
                
                # 检查是否能全部放入
                if current_count + count <= max_stack:
                    self.inventory[item_name] += count
                    self.current_weight += total_weight
                    return True, f"成功添加 {count} 个 {item_name}"
                else:
                    # 计算能放入的数量
                    can_add = max_stack - current_count
                    remaining = count - can_add
                    self.inventory[item_name] = max_stack
                    self.current_weight += item_weight * can_add
                    
                    if remaining > 0:
                        return False, f"只能添加 {can_add} 个 {item_name}，背包空间不足"
                    return True, f"成功添加 {can_add} 个 {item_name}"
            else:
                max_stack = item_config.get("max_stack", 99)
                if count > max_stack:
                    self.inventory[item_name] = max_stack
                    self.current_weight += item_weight * max_stack
                    return False, f"只能添加 {max_stack} 个 {item_name}，超出堆叠上限"
                else:
                    self.inventory[item_name] = count
                    self.current_weight += total_weight
                    return True, f"成功添加 {count} 个 {item_name}"
        else:
            # 不可堆叠物品
            if item_name in self.inventory:
                return False, f"物品 {item_name} 已存在，不可堆叠"
            else:
                self.inventory[item_name] = 1
                self.current_weight += total_weight
                return True, f"成功添加 {item_name}"
    
    def remove_item(self, item_name, count=1):
        if item_name not in self.inventory:
            return False, f"物品 {item_name} 不在背包中"
        
        current_count = self.inventory[item_name]
        if current_count < count:
            return False, f"背包中只有 {current_count} 个 {item_name}"
        
        # 检查物品配置
        item_config = self.config.ITEM_TYPES.get(item_name)
        if not item_config:
            return False, f"物品 {item_name} 不存在"
        
        item_weight = item_config.get("weight", 0.5)
        
        if current_count == count:
            del self.inventory[item_name]
        else:
            self.inventory[item_name] -= count
        
        self.current_weight -= item_weight * count
        return True, f"成功移除 {count} 个 {item_name}"
    
    def use_item(self, item_name):
        if item_name not in self.inventory:
            return False, f"物品 {item_name} 不在背包中"
        
        # 检查物品配置
        item_config = self.config.ITEM_TYPES.get(item_name)
        if not item_config:
            return False, f"物品 {item_name} 不存在"
        
        # 检查是否有使用效果
        effects = item_config.get("effects")
        if not effects:
            return False, f"物品 {item_name} 不能直接使用"
        
        # 应用效果
        for stat, value in effects.items():
            if stat == "饥饿":
                self.hunger = min(self.hunger + value, 100)
            elif stat == "口渴":
                self.thirst = min(self.thirst + value, 100)
            elif stat == "精神":
                self.mental = min(self.mental + value, 100)
            elif stat == "健康":
                self.health = min(self.health + value, self.max_health)
        
        # 移除物品
        success, message = self.remove_item(item_name, 1)
        if not success:
            return False, message
        
        return True, f"成功使用 {item_name}"
    
    def equip_item(self, item_name, slot):
        if item_name not in self.inventory:
            return False, f"物品 {item_name} 不在背包中"
        
        # 检查物品是否适合该槽位
        item_config = self.config.ITEM_TYPES.get(item_name)
        if not item_config:
            return False, f"物品 {item_name} 不存在"
        
        item_type = item_config.get("type")
        
        # 简单的槽位匹配
        if slot == "武器" and item_name == "武器":
            pass
        elif slot == "工具" and item_name == "工具":
            pass
        elif slot == "火把" and item_name == "火把":
            pass
        else:
            return False, f"物品 {item_name} 不能装备到 {slot} 槽位"
        
        # 卸下当前装备
        if self.equipment[slot]:
            # 将装备放回背包
            old_item = self.equipment[slot]
            success, message = self.add_item(old_item)
            if not success:
                return False, f"无法卸下当前装备：{message}"
        
        # 装备新物品
        self.equipment[slot] = item_name
        
        # 从背包中移除
        success, message = self.remove_item(item_name, 1)
        if not success:
            return False, message
        
        return True, f"成功装备 {item_name} 到 {slot}"
    
    def move(self, dx, dy, terrain_cost=1.0):
        # 计算移动消耗的体力
        stamina_cost = 2.0 * terrain_cost
        
        # 检查是否有足够的体力
        if self.stamina < stamina_cost:
            return False, "体力不足，无法移动"
        
        # 消耗体力
        self.stamina -= stamina_cost
        
        # 更新位置
        self.x += dx
        self.y += dy
        
        return True, f"移动到 ({self.x}, {self.y})"
    
    def sleep(self):
        if self.is_sleeping:
            return False, "已经在睡觉了"
        
        # 检查是否可以睡觉（需要庇护所或安全的地方）
        # 这里简化处理，直接允许睡觉
        self.is_sleeping = True
        
        # 恢复效果
        self.health = min(self.health + 10, self.max_health)
        self.stamina = 100
        self.mental = min(self.mental + 15, 100)
        
        return True, "开始睡觉，恢复体力和精神"
    
    def wake_up(self):
        if not self.is_sleeping:
            return False, "没有在睡觉"
        
        self.is_sleeping = False
        return True, "醒来了"
    
    def is_dead(self):
        return self.health <= 0
    
    def get_stats(self):
        return {
            "健康": self.health,
            "最大健康": self.max_health,
            "体温": self.temperature,
            "饥饿": self.hunger,
            "口渴": self.thirst,
            "体力": self.stamina,
            "精神": self.mental,
            "位置": (self.x, self.y),
            "背包": self.inventory.copy(),
            "装备": self.equipment.copy(),
            "当前重量": self.current_weight,
            "最大重量": self.max_inventory_weight
        }
    
    def to_dict(self):
        return {
            "health": self.health,
            "max_health": self.max_health,
            "temperature": self.temperature,
            "hunger": self.hunger,
            "thirst": self.thirst,
            "stamina": self.stamina,
            "mental": self.mental,
            "x": self.x,
            "y": self.y,
            "inventory": self.inventory,
            "max_inventory_weight": self.max_inventory_weight,
            "current_weight": self.current_weight,
            "equipment": self.equipment,
            "is_sleeping": self.is_sleeping,
            "experience": self.experience,
            "level": self.level,
            "skills": self.skills
        }
    
    def from_dict(self, data):
        self.health = data.get("health", 100)
        self.max_health = data.get("max_health", 100)
        self.temperature = data.get("temperature", 100)
        self.hunger = data.get("hunger", 100)
        self.thirst = data.get("thirst", 100)
        self.stamina = data.get("stamina", 100)
        self.mental = data.get("mental", 100)
        self.x = data.get("x", 0)
        self.y = data.get("y", 0)
        self.inventory = data.get("inventory", {})
        self.max_inventory_weight = data.get("max_inventory_weight", 50.0)
        self.current_weight = data.get("current_weight", 0.0)
        self.equipment = data.get("equipment", {
            "武器": None,
            "工具": None,
            "火把": None
        })
        self.is_sleeping = data.get("is_sleeping", False)
        self.experience = data.get("experience", 0)
        self.level = data.get("level", 1)
        self.skills = data.get("skills", {
            "采集": 0,
            "建造": 0,
            "战斗": 0,
            "生存": 0
        })
