"""
大模型客户端模块
职责：只负责API调用，不实现任何业务逻辑
支持通义千问 API 调用
"""
import os
import sys
from typing import Dict, List, Any, Optional
from dataclasses import dataclass

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

# 尝试导入requests
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    requests = None


@dataclass
class LLMConfig:
    """大模型配置"""
    api_key: str
    base_url: str = "https://dashscope.aliyuncs.com/api/v1"
    model: str = "qwen-turbo"
    temperature: float = 0.7
    max_tokens: int = 2000


class QwenClient:
    """
    通义千问客户端
    职责：只负责API调用，不实现业务逻辑
    """
    
    def __init__(self, config: Optional[LLMConfig] = None):
        if config is None:
            api_key = os.getenv("DASHSCOPE_API_KEY", "")
            config = LLMConfig(api_key=api_key)
        
        self.config = config
        self.headers = {
            "Authorization": f"Bearer {config.api_key}",
            "Content-Type": "application/json"
        }
        self._available = self._check_availability()
    
    def _check_availability(self) -> bool:
        """检查API是否可用"""
        if not self.config.api_key:
            print("警告: 未配置 DASHSCOPE_API_KEY")
            return False
        if not HAS_REQUESTS:
            print("警告: 未安装 requests 库")
            return False
        return True
    
    def is_available(self) -> bool:
        """检查客户端是否可用"""
        return self._available
    
    def chat(self, 
             messages: List[Dict[str, str]], 
             temperature: Optional[float] = None,
             max_tokens: Optional[int] = None) -> str:
        """
        调用通义千问进行对话
        
        Args:
            messages: 消息列表，格式 [{"role": "user", "content": "..."}]
            temperature: 温度参数（可选）
            max_tokens: 最大token数（可选）
            
        Returns:
            str: 模型回复文本
            
        Raises:
            RuntimeError: API调用失败时抛出
        """
        if not self._available:
            raise RuntimeError("LLM客户端不可用，请检查API Key和requests库")
        
        url = f"{self.config.base_url}/services/aigc/text-generation/generation"
        
        payload = {
            "model": self.config.model,
            "input": {"messages": messages},
            "parameters": {
                "temperature": temperature or self.config.temperature,
                "max_tokens": max_tokens or self.config.max_tokens,
                "result_format": "message"
            }
        }
        
        try:
            response = requests.post(url, headers=self.headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if "output" in result and "choices" in result["output"]:
                return result["output"]["choices"][0]["message"]["content"]
            else:
                raise RuntimeError(f"API返回异常: {result}")
                
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"API调用失败: {e}")
        except Exception as e:
            raise RuntimeError(f"未知错误: {e}")


# 全局实例（懒加载）
_llm_client = None


def get_llm_client() -> QwenClient:
    """获取大模型客户端实例"""
    global _llm_client
    if _llm_client is None:
        _llm_client = QwenClient()
    return _llm_client


def is_llm_available() -> bool:
    """检查LLM是否可用"""
    return get_llm_client().is_available()
