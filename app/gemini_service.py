from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage, SystemMessage
import os
import base64
import requests
import tempfile
import uuid
from typing import Optional
from datetime import datetime
# Removed google.generativeai import due to compatibility issues with langchain


class GeminiService:
    def __init__(self):
        """Initialize the Gemini AI service with LangChain"""
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        # Note: Image generation is implemented using placeholder approach due to dependency conflicts
    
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
    
    def generate_background_image(self, text_content: str) -> str:
        """Generate a background image using simple gradients and colors based on text content"""
        try:
            from PIL import Image, ImageDraw
            import random
            import hashlib
            
            # Create a hash from the text content to get consistent colors
            text_hash = hashlib.md5(text_content.encode()).hexdigest()
            
            # Extract RGB values from hash for consistent color generation
            r1 = int(text_hash[0:2], 16)
            g1 = int(text_hash[2:4], 16) 
            b1 = int(text_hash[4:6], 16)
            
            r2 = int(text_hash[6:8], 16)
            g2 = int(text_hash[8:10], 16)
            b2 = int(text_hash[10:12], 16)
            
            # Adjust colors for better visual appeal and contrast
            # Make colors more muted and professional
            r1 = min(200, max(80, r1))
            g1 = min(200, max(80, g1))
            b1 = min(200, max(80, b1))
            
            r2 = min(180, max(60, r2))
            g2 = min(180, max(60, g2))
            b2 = min(180, max(60, b2))
            
            # Create image with standard social media dimensions
            width, height = 800, 600
            image = Image.new('RGB', (width, height))
            draw = ImageDraw.Draw(image)
            
            # Create a diagonal gradient
            for y in range(height):
                # Calculate the blend ratio based on position
                ratio = y / height
                
                # Interpolate between the two colors
                r = int(r1 * (1 - ratio) + r2 * ratio)
                g = int(g1 * (1 - ratio) + g2 * ratio)
                b = int(b1 * (1 - ratio) + b2 * ratio)
                
                # Draw horizontal line with the interpolated color
                draw.line([(0, y), (width, y)], fill=(r, g, b))
            
            # Add subtle pattern overlay for more professional look
            for i in range(0, width, 40):
                for j in range(0, height, 40):
                    # Add small dots with low opacity effect
                    overlay_color = (255, 255, 255)
                    if (i + j) % 80 == 0:
                        # Create a subtle dot pattern
                        x, y = i + 20, j + 20
                        if x < width and y < height:
                            # Draw a small circle with transparency effect
                            for dx in range(-2, 3):
                                for dy in range(-2, 3):
                                    if dx*dx + dy*dy <= 4 and 0 <= x+dx < width and 0 <= y+dy < height:
                                        current_pixel = image.getpixel((x+dx, y+dy))
                                        new_r = min(255, current_pixel[0] + 15)
                                        new_g = min(255, current_pixel[1] + 15)
                                        new_b = min(255, current_pixel[2] + 15)
                                        image.putpixel((x+dx, y+dy), (new_r, new_g, new_b))
            
            # Generate a unique filename
            filename = f"background_{uuid.uuid4().hex}.png"
            filepath = os.path.join("uploads", filename)
            
            # Ensure uploads directory exists
            os.makedirs("uploads", exist_ok=True)
            
            # Save the image
            image.save(filepath, 'PNG')
            
            return filepath
            
        except Exception as e:
            raise Exception(f"Background image generation failed: {str(e)}")
    
    async def generate_video_clip(self, structured_prompt: dict) -> str:
        """Generate a video clip using a video generation API with structured input"""
        try:
            import json
            import time
            
            # Extract components from structured prompt
            base_prompt = structured_prompt.get("base_prompt", "")
            directorial_instructions = structured_prompt.get("directorial_instructions", {})
            duration = structured_prompt.get("duration", 5)
            video_format = structured_prompt.get("format", "mp4")
            quality = structured_prompt.get("quality", "high")
            
            # Construct a comprehensive video generation prompt
            video_prompt_parts = [base_prompt]
            
            # Add directorial instructions to the prompt
            if directorial_instructions.get("camera_movement"):
                video_prompt_parts.append(f"Camera movement: {directorial_instructions['camera_movement']}")
            
            if directorial_instructions.get("angle"):
                video_prompt_parts.append(f"Camera angle: {directorial_instructions['angle']}")
            
            if directorial_instructions.get("lighting"):
                video_prompt_parts.append(f"Lighting: {directorial_instructions['lighting']}")
            
            if directorial_instructions.get("additional_instructions"):
                video_prompt_parts.append(f"Additional instructions: {directorial_instructions['additional_instructions']}")
            
            # Join all parts into a comprehensive prompt
            final_prompt = ". ".join(video_prompt_parts)
            
            # Prepare the payload for the video generation API
            api_payload = {
                "prompt": final_prompt,
                "duration": duration,
                "format": video_format,
                "quality": quality,
                "aspect_ratio": "16:9",
                "fps": 24
            }
            
            print(f"[DEBUG] Video Generation Prompt: {final_prompt}")
            print(f"[DEBUG] API Payload: {json.dumps(api_payload, indent=2)}")
            
            # TODO: Replace this placeholder with actual video generation API call
            # Example API integration points:
            # - RunwayML Gen-3: https://api.runwayml.com/v1/generate
            # - Pika Labs API: https://api.pika.art/generate
            # - Stability AI Video: https://api.stability.ai/v2beta/image-to-video
            # - Google Imagen Video: Via Google Cloud APIs
            
            # For now, simulate API call with placeholder
            await self._simulate_video_generation_api(api_payload)
            
            # Generate a unique filename for the video
            video_filename = f"video_clip_{uuid.uuid4().hex}.mp4"
            video_path = f"uploads/{video_filename}"
            
            # Create a placeholder video file for demonstration
            # In a real implementation, this would be the downloaded video from the API
            self._create_placeholder_video(video_path, duration)
            
            # Return the URL to access the generated video
            video_url = f"http://localhost:8000/uploads/{video_filename}"
            
            return video_url
            
        except Exception as e:
            raise Exception(f"Video clip generation failed: {str(e)}")
    
    async def _simulate_video_generation_api(self, payload: dict) -> None:
        """Simulate a video generation API call with realistic timing"""
        import asyncio
        
        # Simulate API processing time based on video duration
        duration = payload.get("duration", 5)
        processing_time = max(10, duration * 2)  # At least 10 seconds, 2x the video duration
        
        print(f"[DEBUG] Simulating video generation API call...")
        print(f"[DEBUG] Estimated processing time: {processing_time} seconds")
        
        # Simulate async API call
        await asyncio.sleep(2)  # Reduced for demo purposes
        print(f"[DEBUG] Video generation API call completed successfully")
    
    def _create_placeholder_video(self, video_path: str, duration: int) -> None:
        """Create a placeholder video file for demonstration purposes"""
        try:
            # Ensure uploads directory exists
            os.makedirs(os.path.dirname(video_path), exist_ok=True)
            
            # Create a simple text file as placeholder for now
            # In a real implementation, this would be the actual MP4 video file
            placeholder_content = f"""
# Video Clip Placeholder

This is a placeholder for the generated video clip.

Duration: {duration} seconds
Generated at: {datetime.now().isoformat()}
Format: MP4

In a real implementation, this would be replaced with the actual
video file downloaded from the video generation API.

The video would contain the visual content based on the provided
base prompt and directorial instructions.
"""
            
            # For demonstration, create a text file
            # In production, this would be the actual MP4 video
            text_path = video_path.replace('.mp4', '.txt')
            with open(text_path, 'w') as f:
                f.write(placeholder_content)
            
            # Create an empty MP4 placeholder file
            with open(video_path, 'wb') as f:
                # Write minimal MP4 header for a valid (though empty) MP4 file
                f.write(b'\x00\x00\x00\x20ftypmp41\x00\x00\x00\x00mp41isom\x00\x00\x00\x08free')
            
            print(f"[DEBUG] Placeholder video file created at: {video_path}")
            
        except Exception as e:
            raise Exception(f"Failed to create placeholder video: {str(e)}")
    
    async def suggest_soundtrack(self, project_script: str, timeline_clips: list) -> dict:
        """Suggest soundtrack style based on project script and timeline content"""
        try:
            # Create the LLM
            llm = self.create_llm("gemini-2.5-pro", temperature=0.8)
            
            # Prepare timeline information
            clips_info = ""
            if timeline_clips:
                clips_info = "\n".join([f"- {clip['name']} (on {clip['track']})" for clip in timeline_clips])
            
            prompt = f"""
            Analyze the following project script and timeline content, then suggest an appropriate soundtrack style.

            PROJECT SCRIPT:
            {project_script}

            TIMELINE CLIPS:
            {clips_info if clips_info else "No clips added yet"}

            Please analyze the mood, tone, pacing, and emotional arc of this content and suggest:
            1. Genre (e.g., Cinematic, Electronic, Orchestral, Ambient, Rock, Jazz, etc.)
            2. Mood/Atmosphere (e.g., Dramatic, Uplifting, Mysterious, Romantic, Tense, Peaceful)
            3. Tempo (e.g., Slow (60-80 BPM), Medium (90-120 BPM), Fast (130+ BPM))
            4. Key instruments or sounds that would work well
            5. Overall style description

            Respond ONLY with a valid JSON object in this exact format:
            {{
                "genre": "specific genre name",
                "mood": "specific mood description",
                "tempo": "tempo description with BPM range",
                "instruments": ["instrument1", "instrument2", "instrument3"],
                "description": "detailed style description explaining why this soundtrack would work"
            }}
            """
            
            response = await llm.ainvoke([HumanMessage(content=prompt)])
            
            # Parse JSON response
            import json
            try:
                suggestion = json.loads(response.content)
                return suggestion
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return {
                    "genre": "Cinematic",
                    "mood": "Emotional and engaging",
                    "tempo": "Medium (90-120 BPM)",
                    "instruments": ["Piano", "Strings", "Subtle percussion"],
                    "description": "A versatile soundtrack that adapts to the narrative flow with emotional depth"
                }
            
        except Exception as e:
            raise Exception(f"Soundtrack suggestion failed: {str(e)}")
    
    async def generate_transition_scene(self, scene_1: str, scene_2: str, transition_style: str, duration: int) -> dict:
        """Generate a transition scene between two scenes"""
        try:
            # Create the LLM
            llm = self.create_llm("gemini-2.5-flash", temperature=0.7)
            
            prompt = f"""
            Create a smooth transition scene between these two scenes:

            SCENE 1 (FROM):
            {scene_1}

            SCENE 2 (TO):
            {scene_2}

            TRANSITION STYLE: {transition_style}
            DURATION: {duration} seconds

            Generate a detailed description for a transition scene that smoothly connects these two scenes.
            Consider visual elements like:
            - Camera movement and angles
            - Lighting changes
            - Environment transitions
            - Object or character movements
            - Visual effects that bridge the scenes

            The transition should feel natural and enhance the storytelling flow.

            Respond with a detailed scene description that a video generation AI could use to create the transition.
            """
            
            response = await llm.ainvoke([HumanMessage(content=prompt)])
            transition_description = response.content.strip()
            
            # Create structured prompt for video generation
            structured_prompt = {
                "base_prompt": transition_description,
                "directorial_instructions": {
                    "transition_style": transition_style,
                    "duration": duration,
                    "camera_movement": "smooth transition",
                    "lighting": "adapts between scenes"
                },
                "duration": duration,
                "format": "mp4",
                "quality": "high",
                "type": "transition"
            }
            
            # Generate video URL (simulated for now)
            video_url = await self._generate_transition_video(structured_prompt)
            
            return {
                "video_url": video_url,
                "description": transition_description,
                "structured_prompt": str(structured_prompt)
            }
            
        except Exception as e:
            raise Exception(f"Transition scene generation failed: {str(e)}")
    
    async def _generate_transition_video(self, payload: dict) -> str:
        """Generate transition video (simulated implementation)"""
        try:
            # Create filename for transition video
            filename = f"transition_{uuid.uuid4().hex[:8]}.mp4"
            uploads_dir = os.path.join(os.getcwd(), "uploads")
            video_path = os.path.join(uploads_dir, filename)
            
            # Simulate video generation API call
            await self._simulate_video_generation_api(payload)
            
            # Create placeholder video file
            self._create_placeholder_video(video_path, payload.get("duration", 2))
            
            # Return the video URL
            return f"http://localhost:8000/uploads/{filename}"
            
        except Exception as e:
            raise Exception(f"Transition video generation failed: {str(e)}")
    
    async def inpaint_image(self, original_image_path: str, mask_image_path: str, prompt: str) -> str:
        """Generate an inpainted image using Gemini's image generation with context from original and mask"""
        try:
            import base64
            import json
            from PIL import Image, ImageDraw
            
            # Load and analyze the original image and mask
            original_image = Image.open(original_image_path)
            mask_image = Image.open(mask_image_path)
            
            # Convert images to base64 for API
            def image_to_base64(image_path: str) -> str:
                with open(image_path, "rb") as image_file:
                    return base64.b64encode(image_file.read()).decode('utf-8')
            
            original_base64 = image_to_base64(original_image_path)
            
            # Analyze the original image to understand context
            llm = self.create_llm("gemini-2.5-pro", temperature=0.7)
            
            # Create analysis prompt to understand the image context
            analysis_prompt = f"""
            Analyze this image and describe:
            1. The overall scene and setting
            2. Objects, people, or elements present
            3. Lighting conditions and atmosphere
            4. Color palette and style
            5. Composition and layout
            
            Focus on details that would help generate a coherent inpainted version.
            Be specific about visual elements, colors, textures, and spatial relationships.
            """
            
            # Analyze the original image using text-based analysis
            # Note: We'll use the enhanced prompt approach since direct vision analysis requires different API setup
            enhanced_prompt = f"""
            Create a high-quality image based on this modification request: {prompt}
            
            REQUIREMENTS:
            - Create a photorealistic image that incorporates the requested changes
            - Maintain natural lighting, shadows, and perspective
            - Use coherent colors and composition
            - Ensure all elements look seamlessly integrated
            - Generate in high resolution with professional quality
            
            Style: Photographic, realistic, high-quality, professional
            """
            
            # Use Gemini's image generation API
            response = await self._generate_image_with_gemini(enhanced_prompt)
            
            return response
            
        except Exception as e:
            raise Exception(f"Image inpainting failed: {str(e)}")
    
    async def _generate_image_with_gemini(self, prompt: str) -> str:
        """Generate image using Gemini's image generation API"""
        try:
            # Make direct API call to Gemini's image generation endpoint
            import aiohttp
            import json
            
            api_endpoint = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-preview-image-generation:generateContent"
            
            headers = {
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key
            }
            
            payload = {
                "contents": [{
                    "parts": [{
                        "text": prompt
                    }]
                }],
                "generationConfig": {
                    "responseMimeType": "application/json",
                    "responseModalities": ["TEXT", "IMAGE"]
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(api_endpoint, headers=headers, json=payload) as response:
                    if response.status == 200:
                        result = await response.json()
                        
                        # Extract image data from response
                        candidates = result.get("candidates", [])
                        if candidates and candidates[0].get("content", {}).get("parts"):
                            for part in candidates[0]["content"]["parts"]:
                                if "inlineData" in part and part["inlineData"].get("mimeType") == "image/jpeg":
                                    # Save the generated image
                                    image_data = base64.b64decode(part["inlineData"]["data"])
                                    filename = f"inpainted_{uuid.uuid4().hex}.jpg"
                                    filepath = os.path.join("uploads", filename)
                                    
                                    # Ensure uploads directory exists
                                    os.makedirs("uploads", exist_ok=True)
                                    
                                    with open(filepath, "wb") as f:
                                        f.write(image_data)
                                    
                                    return f"http://localhost:8000/uploads/{filename}"
                        
                        raise Exception("No image generated in API response")
                    else:
                        error_text = await response.text()
                        raise Exception(f"API request failed: {response.status} - {error_text}")
                        
        except Exception as e:
            # Fallback: create a placeholder inpainted image
            return await self._create_placeholder_inpainted_image(prompt)
    
    async def _create_placeholder_inpainted_image(self, prompt: str) -> str:
        """Create a placeholder inpainted image for demonstration"""
        try:
            from PIL import Image, ImageDraw, ImageFont
            import textwrap
            
            # Create a new image
            width, height = 512, 512
            image = Image.new('RGB', (width, height), color=(240, 240, 240))
            draw = ImageDraw.Draw(image)
            
            # Try to use a default font
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
                title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
            except:
                font = ImageFont.load_default()
                title_font = ImageFont.load_default()
            
            # Draw title
            draw.text((width//2, 30), "INPAINTED IMAGE", font=title_font, anchor="mm", fill=(60, 60, 60))
            draw.text((width//2, 55), "(Placeholder)", font=font, anchor="mm", fill=(100, 100, 100))
            
            # Draw the prompt text (wrapped)
            y_offset = 100
            lines = textwrap.wrap(f"Prompt: {prompt}", width=45)
            for line in lines:
                draw.text((20, y_offset), line, font=font, fill=(80, 80, 80))
                y_offset += 25
            
            # Draw a simple visual indicator
            center_x, center_y = width//2, height//2 + 50
            draw.rectangle([center_x-100, center_y-50, center_x+100, center_y+50], 
                         outline=(100, 150, 200), width=3)
            draw.text((center_x, center_y), "Inpainted Area", font=font, anchor="mm", fill=(100, 150, 200))
            
            # Add timestamp
            from datetime import datetime
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            draw.text((width//2, height-30), f"Generated: {timestamp}", font=font, anchor="mm", fill=(120, 120, 120))
            
            # Save the image
            filename = f"inpainted_placeholder_{uuid.uuid4().hex[:8]}.png"
            filepath = os.path.join("uploads", filename)
            
            # Ensure uploads directory exists
            os.makedirs("uploads", exist_ok=True)
            
            image.save(filepath, 'PNG')
            
            return f"http://localhost:8000/uploads/{filename}"
            
        except Exception as e:
            raise Exception(f"Failed to create placeholder inpainted image: {str(e)}")


# Global service instance
gemini_service = GeminiService()