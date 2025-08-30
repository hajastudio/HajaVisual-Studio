from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, SystemMessage
import os
from typing import Optional
from datetime import datetime


class GeminiService:
    def __init__(self):
        """Initialize the Gemini AI service with LangChain"""
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
    
    def create_llm(self, model_name: str = "gemini-2.5-flash", temperature: float = 0.7, max_tokens: Optional[int] = None):
        """Create a ChatGoogleGenerativeAI instance with specified parameters"""
        kwargs = {
            "model": model_name,
            "temperature": temperature,
            "google_api_key": self.api_key
        }
        
        if max_tokens:
            kwargs["max_output_tokens"] = max_tokens
            
        return ChatGoogleGenerativeAI(**kwargs)
    
    def create_script_prompt_template(self) -> ChatPromptTemplate:
        """Create a prompt template for script generation"""
        template = ChatPromptTemplate.from_messages([
            ("system", "{system_prompt}"),
            ("human", """Por favor, gere um roteiro criativo baseado na seguinte ideia:

Ideia: {user_idea}

Instruções adicionais:
- Crie um roteiro bem estruturado com cenas, diálogos e descrições
- Mantenha um tom envolvente e criativo
- Organize o conteúdo de forma clara e profissional
- O roteiro deve ser completo e pronto para produção

Roteiro:""")
        ])
        return template
    
    async def generate_script(
        self,
        user_idea: str,
        system_prompt: str,
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate a script using the Gemini model with LangChain"""
        try:
            # Create the LLM
            llm = self.create_llm(model_name, temperature, max_tokens)
            
            # Create the prompt template
            prompt_template = self.create_script_prompt_template()
            
            # Create the chain
            chain = prompt_template | llm | StrOutputParser()
            
            # Generate the response
            response = await chain.ainvoke({
                "system_prompt": system_prompt,
                "user_idea": user_idea
            })
            
            return response.strip()
            
        except Exception as e:
            raise Exception(f"Failed to generate script: {str(e)}")
    
    def generate_script_sync(
        self,
        user_idea: str,
        system_prompt: str,
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Synchronous version of script generation"""
        try:
            # Create the LLM
            llm = self.create_llm(model_name, temperature, max_tokens)
            
            # Create the prompt template
            prompt_template = self.create_script_prompt_template()
            
            # Create the chain
            chain = prompt_template | llm | StrOutputParser()
            
            # Generate the response
            response = chain.invoke({
                "system_prompt": system_prompt,
                "user_idea": user_idea
            })
            
            return response.strip()
            
        except Exception as e:
            raise Exception(f"Failed to generate script: {str(e)}")


# Global service instance
gemini_service = GeminiService()