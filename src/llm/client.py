# -*- coding: utf-8 -*-
import os
from openai import OpenAI
from dotenv import load_dotenv
from src.core.config import settings

class LLMClient:
    """
    通用大模型 API 客户端封装，支持 OpenAI 与 DeepSeek
    """
    def __init__(self, provider: str = "openai"):
        # 强制重新加载环境变量，确保获取最新写入的密钥
        load_dotenv(override=True)
        
        self.provider = provider
        self.last_tokens_used = 0
        
        # 获取最新的环境变量值，以 dotenv 覆盖 config 为准
        openai_key = os.getenv("OPENAI_API_KEY") or settings.OPENAI_API_KEY
        openai_base = os.getenv("OPENAI_API_BASE") or settings.OPENAI_API_BASE
        self.openai_default_model = os.getenv("OPENAI_DEFAULT_MODEL") or settings.OPENAI_DEFAULT_MODEL

        # 仅当密钥存在时才初始化，避免抛出 Missing credentials 错误
        if openai_key:
            self.openai_client = OpenAI(
                api_key=openai_key,
                base_url=openai_base
            )
        else:
            self.openai_client = None

        deepseek_key = os.getenv("DEEPSEEK_API_KEY") or settings.DEEPSEEK_API_KEY
        deepseek_base = os.getenv("DEEPSEEK_API_BASE") or settings.DEEPSEEK_API_BASE
        self.deepseek_default_model = os.getenv("DEEPSEEK_DEFAULT_MODEL") or settings.DEEPSEEK_DEFAULT_MODEL

        if deepseek_key:
            self.deepseek_client = OpenAI(
                api_key=deepseek_key,
                base_url=deepseek_base
            )
        else:
            self.deepseek_client = None

    def generate(self, system_prompt: str, user_content: str, model_name: str = None) -> str:
        """
        调用大语言模型生成文本
        """
        # 确定调用的模型与厂商
        if model_name:
            model = model_name
        else:
            model = self.openai_default_model if self.provider == "openai" else self.deepseek_default_model
        
        # 智能选择客户端
        use_deepseek = (model_name and "deepseek" in model_name.lower()) or (self.provider == "deepseek")
        
        if use_deepseek:
            if not self.deepseek_client:
                raise ValueError("DeepSeek API 密钥未配置，请在 .env 中设置 DEEPSEEK_API_KEY")
            client = self.deepseek_client
        else:
            if not self.openai_client:
                # 兼容：如果 OpenAI 未配置，但 DeepSeek 已配置，且 model 看起来是通用的，自动切换到 DeepSeek，避免阻塞
                if self.deepseek_client:
                    client = self.deepseek_client
                    model = self.deepseek_default_model
                else:
                    raise ValueError("OpenAI API 密钥未配置，请在 .env 中设置 OPENAI_API_KEY")
            else:
                client = self.openai_client
            
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0.7
        )
        
        # 捕获生成的 Token 消耗数
        if response.usage:
            self.last_tokens_used = response.usage.total_tokens
        else:
            self.last_tokens_used = 0
            
        return response.choices[0].message.content
