"""内存版 Redis，用于开发测试"""

class MemoryRedis:
    """用内存字典替代 Redis"""
    
    def __init__(self):
        self._data = {}
        self._lists = {}
        self._hashes = {}
    
    def set(self, key: str, value: str):
        self._data[key] = value
        return True
    
    def get(self, key: str):
        return self._data.get(key)
    
    def setex(self, key: str, seconds: int, value: str):
        self._data[key] = value
        return True
    
    def incr(self, key: str):
        val = self._data.get(key, 0)
        val = int(val) + 1
        self._data[key] = str(val)
        return val
    
    def delete(self, key: str):
        if key in self._data:
            del self._data[key]
        if key in self._lists:
            del self._lists[key]
        if key in self._hashes:
            del self._hashes[key]
        return 1
    
    def lpush(self, key: str, value: str):
        if key not in self._lists:
            self._lists[key] = []
        self._lists[key].insert(0, value)
        return len(self._lists[key])
    
    def lrange(self, key: str, start: int, end: int):
        if key not in self._lists:
            return []
        return self._lists[key][start:end+1]
    
    def ltrim(self, key: str, start: int, end: int):
        if key in self._lists:
            self._lists[key] = self._lists[key][start:end+1]
        return True
    
    def hset(self, key: str, field: str, value: str):
        if key not in self._hashes:
            self._hashes[key] = {}
        self._hashes[key][field] = value
        return 1
    
    def hget(self, key: str, field: str):
        return self._hashes.get(key, {}).get(field)
    
    def hgetall(self, key: str):
        return self._hashes.get(key, {})
    
    def ping(self):
        return True