import os
import json
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from dotenv import load_dotenv
import logging

logger = logging.getLogger(__name__)

@dataclass
class ConfluenceConfig:
    """Confluence配置"""
    url: str
    username: str
    api_token: str
    
@dataclass
class DownloadConfig:
    """下载配置"""
    path: str = "./confluence_data"
    max_workers: int = 5
    rate_limit_delay: float = 0.5
    incremental: bool = True
    
@dataclass
class OutputConfig:
    """输出配置"""
    save_json: bool = True
    save_markdown: bool = True
    save_html: bool = False
    include_attachments: bool = True
    
@dataclass
class FilterConfig:
    """过滤配置"""
    exclude_spaces: list = None
    include_spaces: list = None
    max_depth: int = 10
    date_from: str = None
    date_to: str = None
    
    def __post_init__(self):
        if self.exclude_spaces is None:
            self.exclude_spaces = []
        if self.include_spaces is None:
            self.include_spaces = []

@dataclass
class Config:
    """主配置类"""
    confluence: ConfluenceConfig
    download: DownloadConfig
    output: OutputConfig
    filter: FilterConfig
    
    @classmethod
    def from_env_file(cls, env_file: str = ".env") -> 'Config':
        """从环境文件加载配置"""
        load_dotenv(env_file)
        
        # Confluence配置
        confluence = ConfluenceConfig(
            url=os.getenv('CONFLUENCE_URL', ''),
            username=os.getenv('CONFLUENCE_USERNAME', ''),
            api_token=os.getenv('CONFLUENCE_API_TOKEN', '')
        )
        
        # 下载配置
        download = DownloadConfig(
            path=os.getenv('DOWNLOAD_PATH', './confluence_data'),
            max_workers=int(os.getenv('MAX_WORKERS', '5')),
            rate_limit_delay=float(os.getenv('RATE_LIMIT_DELAY', '0.5')),
            incremental=os.getenv('INCREMENTAL', 'true').lower() == 'true'
        )
        
        # 输出配置
        output = OutputConfig(
            save_json=os.getenv('SAVE_JSON', 'true').lower() == 'true',
            save_markdown=os.getenv('SAVE_MARKDOWN', 'true').lower() == 'true',
            save_html=os.getenv('SAVE_HTML', 'false').lower() == 'true',
            include_attachments=os.getenv('INCLUDE_ATTACHMENTS', 'true').lower() == 'true'
        )
        
        # 过滤配置
        exclude_spaces = [s.strip() for s in os.getenv('EXCLUDE_SPACES', '').split(',') if s.strip()]
        include_spaces = [s.strip() for s in os.getenv('INCLUDE_SPACES', '').split(',') if s.strip()]
        
        filter_config = FilterConfig(
            exclude_spaces=exclude_spaces,
            include_spaces=include_spaces,
            max_depth=int(os.getenv('MAX_DEPTH', '10')),
            date_from=os.getenv('DATE_FROM'),
            date_to=os.getenv('DATE_TO')
        )
        
        return cls(
            confluence=confluence,
            download=download,
            output=output,
            filter=filter_config
        )
    
    @classmethod
    def from_json_file(cls, json_file: str) -> 'Config':
        """从JSON文件加载配置"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            return cls(
                confluence=ConfluenceConfig(**data['confluence']),
                download=DownloadConfig(**data['download']),
                output=OutputConfig(**data['output']),
                filter=FilterConfig(**data['filter'])
            )
        except Exception as e:
            logger.error(f"加载JSON配置文件失败: {str(e)}")
            raise
    
    def save_to_json(self, json_file: str):
        """保存配置到JSON文件"""
        try:
            config_dict = asdict(self)
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, ensure_ascii=False, indent=2)
            logger.info(f"配置已保存到: {json_file}")
        except Exception as e:
            logger.error(f"保存配置文件失败: {str(e)}")
            raise
    
    def validate(self) -> bool:
        """验证配置有效性"""
        errors = []
        
        # 验证Confluence配置
        if not self.confluence.url:
            errors.append("Confluence URL不能为空")
        elif not self.confluence.url.startswith(('http://', 'https://')):
            errors.append("Confluence URL必须是有效的HTTP/HTTPS地址")
        
        if not self.confluence.username:
            errors.append("Confluence用户名不能为空")
        
        if not self.confluence.api_token:
            errors.append("Confluence API令牌不能为空")
        
        # 验证下载配置
        if self.download.max_workers <= 0:
            errors.append("最大工作线程数必须大于0")
        
        if self.download.rate_limit_delay < 0:
            errors.append("速率限制延迟不能为负数")
        
        # 验证过滤配置
        if self.filter.max_depth <= 0:
            errors.append("最大深度必须大于0")
        
        # 检查包含和排除空间的冲突
        if self.filter.include_spaces and self.filter.exclude_spaces:
            conflict_spaces = set(self.filter.include_spaces) & set(self.filter.exclude_spaces)
            if conflict_spaces:
                errors.append(f"空间配置冲突: {conflict_spaces}")
        
        if errors:
            for error in errors:
                logger.error(f"配置验证错误: {error}")
            return False
        
        logger.info("配置验证通过")
        return True
    
    def get_summary(self) -> Dict[str, Any]:
        """获取配置摘要"""
        return {
            'confluence_url': self.confluence.url,
            'download_path': self.download.path,
            'max_workers': self.download.max_workers,
            'incremental': self.download.incremental,
            'output_formats': {
                'json': self.output.save_json,
                'markdown': self.output.save_markdown,
                'html': self.output.save_html
            },
            'include_attachments': self.output.include_attachments,
            'filter_spaces': {
                'include': len(self.filter.include_spaces),
                'exclude': len(self.filter.exclude_spaces)
            },
            'max_depth': self.filter.max_depth
        }

class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: str = ".env"):
        self.config_file = config_file
        self.config = None
    
    def load_config(self, config_type: str = "auto") -> Config:
        """加载配置"""
        if config_type == "auto":
            # 自动检测配置文件类型
            if os.path.exists(".env"):
                config_type = "env"
            elif os.path.exists("config.json"):
                config_type = "json"
            else:
                config_type = "env"  # 默认使用环境变量
        
        if config_type == "env":
            self.config = Config.from_env_file(self.config_file)
        elif config_type == "json":
            self.config = Config.from_json_file(self.config_file)
        else:
            raise ValueError(f"不支持的配置类型: {config_type}")
        
        return self.config
    
    def save_config(self, config: Config, output_file: str = "config.json"):
        """保存配置"""
        config.save_to_json(output_file)
    
    def create_example_config(self, output_file: str = "config.json"):
        """创建示例配置文件"""
        example_config = Config(
            confluence=ConfluenceConfig(
                url="https://your-domain.atlassian.net/wiki",
                username="your-email@example.com",
                api_token="your-api-token"
            ),
            download=DownloadConfig(
                path="./confluence_data",
                max_workers=5,
                rate_limit_delay=0.5,
                incremental=True
            ),
            output=OutputConfig(
                save_json=True,
                save_markdown=True,
                save_html=False,
                include_attachments=True
            ),
            filter=FilterConfig(
                exclude_spaces=[],
                include_spaces=[],
                max_depth=10
            )
        )
        
        example_config.save_to_json(output_file)
        return example_config