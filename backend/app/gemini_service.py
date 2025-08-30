from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, SystemMessage
import os
import base64
import requests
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
    
    def create_scene_prompt_template(self) -> ChatPromptTemplate:
        """Create a prompt template for scene description generation"""
        template = ChatPromptTemplate.from_messages([
            ("system", "You are a professional creative director and visual artist. Create detailed, vivid scene descriptions that can be used for image generation or storyboarding."),
            ("human", """Based on the following combined creative elements, generate a detailed scene description:

Combined Prompt Elements:
{combined_prompt}

Instructions:
- Create a detailed visual scene description
- Include lighting, composition, mood, and atmosphere
- Describe character poses, expressions, and positioning
- Include environmental details and background elements
- Make it suitable for image generation or visual storyboarding
- Keep the description cohesive and professional

Scene Description:""")
        ])
        return template
    
    def generate_scene_description(
        self,
        combined_prompt: str,
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate a scene description using the combined prompt"""
        try:
            # Create the LLM
            llm = self.create_llm(model_name, temperature, max_tokens)
            
            # Create the scene prompt template
            prompt_template = self.create_scene_prompt_template()
            
            # Create the chain
            chain = prompt_template | llm | StrOutputParser()
            
            # Generate the response
            response = chain.invoke({
                "combined_prompt": combined_prompt
            })
            
            return response.strip()
            
        except Exception as e:
            raise Exception(f"Failed to generate scene description: {str(e)}")
    
    def create_carousel_prompt_template(self) -> ChatPromptTemplate:
        """Create a prompt template for carousel generation"""
        template = ChatPromptTemplate.from_messages([
            ("system", "{system_prompt}"),
            ("human", """Based on the user's idea below, create content for a social media carousel post. Generate exactly 5-7 slides, each with a title and content that work together to tell a complete story or provide valuable information.

User's idea: {user_idea}

Please respond with a JSON object in this exact format:
{{
  "slides": [
    {{
      "title": "Slide 1 Title",
      "content": "Slide 1 content text that is engaging and informative"
    }},
    {{
      "title": "Slide 2 Title", 
      "content": "Slide 2 content text that builds on the previous slide"
    }}
  ]
}}

Make sure each slide:
- Has a compelling, short title (3-8 words)
- Contains engaging content (50-100 words)
- Flows logically to the next slide
- Is suitable for social media consumption
- Maintains the expertise and style defined in your system prompt

Respond only with the JSON object, no additional text.""")
        ])
        return template
    
    def generate_carousel_sync(
        self,
        user_idea: str,
        system_prompt: str,
        model_name: str = "gemini-2.5-flash",
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate social media carousel content synchronously using agent's system prompt"""
        try:
            # Create the LLM
            llm = self.create_llm(model_name, temperature, max_tokens)
            
            # Create the carousel prompt template
            prompt_template = self.create_carousel_prompt_template()
            
            # Create the chain
            chain = prompt_template | llm | StrOutputParser()
            
            # Generate the response
            response = chain.invoke({
                "system_prompt": system_prompt,
                "user_idea": user_idea
            })
            
            return response.strip()
            
        except Exception as e:
            raise Exception(f"Carousel generation failed: {str(e)}")


# Global service instance
gemini_service = GeminiService()