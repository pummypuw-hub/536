import random

class BuildingSystem:
    def __init__(self, config):
        self.config = config
        self.buildings = []
    
    def can_build(self, building_type, player_inventory, difficulty_config):
        # 检查建造配方
        recipe = self.config.BUILDING_RECIPES.get(building_type)
        if not recipe:
            return False, f"未知的建筑类型: {building_type}"
        
        # 检查材料是否足够
        materials = recipe.get("materials", {})
        for material, amount in materials.items():
            if material not in player_inventory or player_inventory[material] < amount:
                return False, f"材料不足: 需要 {amount} 个 {material}"
        
        # 检查建造速度（根据难度）
        build_time = recipe.get("build_time", 60)
        building_speed = difficulty_config.get("building_speed", 1.0)
        actual_build_time = build_time / building_speed
        
        return True, {
            "recipe": recipe,
            "build_time": actual_build_time
        }
    
    def start_building(self, building_type, x, y, player_inventory, difficulty_config):
        # 检查是否可以建造
        can_build_result, result_data = self.can_build(building_type, player_inventory, difficulty_config)
        if not can_build_result:
            return False, result_data
        
        # 消耗材料
        recipe = result_data["recipe"]
        materials = recipe.get("materials", {})
        
        for material, amount in materials.items():
            player_inventory[material] -= amount
            if player_inventory[material] <= 0:
                del player_inventory[material]
        
        # 创建建筑
        building = {
            "type": building_type,
            "x": x,
            "y": y,
            "level": 1,
            "health": 100,
            "max_health": 100,
            "is_complete": True,  # 简化处理，立即完成
            "insulation": recipe.get("insulation", 0),
            "storage_space": recipe.get("storage_space", 0),
            "heat_output": recipe.get("heat_output", 0)
        }
        
        self.buildings.append(building)
        
        return True, f"成功建造 {building_type}"
    
    def get_building_at(self, x, y):
        for building in self.buildings:
            if building["x"] == x and building["y"] == y:
                return building
        return None
    
    def get_nearby_buildings(self, x, y, radius=2):
        nearby = []
        for building in self.buildings:
            dx = abs(building["x"] - x)
            dy = abs(building["y"] - y)
            if dx <= radius and dy <= radius:
                nearby.append(building)
        return nearby
    
    def get_insulation_bonus(self, x, y):
        # 计算附近建筑的隔热加成
        total_insulation = 0
        
        # 检查当前位置是否有建筑
        building_at_position = self.get_building_at(x, y)
        if building_at_position:
            total_insulation += building_at_position.get("insulation", 0)
        
        # 检查附近建筑
        nearby_buildings = self.get_nearby_buildings(x, y, radius=1)
        for building in nearby_buildings:
            if building["type"] == "火炉":
                total_insulation += building.get("heat_output", 0)
        
        return total_insulation
    
    def to_dict(self):
        return {
            "buildings": self.buildings
        }
    
    def from_dict(self, data):
        self.buildings = data.get("buildings", [])


class CraftingSystem:
    def __init__(self, config):
        self.config = config
    
    def can_craft(self, item_name, player_inventory, difficulty_config):
        # 检查制作配方
        recipe = self.config.CRAFTING_RECIPES.get(item_name)
        if not recipe:
            return False, f"未知的物品类型: {item_name}"
        
        # 检查材料是否足够
        materials = recipe.get("materials", {})
        for material, amount in materials.items():
            if material not in player_inventory or player_inventory[material] < amount:
                return False, f"材料不足: 需要 {amount} 个 {material}"
        
        # 检查制作速度（根据难度）
        craft_time = recipe.get("craft_time", 30)
        crafting_speed = difficulty_config.get("crafting_speed", 1.0)
        actual_craft_time = craft_time / crafting_speed
        
        return True, {
            "recipe": recipe,
            "craft_time": actual_craft_time
        }
    
    def craft(self, item_name, player_inventory, difficulty_config):
        # 检查是否可以制作
        can_craft_result, result_data = self.can_craft(item_name, player_inventory, difficulty_config)
        if not can_craft_result:
            return False, result_data
        
        # 消耗材料
        recipe = result_data["recipe"]
        materials = recipe.get("materials", {})
        
        for material, amount in materials.items():
            player_inventory[material] -= amount
            if player_inventory[material] <= 0:
                del player_inventory[material]
        
        # 返回制作成功的物品
        return True, {
            "item_name": item_name,
            "amount": 1
        }
    
    def get_all_recipes(self):
        # 返回所有可用的制作配方
        recipes = []
        for item_name, recipe in self.config.CRAFTING_RECIPES.items():
            recipes.append({
                "name": item_name,
                "recipe": recipe
            })
        return recipes
