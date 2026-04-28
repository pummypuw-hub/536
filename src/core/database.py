import sqlite3
import os
import json
from datetime import datetime

class Database:
    def __init__(self, db_path="data/game.db"):
        self.db_path = db_path
        self._ensure_data_directory()
        self._init_database()
    
    def _ensure_data_directory(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _init_database(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建存档表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS saves (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                day INTEGER DEFAULT 1,
                hour INTEGER DEFAULT 6,
                minute INTEGER DEFAULT 0,
                player_data TEXT,
                map_data TEXT,
                inventory_data TEXT,
                building_data TEXT,
                weather_data TEXT,
                event_log TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                game_time REAL DEFAULT 0
            )
        ''')
        
        # 创建物品数据库表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                description TEXT,
                type TEXT NOT NULL,
                stackable INTEGER DEFAULT 1,
                max_stack INTEGER DEFAULT 99,
                weight REAL DEFAULT 0.0,
                durability INTEGER DEFAULT 0,
                effects TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 创建地图状态表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS map_states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                save_id INTEGER NOT NULL,
                x INTEGER NOT NULL,
                y INTEGER NOT NULL,
                terrain TEXT NOT NULL,
                explored INTEGER DEFAULT 0,
                has_resources INTEGER DEFAULT 1,
                resources TEXT,
                FOREIGN KEY (save_id) REFERENCES saves (id)
            )
        ''')
        
        # 创建事件日志表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS event_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                save_id INTEGER NOT NULL,
                day INTEGER NOT NULL,
                hour INTEGER NOT NULL,
                minute INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                message TEXT NOT NULL,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (save_id) REFERENCES saves (id)
            )
        ''')
        
        # 创建动物表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS animals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                save_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                x INTEGER NOT NULL,
                y INTEGER NOT NULL,
                health INTEGER NOT NULL,
                max_health INTEGER NOT NULL,
                is_aggressive INTEGER DEFAULT 0,
                FOREIGN KEY (save_id) REFERENCES saves (id)
            )
        ''')
        
        # 创建建筑表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS buildings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                save_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                x INTEGER NOT NULL,
                y INTEGER NOT NULL,
                level INTEGER DEFAULT 1,
                health INTEGER DEFAULT 100,
                max_health INTEGER DEFAULT 100,
                FOREIGN KEY (save_id) REFERENCES saves (id)
            )
        ''')
        
        # 初始化物品数据
        self._init_items(cursor)
        
        conn.commit()
        conn.close()
    
    def _init_items(self, cursor):
        # 检查物品表是否为空
        cursor.execute("SELECT COUNT(*) FROM items")
        if cursor.fetchone()[0] == 0:
            # 插入基础物品数据
            items = [
                ("木材", "用于建造和生火", "资源", 1, 99, 0.5, 0, None),
                ("石头", "用于制作工具和建造", "资源", 1, 99, 1.0, 0, None),
                ("食物", "恢复饥饿值", "消耗品", 1, 20, 0.3, 0, '{"饥饿": 25}'),
                ("水", "恢复口渴值", "消耗品", 1, 20, 0.5, 0, '{"口渴": 30}'),
                ("工具", "提高采集和建造效率", "工具", 0, 1, 1.5, 50, None),
                ("材料", "用于制作高级物品", "资源", 1, 50, 0.2, 0, None),
                ("布料", "用于制作衣物和帐篷", "资源", 1, 20, 0.3, 0, None),
                ("草药", "恢复精神值", "消耗品", 1, 10, 0.1, 0, '{"精神": 20}'),
                ("绷带", "恢复生命值", "消耗品", 1, 10, 0.1, 0, '{"健康": 30}'),
                ("火把", "提供光照和温暖", "工具", 1, 5, 0.2, 30, None),
                ("陷阱", "用于捕获动物", "工具", 1, 5, 1.0, 0, None),
                ("武器", "用于自卫和狩猎", "武器", 0, 1, 2.0, 30, None)
            ]
            
            for item in items:
                cursor.execute('''
                    INSERT INTO items (name, description, type, stackable, max_stack, weight, durability, effects)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', item)
    
    def create_save(self, name, difficulty, player_data=None, map_data=None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 检查存档名是否已存在
        cursor.execute("SELECT id FROM saves WHERE name = ?", (name,))
        if cursor.fetchone():
            conn.close()
            return None, "存档名称已存在"
        
        # 创建新存档
        cursor.execute('''
            INSERT INTO saves (name, difficulty, player_data, map_data)
            VALUES (?, ?, ?, ?)
        ''', (name, difficulty, json.dumps(player_data) if player_data else None, 
              json.dumps(map_data) if map_data else None))
        
        save_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return save_id, "存档创建成功"
    
    def load_save(self, save_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, difficulty, day, hour, minute, player_data, map_data, 
                   inventory_data, building_data, weather_data, event_log, game_time
            FROM saves WHERE id = ?
        ''', (save_id,))
        
        save = cursor.fetchone()
        if not save:
            conn.close()
            return None
        
        # 解析 JSON 数据
        save_data = {
            'id': save[0],
            'name': save[1],
            'difficulty': save[2],
            'day': save[3],
            'hour': save[4],
            'minute': save[5],
            'player_data': json.loads(save[6]) if save[6] else None,
            'map_data': json.loads(save[7]) if save[7] else None,
            'inventory_data': json.loads(save[8]) if save[8] else None,
            'building_data': json.loads(save[9]) if save[9] else None,
            'weather_data': json.loads(save[10]) if save[10] else None,
            'event_log': json.loads(save[11]) if save[11] else None,
            'game_time': save[12]
        }
        
        conn.close()
        return save_data
    
    def save_game(self, save_id, game_state):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 更新存档数据
        cursor.execute('''
            UPDATE saves 
            SET day = ?, hour = ?, minute = ?, player_data = ?, map_data = ?,
                inventory_data = ?, building_data = ?, weather_data = ?, event_log = ?,
                game_time = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (
            game_state.get('day', 1),
            game_state.get('hour', 6),
            game_state.get('minute', 0),
            json.dumps(game_state.get('player_data', {})),
            json.dumps(game_state.get('map_data', {})),
            json.dumps(game_state.get('inventory_data', {})),
            json.dumps(game_state.get('building_data', {})),
            json.dumps(game_state.get('weather_data', {})),
            json.dumps(game_state.get('event_log', [])),
            game_state.get('game_time', 0),
            save_id
        ))
        
        conn.commit()
        conn.close()
    
    def get_all_saves(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, difficulty, day, created_at, updated_at
            FROM saves ORDER BY updated_at DESC
        ''')
        
        saves = cursor.fetchall()
        conn.close()
        
        return saves
    
    def delete_save(self, save_id):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 删除相关数据
        cursor.execute("DELETE FROM map_states WHERE save_id = ?", (save_id,))
        cursor.execute("DELETE FROM event_logs WHERE save_id = ?", (save_id,))
        cursor.execute("DELETE FROM animals WHERE save_id = ?", (save_id,))
        cursor.execute("DELETE FROM buildings WHERE save_id = ?", (save_id,))
        
        # 删除存档
        cursor.execute("DELETE FROM saves WHERE id = ?", (save_id,))
        
        conn.commit()
        conn.close()
    
    def add_event_log(self, save_id, day, hour, minute, event_type, message, details=None):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO event_logs (save_id, day, hour, minute, event_type, message, details)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (save_id, day, hour, minute, event_type, message, 
              json.dumps(details) if details else None))
        
        conn.commit()
        conn.close()
    
    def get_event_logs(self, save_id, limit=100):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, day, hour, minute, event_type, message, details, created_at
            FROM event_logs WHERE save_id = ? ORDER BY created_at DESC LIMIT ?
        ''', (save_id, limit))
        
        logs = cursor.fetchall()
        conn.close()
        
        return logs
    
    def get_item(self, item_name):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, description, type, stackable, max_stack, weight, durability, effects
            FROM items WHERE name = ?
        ''', (item_name,))
        
        item = cursor.fetchone()
        conn.close()
        
        if item:
            return {
                'id': item[0],
                'name': item[1],
                'description': item[2],
                'type': item[3],
                'stackable': item[4],
                'max_stack': item[5],
                'weight': item[6],
                'durability': item[7],
                'effects': json.loads(item[8]) if item[8] else None
            }
        return None
    
    def get_all_items(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, description, type, stackable, max_stack, weight, durability, effects
            FROM items
        ''')
        
        items = cursor.fetchall()
        conn.close()
        
        item_list = []
        for item in items:
            item_list.append({
                'id': item[0],
                'name': item[1],
                'description': item[2],
                'type': item[3],
                'stackable': item[4],
                'max_stack': item[5],
                'weight': item[6],
                'durability': item[7],
                'effects': json.loads(item[8]) if item[8] else None
            })
        
        return item_list
