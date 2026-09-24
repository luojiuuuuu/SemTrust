import os
from typing import Union
from dotenv import load_dotenv

import tiktoken
from langchain_community.chat_models import AzureChatOpenAI
from langchain_community.chat_models.tongyi import ChatTongyi
from transformers import AutoTokenizer
from langchain_groq import ChatGroq
from langchain_anthropic import ChatAnthropic
from langchain_community.llms import Ollama
from langchain_openai import ChatOpenAI

from transformers import AutoTokenizer

import collections
import transformers
from huggingface_hub import login

import tiktoken

def load_llm_agent(model_provider, temperature=1):
    os.environ["http_proxy"] = "http://127.0.0.1:7890"
    os.environ["https_proxy"] = "http://127.0.0.1:7890"

    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
    
    os.environ["DASHSCOPE_API_KEY"] = os.getenv("DASHSCOPE_API_KEY")

    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
    
    os.environ["TOKENIZERS_PARALLELISM"] = "false"

    os.environ['CURL_CA_BUNDLE'] = ''
    os.environ['REQUESTS_CA_BUNDLE'] = ''

    transformers.logging.set_verbosity_error()

    if model_provider == "azure_openai":
        chat_model = AzureChatOpenAI(
            deployment_name=os.environ["AZURE_ENGINE"],
            openai_api_key=os.environ["AZURE_OPENAI_KEY"],
            openai_api_base=os.environ["AZURE_OPENAI_BASE"],
            openai_api_version=os.environ["AZURE_OPENAI_VERSION"],
            temperature=temperature,
            request_timeout=60,
            max_retries=10,
            openai_api_type="azure",
        )
    elif model_provider == "openai":
        #chat_model = ChatOpenAI(temperature=temperature)
        chat_model = ChatOpenAI(
            
            temperature=temperature, 
            
            # model="gpt-3.5-turbo-0125",
            # #model="gpt-4-turbo-2024-04-09",
            # openai_api_key = os.getenv("GPT_API_KEY"),

            model = "deepseek-chat",
            #model = "deepseek-reasoner",
            openai_api_key = os.getenv("DEEPSEEK_API_KEY"),
            openai_api_base = "https://api.deepseek.com"

        )
    elif model_provider == "llama":
        chat_model = ChatOpenAI(
            model=os.environ["LLAMA_ENGINE"],
            openai_api_key=os.environ["LLAMA_API_KEY"],
            openai_api_base=os.environ["LLAMA_API_BASE"],
            temperature=temperature,
            request_timeout=60,
            max_retries=10,
        )
    elif model_provider == "groq_llama":
        chat_model = ChatGroq(
            groq_api_key = os.environ["GROQ_API_KEY"],
            model = "llama3-8b-8192",
            #model = "llama3-70b-8192",
            temperature = temperature,
        )
    elif model_provider == "qianwen":
        chat_model = ChatTongyi(
            streaming = True,
            model_name = "qwen-turbo"
            #model_name = "deepseek-7b-chat"
        )
    elif model_provider == "claude":
        chat_model = ChatOpenAI(
            model="claude-3-sonnet-20240229",
            openai_api_key = os.getenv("CLAUDE_API_KEY"),
            openai_api_base= "https://api.claude-Plus.top/v1",
            temperature = temperature
        )
    elif model_provider == "ollama":
        chat_model = Ollama(
            model = "llama3",
            #model = "llama3:70b",
            #model = "codellama:7b",
            temperature = temperature
            )
    else:
        raise NotImplementedError(f"Unsupported LLM provider {model_provider}.")
    return chat_model


def load_tokenizer(model_name):
    if "gpt" in model_name:
        if "gpt35-turbo" == model_name:
            return tiktoken.encoding_for_model("gpt-3.5-turbo")
        elif "gpt4-turbo" == model_name:
            return tiktoken.encoding_for_model("gpt-4-turbo")
        else:
            raise NotImplementedError(f"Unsupported llama tokenizer for model {model_name}.")
    elif "deepseek" in model_name:
        if "deepseek-chat" == model_name:
            return transformers.AutoTokenizer.from_pretrained('deepseek-ai/DeepSeek-V3')
        elif "deepseek-reasoner" == model_name:
            return transformers.AutoTokenizer.from_pretrained("deepseek-ai/DeepSeek-R1")
        else:
            raise NotImplementedError(f"Unsupported llama tokenizer for model {model_name}.")
    else:
        return tiktoken.encoding_for_model(model_name)


def truncate_scratchpad(scratchpad: str, n_tokens: int = 1600, model_name="gpt-3.5-turbo") -> Union[str, bool]:
    tokenizer = load_tokenizer(model_name)
    lines = scratchpad.split("\n\n")
    observations = filter(lambda x: x.startswith("Previous Observation"), lines)
    observations_by_tokens = sorted(observations, key=lambda x: len(tokenizer.encode(x)))
    while len(tokenizer.encode("\n\n".join(lines))) > n_tokens and len(observations_by_tokens) > 0:
        largest_observation = observations_by_tokens.pop(-1)
        ind = lines.index(largest_observation)
        lines[ind] = "[Truncated Observation]"
    return "\n\n".join(lines), len(tokenizer.encode("\n\n".join(lines))) > n_tokens
