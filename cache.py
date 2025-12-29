"""缓存模块 - 提供数据缓存功能"""

import time
from typing import Optional, Dict, Any


class Cache:
    """简单的内存缓存实现"""

    def __init__(self, default_ttl: int = 300):
        """
        初始化缓存
        :param default_ttl: 默认过期时间（秒），默认5分钟
        """
        self._cache: Dict[str, Dict[str, Any]] = {}
        self.default_ttl = default_ttl

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存"""
        ttl = ttl or self.default_ttl
        expire_time = time.time() + ttl
        self._cache[key] = {
            'value': value,
            'expire_time': expire_time
        }

    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        if key not in self._cache:
            return None

        item = self._cache[key]
        if time.time() > item['expire_time']:
            del self._cache[key]
            return None

        return item['value']

    def delete(self, key: str) -> bool:
        """删除缓存（支持前缀匹配）"""
        if key.endswith(':'):
            prefix = key
            keys_to_delete = [k for k in self._cache.keys() if k.startswith(prefix)]
            for k in keys_to_delete:
                del self._cache[k]
            return len(keys_to_delete) > 0
        else:
            if key in self._cache:
                del self._cache[key]
                return True
            return False

    def clear(self) -> None:
        """清空所有缓存"""
        self._cache.clear()


# 全局缓存实例
cache = Cache(default_ttl=300)

