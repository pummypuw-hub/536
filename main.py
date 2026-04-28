import pygame
import sys
from src.core.game import Game
from src.core.config import Config

def main():
    # 初始化 pygame
    pygame.init()
    
    # 创建游戏配置
    config = Config()
    
    # 创建游戏实例
    game = Game(config)
    
    # 运行游戏
    game.run()
    
    # 退出游戏
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
