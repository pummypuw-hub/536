class Config:
    # 游戏窗口配置
    SCREEN_WIDTH = 1200
    SCREEN_HEIGHT = 800
    FPS = 60
    TITLE = "寒冬求生 - Winter Survival"
    
    # 颜色配置
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)
    RED = (255, 0, 0)
    GREEN = (0, 255, 0)
    BLUE = (0, 0, 255)
    YELLOW = (255, 255, 0)
    GRAY = (128, 128, 128)
    DARK_GRAY = (64, 64, 64)
    LIGHT_GRAY = (192, 192, 192)
    BROWN = (139, 69, 19)
    DARK_BROWN = (101, 67, 33)
    ORANGE = (255, 165, 0)
    CYAN = (0, 255, 255)
    PINK = (255, 192, 203)
    PURPLE = (128, 0, 128)
    
    # 天气颜色
    DAY_COLOR = (135, 206, 235)
    NIGHT_COLOR = (25, 25, 112)
    SNOW_COLOR = (200, 200, 255)
    BLIZZARD_COLOR = (150, 150, 200)
    
    # 难度配置
    DIFFICULTIES = {
        "简单": {
            "name": "简单",
            "description": "适合新手，资源丰富，威胁较少",
            "hunger_rate": 0.3,
            "thirst_rate": 0.4,
            "temperature_rate": 0.2,
            "stamina_rate": 0.5,
            "mental_rate": 0.1,
            "animal_spawn_rate": 0.3,
            "animal_damage": 0.5,
            "weather_intensity": 0.5,
            "resource_amount": 1.5,
            "crafting_speed": 1.2,
            "building_speed": 1.2,
            "starting_items": ["木材x20", "食物x10", "水x10", "工具x2"],
            "starting_stats": {
                "体温": 100,
                "饥饿": 100,
                "口渴": 100,
                "体力": 100,
                "精神": 100
            }
        },
        "普通": {
            "name": "普通",
            "description": "标准难度，平衡的游戏体验",
            "hunger_rate": 0.5,
            "thirst_rate": 0.6,
            "temperature_rate": 0.4,
            "stamina_rate": 0.7,
            "mental_rate": 0.2,
            "animal_spawn_rate": 0.5,
            "animal_damage": 1.0,
            "weather_intensity": 1.0,
            "resource_amount": 1.0,
            "crafting_speed": 1.0,
            "building_speed": 1.0,
            "starting_items": ["木材x10", "食物x5", "水x5", "工具x1"],
            "starting_stats": {
                "体温": 100,
                "饥饿": 100,
                "口渴": 100,
                "体力": 100,
                "精神": 100
            }
        },
        "困难": {
            "name": "困难",
            "description": "挑战性难度，资源稀缺，威胁更多",
            "hunger_rate": 0.7,
            "thirst_rate": 0.8,
            "temperature_rate": 0.6,
            "stamina_rate": 0.9,
            "mental_rate": 0.3,
            "animal_spawn_rate": 0.7,
            "animal_damage": 1.5,
            "weather_intensity": 1.5,
            "resource_amount": 0.7,
            "crafting_speed": 0.8,
            "building_speed": 0.8,
            "starting_items": ["木材x5", "食物x2", "水x2"],
            "starting_stats": {
                "体温": 90,
                "饥饿": 90,
                "口渴": 90,
                "体力": 90,
                "精神": 90
            }
        },
        "硬核": {
            "name": "硬核",
            "description": "极限难度，死亡即永久删除存档",
            "hunger_rate": 1.0,
            "thirst_rate": 1.2,
            "temperature_rate": 0.8,
            "stamina_rate": 1.1,
            "mental_rate": 0.5,
            "animal_spawn_rate": 0.9,
            "animal_damage": 2.0,
            "weather_intensity": 2.0,
            "resource_amount": 0.5,
            "crafting_speed": 0.6,
            "building_speed": 0.6,
            "starting_items": ["木材x3", "食物x1"],
            "starting_stats": {
                "体温": 80,
                "饥饿": 80,
                "口渴": 80,
                "体力": 80,
                "精神": 80
            },
            "permadeath": True
        }
    }
    
    # 游戏时间配置
    SECONDS_PER_MINUTE = 60
    MINUTES_PER_HOUR = 60
    HOURS_PER_DAY = 24
    DAY_START_HOUR = 6
    NIGHT_START_HOUR = 18
    
    # 游戏速度配置
    GAME_SPEEDS = {
        "暂停": 0,
        "正常": 1,
        "快速": 2,
        "极快": 5
    }
    
    # 地图配置
    MAP_WIDTH = 20
    MAP_HEIGHT = 15
    TILE_SIZE = 50
    
    # 地形类型
    TERRAIN_TYPES = {
        "草地": {"name": "草地", "color": (34, 139, 34), "movement_cost": 1.0, "resources": []},
        "森林": {"name": "森林", "color": (0, 100, 0), "movement_cost": 1.5, "resources": ["木材", "食物"]},
        "湖泊": {"name": "湖泊", "color": (0, 119, 190), "movement_cost": 3.0, "resources": ["水", "食物"]},
        "雪地": {"name": "雪地", "color": (240, 240, 240), "movement_cost": 1.2, "resources": []},
        "岩石": {"name": "岩石", "color": (105, 105, 105), "movement_cost": 2.0, "resources": ["石头"]},
        "废弃营地": {"name": "废弃营地", "color": (139, 69, 19), "movement_cost": 1.0, "resources": ["工具", "材料", "食物"]},
        "洞穴": {"name": "洞穴", "color": (47, 79, 79), "movement_cost": 1.0, "resources": ["材料", "工具"]}
    }
    
    # 物品类型
    ITEM_TYPES = {
        "木材": {"name": "木材", "description": "用于建造和生火", "stackable": True, "max_stack": 99, "weight": 0.5},
        "石头": {"name": "石头", "description": "用于制作工具和建造", "stackable": True, "max_stack": 99, "weight": 1.0},
        "食物": {"name": "食物", "description": "恢复饥饿值", "stackable": True, "max_stack": 20, "weight": 0.3, "effect": {"饥饿": 25}},
        "水": {"name": "水", "description": "恢复口渴值", "stackable": True, "max_stack": 20, "weight": 0.5, "effect": {"口渴": 30}},
        "工具": {"name": "工具", "description": "提高采集和建造效率", "stackable": False, "max_stack": 1, "weight": 1.5, "durability": 50},
        "材料": {"name": "材料", "description": "用于制作高级物品", "stackable": True, "max_stack": 50, "weight": 0.2},
        "布料": {"name": "布料", "description": "用于制作衣物和帐篷", "stackable": True, "max_stack": 20, "weight": 0.3},
        "草药": {"name": "草药", "description": "恢复精神值", "stackable": True, "max_stack": 10, "weight": 0.1, "effect": {"精神": 20}},
        "绷带": {"name": "绷带", "description": "恢复生命值", "stackable": True, "max_stack": 10, "weight": 0.1, "effect": {"健康": 30}},
        "火把": {"name": "火把", "description": "提供光照和温暖", "stackable": True, "max_stack": 5, "weight": 0.2, "burn_time": 30},
        "陷阱": {"name": "陷阱", "description": "用于捕获动物", "stackable": True, "max_stack": 5, "weight": 1.0},
        "武器": {"name": "武器", "description": "用于自卫和狩猎", "stackable": False, "max_stack": 1, "weight": 2.0, "damage": 15, "durability": 30}
    }
    
    # 建造配方
    BUILDING_RECIPES = {
        "简易帐篷": {
            "name": "简易帐篷",
            "description": "提供基本庇护",
            "materials": {"木材": 10, "布料": 5},
            "insulation": 5,
            "storage_space": 20,
            "build_time": 60
        },
        "木屋": {
            "name": "木屋",
            "description": "更好的庇护所",
            "materials": {"木材": 30, "石头": 10},
            "insulation": 15,
            "storage_space": 50,
            "build_time": 180
        },
        "石屋": {
            "name": "石屋",
            "description": "坚固的庇护所",
            "materials": {"木材": 20, "石头": 40},
            "insulation": 25,
            "storage_space": 80,
            "build_time": 300
        },
        "火炉": {
            "name": "火炉",
            "description": "提供温暖和烹饪",
            "materials": {"石头": 15, "木材": 5},
            "heat_output": 10,
            "build_time": 90
        }
    }
    
    # 制作配方
    CRAFTING_RECIPES = {
        "工具": {
            "name": "工具",
            "description": "制作工具",
            "materials": {"木材": 5, "石头": 3},
            "craft_time": 30
        },
        "火把": {
            "name": "火把",
            "description": "制作火把",
            "materials": {"木材": 3, "布料": 1},
            "craft_time": 10
        },
        "陷阱": {
            "name": "陷阱",
            "description": "制作陷阱",
            "materials": {"木材": 8, "石头": 5, "工具": 1},
            "craft_time": 60
        },
        "武器": {
            "name": "武器",
            "description": "制作武器",
            "materials": {"木材": 10, "石头": 8, "工具": 1},
            "craft_time": 90
        },
        "绷带": {
            "name": "绷带",
            "description": "制作绷带",
            "materials": {"布料": 2},
            "craft_time": 15
        }
    }
    
    # 野生动物配置
    ANIMAL_TYPES = {
        "狼": {
            "name": "狼",
            "description": "凶猛的捕食者",
            "health": 50,
            "damage": 15,
            "speed": 2.0,
            "aggressive": True,
            "drop_items": ["食物", "材料"],
            "spawn_chance": 0.3
        },
        "熊": {
            "name": "熊",
            "description": "强大的危险动物",
            "health": 100,
            "damage": 30,
            "speed": 1.5,
            "aggressive": True,
            "drop_items": ["食物", "材料", "食物"],
            "spawn_chance": 0.15
        },
        "兔子": {
            "name": "兔子",
            "description": "胆小的猎物",
            "health": 10,
            "damage": 0,
            "speed": 3.0,
            "aggressive": False,
            "drop_items": ["食物"],
            "spawn_chance": 0.4
        },
        "鹿": {
            "name": "鹿",
            "description": "机警的猎物",
            "health": 30,
            "damage": 0,
            "speed": 2.5,
            "aggressive": False,
            "drop_items": ["食物", "食物", "材料"],
            "spawn_chance": 0.25
        }
    }
    
    # 天气类型
    WEATHER_TYPES = {
        "晴朗": {
            "name": "晴朗",
            "description": "天气晴朗",
            "temperature_modifier": 0,
            "visibility": 1.0,
            "movement_modifier": 1.0,
            "color": (135, 206, 235)
        },
        "多云": {
            "name": "多云",
            "description": "多云天气",
            "temperature_modifier": -2,
            "visibility": 0.9,
            "movement_modifier": 1.0,
            "color": (169, 169, 169)
        },
        "小雪": {
            "name": "小雪",
            "description": "小雪天气",
            "temperature_modifier": -5,
            "visibility": 0.8,
            "movement_modifier": 0.9,
            "color": (200, 200, 255)
        },
        "大雪": {
            "name": "大雪",
            "description": "大雪天气",
            "temperature_modifier": -10,
            "visibility": 0.6,
            "movement_modifier": 0.7,
            "color": (180, 180, 240)
        },
        "暴风雪": {
            "name": "暴风雪",
            "description": "暴风雪天气",
            "temperature_modifier": -15,
            "visibility": 0.3,
            "movement_modifier": 0.5,
            "color": (150, 150, 200)
        }
    }
    
    def __init__(self):
        # 默认配置
        self.current_difficulty = "普通"
        self.current_game_speed = "正常"
        self.show_fps = False
        self.sound_enabled = True
        self.music_volume = 0.5
        self.sfx_volume = 0.7
        
        # 字体设置
        self.font_size_small = 16
        self.font_size_medium = 24
        self.font_size_large = 36
        self.font_size_title = 48
