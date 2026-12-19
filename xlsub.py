import requests
from typing import List, Dict, Optional
import re

class XunleiSubtitleClient:
    """迅雷字幕搜索与下载客户端"""

    BASE_URL = "https://api-shoulei-ssl.xunlei.com/oracle/subtitle"

    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.session = requests.Session()
        # 设置一个常见的 User-Agent，避免被服务器拒绝
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })

    def search(self, keyword: str, chinese_only: bool = False) -> List[Dict]:
        """
        搜索字幕。
        :param keyword: 搜索关键词 (影片名或文件名)
        :param chinese_only: 是否只保留中文字幕 (通过文件名中的 'zh'/'chs'/'chi' 等标识简易判断)
        :return: 字幕信息字典列表，按 score 降序排列
        """
        try:
            params = {"name": keyword}
            resp = self.session.get(self.BASE_URL, params=params, timeout=self.timeout)
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as e:
            print(f"[XunleiSubtitle] 搜索请求失败: {e}")
            return []

        # 兼容多种可能的响应结构
        items = data if isinstance(data, list) else data.get("data", data.get("subs", []))
        if not isinstance(items, list):
            return []

        results = []
        for item in items:
            if not isinstance(item, dict):
                continue
            # 提取核心字段
            title = item.get("name") or item.get("title") or ""
            url = item.get("url") or item.get("download_url") or item.get("src") or ""
            if not url:
                continue  # 没有下载链接的条目无意义

            # 中文字幕简易过滤 (基于文件名关键词)
            if chinese_only:
                lower_title = title.lower()
                if not any(k in lower_title for k in ["zh", "chs", "chi", "中文", "中字", "简体", "繁体"]):
                    continue

            results.append({
                "title": title,
                "url": url,
                "score": item.get("score", 0),
                "extraName": item.get("extraName", ""),
                "format": self._detect_format(title or url),
                "raw": item,  # 保留原始数据备用
            })

        # 按评分降序排列
        results.sort(key=lambda x: x["score"], reverse=True)
        return results

    def download(self, subtitle_url: str) -> Optional[bytes]:
        """下载字幕文件内容"""
        try:
            resp = self.session.get(subtitle_url, timeout=self.timeout)
            resp.raise_for_status()
            return resp.content
        except requests.RequestException as e:
            print(f"[XunleiSubtitle] 下载失败 ({subtitle_url}): {e}")
            return None

    @staticmethod
    def _detect_format(filename: str) -> str:
        """从文件名推断字幕格式"""
        if not filename:
            return "srt"  # 默认猜测
        m = re.search(r'\.([a-zA-Z0-9]+)$', filename)
        if m:
            ext = m.group(1).lower()
            if ext in ("srt", "ass", "ssa", "vtt", "sub"):
                return ext
        return "srt"
