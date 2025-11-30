import os
import json
import time
import requests
from typing import Dict, List, Optional, Any
from urllib.parse import urljoin, quote
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

@dataclass
class ConfluencePage:
    id: str
    title: str
    space_key: str
    content: str
    version: int
    created_date: datetime
    modified_date: datetime
    author: str
    parent_id: Optional[str] = None
    attachments: List[Dict] = None
    
    def __post_init__(self):
        if self.attachments is None:
            self.attachments = []

@dataclass
class ConfluenceSpace:
    key: str
    name: str
    description: str
    homepage_id: Optional[str] = None

class ConfluenceAPIClient:
    """Confluence API客户端"""
    
    def __init__(self, base_url: str, username: str, api_token: str):
        self.base_url = base_url.rstrip('/')
        self.username = username
        self.api_token = api_token
        self.session = requests.Session()
        self.session.auth = (username, api_token)
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })
        
        # API endpoints
        self.api_base = urljoin(self.base_url, '/rest/api')
        self.content_api = urljoin(self.api_base, 'content')
        self.space_api = urljoin(self.api_base, 'space')
        
    def _make_request(self, method: str, endpoint: str, params: Dict = None, data: Dict = None) -> Dict:
        """发送API请求"""
        url = urljoin(self.api_base, endpoint.lstrip('/'))
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                json=data if data else None
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"API请求失败: {method} {url} - {str(e)}")
            raise
    
    def get_spaces(self, limit: int = 100) -> List[ConfluenceSpace]:
        """获取所有空间"""
        spaces = []
        start = 0
        
        while True:
            params = {
                'limit': min(limit, 100),
                'start': start
            }
            
            response = self._make_request('GET', '/space', params=params)
            
            for space_data in response.get('results', []):
                spaces.append(ConfluenceSpace(
                    key=space_data['key'],
                    name=space_data['name'],
                    description=space_data.get('description', {}).get('plain', {}).get('value', ''),
                    homepage_id=space_data.get('homepage', {}).get('id')
                ))
            
            if response.get('size', 0) < limit:
                break
                
            start += limit
            
        return spaces
    
    def get_page_by_id(self, page_id: str, expand: str = 'body.storage,version,space,ancestors') -> Optional[ConfluencePage]:
        """根据ID获取页面"""
        try:
            response = self._make_request('GET', f'/content/{page_id}', params={
                'expand': expand
            })
            
            return self._parse_page_data(response)
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"页面不存在: {page_id}")
                return None
            raise
    
    def get_page_by_title(self, space_key: str, title: str) -> Optional[ConfluencePage]:
        """根据标题获取页面"""
        try:
            response = self._make_request('GET', '/content', params={
                'spaceKey': space_key,
                'title': title,
                'expand': 'body.storage,version,space,ancestors'
            })
            
            if response.get('results'):
                return self._parse_page_data(response['results'][0])
            return None
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                return None
            raise
    
    def get_child_pages(self, page_id: str, limit: int = 100) -> List[ConfluencePage]:
        """获取子页面"""
        pages = []
        start = 0
        
        while True:
            params = {
                'limit': min(limit, 100),
                'start': start,
                'expand': 'body.storage,version,space,ancestors'
            }
            
            response = self._make_request('GET', f'/content/{page_id}/child/page', params=params)
            
            for page_data in response.get('results', []):
                pages.append(self._parse_page_data(page_data))
            
            if response.get('size', 0) < limit:
                break
                
            start += limit
            
        return pages
    
    def get_space_pages(self, space_key: str, limit: int = 100) -> List[ConfluencePage]:
        """获取空间中的所有页面"""
        pages = []
        start = 0
        
        while True:
            params = {
                'spaceKey': space_key,
                'limit': min(limit, 100),
                'start': start,
                'expand': 'body.storage,version,space,ancestors'
            }
            
            response = self._make_request('GET', '/content', params=params)
            
            for page_data in response.get('results', []):
                pages.append(self._parse_page_data(page_data))
            
            if response.get('size', 0) < limit:
                break
                
            start += limit
            
        return pages
    
    def get_page_attachments(self, page_id: str) -> List[Dict]:
        """获取页面附件"""
        try:
            response = self._make_request('GET', f'/content/{page_id}/child/attachment')
            return response.get('results', [])
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                return []
            raise
    
    def download_attachment(self, attachment_id: str, download_path: str) -> bool:
        """下载附件"""
        try:
            # 获取附件信息
            attachment_info = self._make_request('GET', f'/content/{attachment_id}')
            download_url = attachment_info['_links']['download']
            
            # 构建完整的下载URL
            full_download_url = urljoin(self.base_url, download_url)
            
            # 下载文件
            response = self.session.get(full_download_url)
            response.raise_for_status()
            
            # 保存文件
            filename = attachment_info.get('title', f'attachment_{attachment_id}')
            file_path = os.path.join(download_path, filename)
            
            with open(file_path, 'wb') as f:
                f.write(response.content)
                
            logger.info(f"附件下载成功: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"附件下载失败: {str(e)}")
            return False
    
    def _parse_page_data(self, page_data: Dict) -> ConfluencePage:
        """解析页面数据"""
        return ConfluencePage(
            id=page_data['id'],
            title=page_data['title'],
            space_key=page_data['space']['key'],
            content=page_data.get('body', {}).get('storage', {}).get('value', ''),
            version=page_data.get('version', {}).get('number', 1),
            created_date=datetime.fromisoformat(page_data['history']['createdDate'].replace('Z', '+00:00')),
            modified_date=datetime.fromisoformat(page_data['version']['when'].replace('Z', '+00:00')),
            author=page_data.get('history', {}).get('createdBy', {}).get('displayName', 'Unknown'),
            parent_id=page_data.get('ancestors', [{}])[-1].get('id') if page_data.get('ancestors') else None
        )
    
    def search_content(self, cql: str, limit: int = 100) -> List[ConfluencePage]:
        """使用CQL搜索内容"""
        pages = []
        start = 0
        
        while True:
            params = {
                'cql': cql,
                'limit': min(limit, 100),
                'start': start,
                'expand': 'content.body.storage,content.version,content.space'
            }
            
            response = self._make_request('GET', '/search', params=params)
            
            for result in response.get('results', []):
                if result.get('content'):
                    pages.append(self._parse_page_data(result['content']))
            
            if response.get('size', 0) < limit:
                break
                
            start += limit
            
        return pages