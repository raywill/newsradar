"""
Hacker News 数据源插件
基于 https://news.ycombinator.com/news 页面结构
集成 AI 关键词过滤器，专门筛选 AI/ML 相关内容
"""

from bs4 import BeautifulSoup
from typing import List, Dict, Any
import logging
import re
from datetime import datetime

from ..base_blog import BaseBlogPlugin

logger = logging.getLogger(__name__)


class HackerNewsPlugin(BaseBlogPlugin):
    """Hacker News 插件 - 集成 AI 关键词过滤"""
    
    def __init__(self, config: Dict[str, Any] = None):
        # 设置 AI 相关的关键词
        ai_keywords = [
            'AI', 'rag', 'vector', 'artificial intelligence', 'machine learning', 'ML', 'deep learning', 'DL',
            'neural network', 'transformer', 'LLM', 'large language model', 'chatbot',
            'GPT', 'OpenAI', 'Claude', 'Gemini', 'Llama', 'Stable Diffusion', 'diffusion model',
            'computer vision', 'NLP', 'natural language processing', 'reinforcement learning',
            'RL', 'fine-tuning', 'fine tuning', 'training data', 'dataset', 'model training',
            'inference', 'embedding', 'vector database', 'RAG', 'retrieval augmented generation',
            'agent', 'autonomous agent', 'AGI', 'artificial general intelligence',
            'robotics', 'autonomous vehicle', 'self-driving', 'computer vision', 'image recognition',
            'speech recognition', 'text-to-speech', 'TTS', 'speech synthesis', 'voice cloning',
            'generative AI', 'generative model', 'GAN', 'VAE', 'variational autoencoder',
            'BERT', 'RoBERTa', 'T5', 'BART', 'ELECTRA', 'DeBERTa', 'ALBERT',
            'PyTorch', 'TensorFlow', 'JAX', 'Hugging Face', 'Transformers', 'tokenization',
            'prompt engineering', 'chain of thought', 'few-shot learning', 'zero-shot learning',
            'multimodal', 'multimodal AI', 'vision-language model', 'CLIP', 'DALL-E',
            'Midjourney', 'Stable Diffusion', 'ControlNet', 'LoRA', 'QLoRA', 'PEFT',
            'parameter efficient fine tuning', 'quantization', 'distillation', 'pruning',
            'federated learning', 'edge AI', 'mobile AI', 'on-device AI', 'TinyML',
            'AI safety', 'AI alignment', 'AI governance', 'AI ethics', 'responsible AI',
            'bias detection', 'fairness', 'explainable AI', 'XAI', 'interpretability',
            'adversarial attack', 'robustness', 'privacy preserving', 'differential privacy',
            'federated learning', 'homomorphic encryption', 'secure multi-party computation'
        ]
        
        # 合并用户配置
        if config is None:
            config = {}
        
        # 确保 AI 关键词被包含
        user_keywords = config.get('keywords', [])
        all_keywords = list(set(ai_keywords + user_keywords))
        
        config['keywords'] = all_keywords
        
        super().__init__(
            company_name="HackerNews",
            blog_url="https://news.ycombinator.com/news",
            config=config
        )
    
    def _parse_articles(self, soup: BeautifulSoup) -> List[Dict[str, Any]]:
        """解析 Hacker News 文章，筛选 AI/ML 相关内容"""
        articles = []
        
        # Hacker News 经典结构：
        # - 标题行：class="athing" 包含标题和链接
        # - 元数据行：包含分数、作者、时间等
        
        # 查找所有文章条目
        story_rows = soup.find_all('tr', class_='athing')
        
        # 查找对应的元数据行（在标题行之后）
        metadata_rows = []
        for story_row in story_rows:
            next_row = story_row.find_next_sibling('tr')
            if next_row and 'class' not in next_row.attrs:
                metadata_rows.append(next_row)
        
        logger.info(f"Hacker News 找到 {len(story_rows)} 个故事和 {len(metadata_rows)} 个元数据行")
        
        for i, (story_row, metadata_row) in enumerate(zip(story_rows, metadata_rows)):
            if i >= self.config.get('max_items', 30):
                break
                
            try:
                # 提取标题和链接
                title_cell = story_row.find('a', class_='storylink') or story_row.find('a', class_='titlelink')
                if not title_cell:
                    continue
                
                title = title_cell.get_text(strip=True)
                url = title_cell.get('href', '')
                
                # 处理相对链接
                if url and not url.startswith('http'):
                    if url.startswith('item?id='):
                        url = f"https://news.ycombinator.com/{url}"
                    else:
                        url = f"https://news.ycombinator.com{url}"
                
                # 提取分数
                score_elem = metadata_row.find('span', class_='score')
                score = 0
                if score_elem:
                    score_text = score_elem.get_text()
                    score_match = re.search(r'(\d+)\s+point', score_text)
                    if score_match:
                        score = int(score_match.group(1))
                
                # 提取作者
                author_elem = metadata_row.find('a', class_='hnuser')
                author = author_elem.get_text(strip=True) if author_elem else "unknown"
                
                # 提取时间
                time_elem = metadata_row.find('span', class_='age')
                published_at = None
                if time_elem:
                    time_link = time_elem.find('a')
                    if time_link:
                        published_at = time_link.get('title')
                
                # 提取评论数
                comments_elem = metadata_row.find_all('a')[-1]  # 通常最后一个链接是评论
                comments_count = 0
                if comments_elem and 'comment' in comments_elem.get_text():
                    comment_text = comments_elem.get_text()
                    comment_match = re.search(r'(\d+)\s+comment', comment_text)
                    if comment_match:
                        comments_count = int(comment_match.group(1))
                
                # 检查是否为 AI/ML 相关内容
                if not self._is_ai_related(title, url):
                    continue
                
                # 提取域名信息
                domain_elem = story_row.find('span', class_='sitestr')
                domain = domain_elem.get_text(strip=True) if domain_elem else "news.ycombinator.com"
                
                # 构建描述
                description = f"Hacker News 热门讨论: {title}"
                if score > 0:
                    description += f" ({score} points, {comments_count} comments)"
                
                article = self._standardize_article(
                    title=title,
                    description=description,
                    url=url,
                    author=author,
                    published_at=published_at,
                    tags=self._extract_tags(title, url, domain)
                )
                
                # 添加额外元数据
                article['metadata']['score'] = score
                article['metadata']['comments_count'] = comments_count
                article['metadata']['domain'] = domain
                article['metadata']['source_platform'] = 'hackernews'
                
                articles.append(article)
                
            except Exception as e:
                logger.warning(f"解析 Hacker News 文章失败: {e}")
                continue
        
        logger.info(f"Hacker News 解析完成: 从 {len(story_rows)} 篇文章中筛选出 {len(articles)} 篇 AI/ML 相关内容")
        return articles
    
    def _is_ai_related(self, title: str, url: str) -> bool:
        """判断是否为 AI/ML 相关内容"""
        content = f"{title} {url}".lower()
        
        # 明确的AI相关关键词和短语
        ai_indicators = [
            'ai', 'artificial intelligence', 'machine learning', 'deep learning',
            'neural network', 'transformer', 'gpt', 'llm', 'large language model',
            'chatbot', 'openai', 'claude', 'gemini', 'stable diffusion', 'dall-e',
            'midjourney', 'computer vision', 'nlp', 'natural language processing',
            'reinforcement learning', 'generative ai', 'generative model', 'gan',
            'vae', 'bert', 'huggingface', 'anthropic', 'prompt engineering',
            'fine-tuning', 'fine tuning', 'attention mechanism', 'multimodal',
            'retrieval augmented', 'chain of thought', 'few-shot learning',
            'zero-shot learning', 'ai safety', 'ai ethics', 'ai alignment'
        ]
        
        # 检查是否有明确的AI指示词
        for indicator in ai_indicators:
            if indicator.lower() in content:
                return True
        
        # 检查知名AI公司和产品
        ai_companies = [
            'openai', 'anthropic', 'google deepmind', 'meta ai', 'stability ai',
            'huggingface', 'cohere', 'ai21', 'character.ai', 'runwayml', 'midjourney'
        ]
        
        for company in ai_companies:
            if company.lower() in content:
                return True
        
        # 检查具体AI技术
        ai_tech = [
            'gpt-4', 'gpt-3', 'gpt-2', 'chatgpt', 'claude-3', 'gemini-pro', 'llama-2',
            'stable-diffusion', 'dall-e', 'controlnet', 'lora', 'qlora', 'bert-base',
            'roberta-base', 't5-base', 'clip-vit', 'blip-2', 'flan-t5'
        ]
        
        for tech in ai_tech:
            if tech.lower() in content:
                return True
        
        return False
    
    def _extract_tags(self, title: str, url: str, domain: str) -> List[str]:
        """提取标签"""
        tags = ['hackernews', 'ai', 'tech']
        
        # 基于标题和URL提取标签
        title_lower = title.lower()
        url_lower = url.lower()
        
        # 技术标签映射
        tag_mapping = {
            'openai': 'openai',
            'gpt': 'gpt',
            'claude': 'anthropic',
            'gemini': 'google',
            'llama': 'meta',
            'stable diffusion': 'stability-ai',
            'hugging face': 'huggingface',
            'pytorch': 'pytorch',
            'tensorflow': 'tensorflow',
            'transformer': 'transformers',
            'llm': 'large-language-models',
            'chatbot': 'chatbot',
            'robotics': 'robotics',
            'computer vision': 'computer-vision',
            'nlp': 'natural-language-processing',
            'reinforcement learning': 'reinforcement-learning',
            'diffusion': 'diffusion-models',
            'multimodal': 'multimodal',
            'embedding': 'embeddings',
            'rag': 'retrieval-augmented-generation',
            'fine-tune': 'fine-tuning',
            'quantization': 'quantization',
            'federated': 'federated-learning',
            'safety': 'ai-safety',
            'ethics': 'ai-ethics'
        }
        
        for keyword, tag in tag_mapping.items():
            if keyword in title_lower or keyword in url_lower:
                tags.append(tag)
        
        # 添加域名标签
        if domain and domain != 'news.ycombinator.com':
            domain_tag = domain.replace('.', '-')
            tags.append(domain_tag)
        
        return list(set(tags))  # 去重
    
    def get_info(self) -> Dict[str, Any]:
        """获取插件信息"""
        return {
            'name': 'hackernews',
            'version': '1.0.0',
            'description': 'Hacker News AI/ML 内容筛选数据源插件',
            'author': 'AI Radar Team',
            'config_schema': {
                'enabled': {'type': 'bool', 'default': True},
                'max_items': {'type': 'int', 'default': 30},
                'timeout': {'type': 'int', 'default': 30},
                'keywords': {'type': 'list', 'default': []},
                'enable_ai_filter': {'type': 'bool', 'default': True}
            }
        }