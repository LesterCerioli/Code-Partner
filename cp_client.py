import requests
import json
import re
from typing import Dict, List, Optional
from pathlib import Path
from config.settings import Config
from utils.file_ops import FileOperations
from utils.code_parser import CodeParser

class CodePartnerClient:
    def __init__(self, working_directory: str = None):
        self.base_url = Config.OLLAMA_BASE_URL
        self.model = Config.OLLAMA_MODEL
        
        
        if working_directory:
            self.working_directory = Path(working_directory).resolve()
        else:
            self.working_directory = Path.cwd()
        
        self.file_ops = FileOperations(self.working_directory)
        self.code_parser = CodeParser()
        
        print(f"📁 Working directory: {self.working_directory}")
    
    def change_working_directory(self, new_directory: str):
        """Changes the working directory"""
        self.working_directory = Path(new_directory).resolve()
        self.file_ops.set_base_path(new_directory)
        print(f"📁 New directory: {self.working_directory}")
    
    def generate_response(self, prompt: str, context: str = "", temperature: float = None) -> str:
        """Generates response from Ollama model"""
        if temperature is None:
            temperature = Config.DEFAULT_TEMPERATURE
        
        full_prompt = self._build_prompt(prompt, context)
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": Config.MAX_RESPONSE_LENGTH
            }
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=120
            )
            response.raise_for_status()
            return response.json()["response"]
        except requests.exceptions.ConnectionError:
            return "❌ Error: Could not connect to Ollama. Please check if the service is running."
        except requests.exceptions.Timeout:
            return "❌ Error: Timeout connecting to Ollama."
        except Exception as e:
            return f"❌ Error communicating with Ollama: {e}"
    
    def _build_prompt(self, prompt: str, context: str = "") -> str:
        """Builds the complete prompt for the model"""
        base_prompt = f"""You are a specialized programming assistant called Code Partner. Your task is to generate clean, efficient, well-documented code following best practices.

CURRENT DIRECTORY: {self.working_directory}

PROJECT CONTEXT:
{context}

USER INSTRUCTION: {prompt}

GUIDELINES:
1. Respond PRIMARILY with code, unless explanation is requested
2. Use clear comments when appropriate
3. Follow project patterns based on context
4. Include documentation when relevant
5. Consider performance and security

RESPONSE (code or requested explanation):"""
        return base_prompt
    
    def generate_code(self, prompt: str, target_file: str = None, context_files: List[str] = None) -> str:
        """Generates code based on prompt and context"""
        context = self._build_context(context_files)
        response = self.generate_response(prompt, context)
        
        
        if target_file and self._is_complete_code(response):
            extracted_code = self._extract_code(response)
            success = self.file_ops.write_file(target_file, extracted_code)
            if success:
                return f"✅ Code generated and saved to: {target_file}\n\n{response}"
            else:
                return f"❌ Error saving file. Generated code:\n\n{response}"
        
        return response
    
    def _build_context(self, context_files: List[str] = None) -> str:
        """Builds context for the prompt"""
        context = ""
        
        
        dir_info = self.file_ops.get_current_directory_info()
        context += f"📊 DIRECTORY INFORMATION:\n"
        context += f"   Path: {dir_info['current_directory']}\n"
        context += f"   Detected files: {dir_info['files_count']}\n"
        context += f"   Approximate size: {dir_info['directory_size']} bytes\n\n"
        
        
        structure = self.file_ops.get_project_structure()
        context += f"📁 PROJECT STRUCTURE ({len(structure['files'])} files):\n"
        for file_path in sorted(structure['files'])[:15]:  # Limit to avoid being too large
            context += f"   📄 {file_path}\n"
        if len(structure['files']) > 15:
            context += f"   ... and {len(structure['files']) - 15} more files\n"
        context += "\n"
        
        
        if context_files:
            context += "📋 CONTEXT FILES CONTENT:\n"
            for file_path in context_files:
                content = self.file_ops.read_file(file_path)
                if content:
                    
                    analysis = self.code_parser.analyze_code_context(content)
                    language = self.code_parser.detect_language(content, Path(file_path).suffix)
                    
                    context += f"\n--- {file_path} ({language.upper()}) ---\n"
                    context += f"Functions: {[f['name'] for f in analysis['functions']]}\n"
                    context += f"Classes: {[c['name'] for c in analysis['classes']]}\n"
                    context += f"Imports: {analysis['imports'][:10]}\n"
                    
                    
                    if len(content) < 5000:  # 5000 character limit
                        context += f"Content:\n```{language}\n{content}\n```\n"
                    else:
                        context += f"Content (first 100 lines):\n```{language}\n"
                        context += '\n'.join(content.split('\n')[:100]) + "\n```\n"
                        context += f"... ({len(content.splitlines()) - 100} remaining lines)\n"
        
        return context
    
    def _extract_code(self, response: str) -> str:
        """Extracts code from markdown code blocks"""
        
        code_blocks = self.code_parser.extract_code_blocks(response)
        if code_blocks:
            return code_blocks[0]['code']
        
        
        return response
    
    def _is_complete_code(self, code: str) -> bool:
        """Checks if the text appears to be complete code"""
        code_blocks = self.code_parser.extract_code_blocks(code)
        if code_blocks:
            return True
        
        
        has_structure = any(keyword in code for keyword in 
                           ['def ', 'class ', 'import ', 'from ', 'function ', 
                            'const ', 'let ', 'var ', 'public ', 'private ', 
                            'protected ', 'interface ', 'struct ', 'enum '])
        return has_structure
    
    def analyze_project(self, directory: str = "") -> Dict:
        """Analyzes the current project"""
        structure = self.file_ops.get_project_structure(directory)
        
        
        sample_files = structure['files'][:10]  # Analyze only the first 10 files
        total_complexity = {
            'functions': 0,
            'classes': 0,
            'imports': 0,
            'total_lines': 0,
            'code_lines': 0
        }
        
        languages = {}
        
        for file_path in sample_files:
            content = self.file_ops.read_file(file_path)
            if content:
                language = self.code_parser.detect_language(content, Path(file_path).suffix)
                languages[language] = languages.get(language, 0) + 1
                
                complexity = self.code_parser.calculate_complexity(content)
                for key in total_complexity:
                    total_complexity[key] += complexity.get(key, 0)
        
        analysis = {
            'current_directory': str(self.working_directory),
            'structure': structure,
            'files_count': len(structure['files']),
            'directories_count': len(structure['directories']),
            'total_size': self.file_ops.get_directory_size(directory),
            'languages': languages,
            'complexity_metrics': total_complexity
        }
        return analysis
    
    def get_code_suggestions(self, file_path: str) -> str:
        """Gets improvement suggestions for a file"""
        content = self.file_ops.read_file(file_path)
        if not content:
            return "❌ File not found or empty"
        
        analysis = self.code_parser.analyze_code_context(content)
        complexity = self.code_parser.calculate_complexity(content)
        language = self.code_parser.detect_language(content, Path(file_path).suffix)
        
        prompt = f"""
        Analyze the following {language.upper()} code and provide practical improvement suggestions:
        
        FILE: {file_path}
        LANGUAGE: {language}
        
        CONTENT:
        ```{language}
        {content}
        ```
        
        METRICS:
        - Functions: {len(analysis['functions'])}
        - Classes: {len(analysis['classes'])}
        - Lines: {analysis['line_count']} ({analysis['non_empty_lines']} code lines)
        - Imports: {len(analysis['imports'])}
        
        FOCUS ON SUGGESTIONS:
        1. Best practices and language patterns
        2. Performance and efficiency
        3. Readability and organization
        4. Potential bugs or vulnerabilities
        5. Specific refactoring suggestions
        6. Documentation and comments
        
        Provide practical and actionable suggestions.
        """
        
        return self.generate_response(prompt, str(analysis))
    
    def explain_code(self, file_path: str) -> str:
        """Explains the code in a file"""
        content = self.file_ops.read_file(file_path)
        if not content:
            return "❌ File not found or empty"
        
        language = self.code_parser.detect_language(content, Path(file_path).suffix)
        
        prompt = f"""
        Explain the following {language.upper()} code clearly and in detail:
        
        FILE: {file_path}
        
        CODE:
        ```{language}
        {content}
        ```
        
        Provide:
        1. Overall purpose of the code
        2. Main functions/classes and their responsibilities
        3. Execution flow
        4. Dependencies and imports
        5. Important or complex points
        
        Be clear and educational.
        """
        
        return self.generate_response(prompt)
    
    def list_available_models(self) -> List[str]:
        """Lists available models in Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
            return []
        except:
            return []