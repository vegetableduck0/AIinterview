"""
共享配置模块
负责加载和管理全局配置
"""
import os
import yaml
from typing import Dict, Any

class Config:
    """全局配置管理"""
    
    def __init__(self):
        self._config = {}
        self._load_config()
    
    def _load_config(self):
        """加载配置文件"""
        # 加载岗位配置
        positions_path = os.path.join('config', 'positions.yaml')
        if os.path.exists(positions_path):
            with open(positions_path, 'r', encoding='utf-8') as f:
                self._config['positions'] = yaml.safe_load(f)
    
    def get(self, key: str, default=None):
        """获取配置项"""
        return self._config.get(key, default)
    
    def get_positions(self) -> Dict[str, Any]:
        """获取岗位配置"""
        return self._config.get('positions', {}).get('positions', {})
    
    def get_position(self, position_id: str) -> Dict[str, Any]:
        """获取特定岗位配置"""
        return self.get_positions().get(position_id, {})

# 全局配置实例
config = Config()
