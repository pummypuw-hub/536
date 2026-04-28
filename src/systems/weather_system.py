import random

class WeatherSystem:
    def __init__(self, config):
        self.config = config
        self.current_weather = "晴朗"
        self.weather_duration = 0
        self.temperature_modifier = 0
        
        # 天气变化概率
        self.weather_change_probability = {
            "晴朗": {"晴朗": 0.6, "多云": 0.3, "小雪": 0.1},
            "多云": {"晴朗": 0.2, "多云": 0.4, "小雪": 0.3, "大雪": 0.1},
            "小雪": {"多云": 0.2, "小雪": 0.5, "大雪": 0.3},
            "大雪": {"小雪": 0.3, "大雪": 0.5, "暴风雪": 0.2},
            "暴风雪": {"大雪": 0.3, "暴风雪": 0.5, "小雪": 0.2}
        }
    
    def update(self, delta_time, hour, day, difficulty_config):
        # 更新天气持续时间
        self.weather_duration += delta_time
        
        # 每小时检查天气变化
        if self.weather_duration >= 60:  # 60秒 = 1游戏小时
            self.weather_duration = 0
            self._change_weather(difficulty_config)
        
        # 根据天气和时间计算温度修正
        weather_intensity = difficulty_config.get("weather_intensity", 1.0)
        base_temp_modifier = self.config.WEATHER_TYPES[self.current_weather]["temperature_modifier"]
        
        # 夜间温度更低
        night_modifier = 0
        if hour < self.config.DAY_START_HOUR or hour >= self.config.NIGHT_START_HOUR:
            night_modifier = -5
        
        # 温度随天数增加而降低（越来越冷）
        day_modifier = -day * 0.1
        
        self.temperature_modifier = (base_temp_modifier + night_modifier + day_modifier) * weather_intensity
    
    def _change_weather(self, difficulty_config):
        # 获取当前天气的可能变化
        current_weather = self.current_weather
        possible_weathers = self.weather_change_probability.get(current_weather, {})
        
        if not possible_weathers:
            return
        
        # 根据难度调整天气变化概率
        weather_intensity = difficulty_config.get("weather_intensity", 1.0)
        
        # 调整恶劣天气的概率
        adjusted_weights = {}
        for weather, probability in possible_weathers.items():
            # 高难度下恶劣天气概率更高
            if weather in ["大雪", "暴风雪"]:
                adjusted_weights[weather] = probability * (0.5 + weather_intensity * 0.5)
            else:
                adjusted_weights[weather] = probability
        
        # 归一化权重
        total_weight = sum(adjusted_weights.values())
        if total_weight > 0:
            normalized_weights = {k: v / total_weight for k, v in adjusted_weights.items()}
        else:
            normalized_weights = possible_weathers
        
        # 随机选择新天气
        weathers = list(normalized_weights.keys())
        weights = list(normalized_weights.values())
        
        new_weather = random.choices(weathers, weights=weights, k=1)[0]
        
        # 如果天气变化，记录日志（在游戏主循环中处理）
        if new_weather != current_weather:
            self.current_weather = new_weather
    
    def get_weather_info(self):
        weather_config = self.config.WEATHER_TYPES[self.current_weather]
        return {
            "name": self.current_weather,
            "description": weather_config["description"],
            "temperature_modifier": self.temperature_modifier,
            "visibility": weather_config["visibility"],
            "movement_modifier": weather_config["movement_modifier"],
            "color": weather_config["color"]
        }
    
    def get_temperature_effect(self):
        # 根据温度修正值返回对玩家的影响
        if self.temperature_modifier <= -15:
            return "极寒", 3.0  # 极寒，体温快速下降
        elif self.temperature_modifier <= -10:
            return "严寒", 2.0  # 严寒，体温快速下降
        elif self.temperature_modifier <= -5:
            return "寒冷", 1.0  # 寒冷，体温下降
        else:
            return "温和", 0.0  # 温和，体温正常变化
    
    def to_dict(self):
        return {
            "current_weather": self.current_weather,
            "weather_duration": self.weather_duration,
            "temperature_modifier": self.temperature_modifier
        }
    
    def from_dict(self, data):
        self.current_weather = data.get("current_weather", "晴朗")
        self.weather_duration = data.get("weather_duration", 0)
        self.temperature_modifier = data.get("temperature_modifier", 0)
