import ast
import re
from typing import Dict, List, Any, Optional

class CodeParser:
    @staticmethod
    def extract_functions(file_content: str) -> List[Dict[str, Any]]:
        """Extracts functions from a Python file"""
        try:
            tree = ast.parse(file_content)
            functions = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append({
                        'name': node.name,
                        'lineno': node.lineno,
                        'args': [arg.arg for arg in node.args.args],
                        'docstring': ast.get_docstring(node),
                        'type': 'function'
                    })
            
            return functions
        except SyntaxError as e:
            print(f"❌ Syntax error while parsing code: {e}")
            return []
        except Exception as e:
            print(f"❌ Error extracting functions: {e}")
            return []
    
    @staticmethod
    def extract_classes(file_content: str) -> List[Dict[str, Any]]:
        """Extracts classes from a Python file"""
        try:
            tree = ast.parse(file_content)
            classes = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    methods = []
                    for item in node.body:
                        if isinstance(item, ast.FunctionDef):
                            methods.append(item.name)
                    
                    classes.append({
                        'name': node.name,
                        'lineno': node.lineno,
                        'methods': methods,
                        'docstring': ast.get_docstring(node),
                        'type': 'class'
                    })
            
            return classes
        except SyntaxError:
            return []
        except Exception as e:
            print(f"Error extracting classes: {e}")
            return []
    
    @staticmethod
    def extract_imports(file_content: str) -> List[str]:
        """Extracts imports from a Python file"""
        try:
            tree = ast.parse(file_content)
            imports = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ''
                    for alias in node.names:
                        full_import = f"{module}.{alias.name}" if module else alias.name
                        imports.append(full_import)
            
            return imports
        except SyntaxError:
            return []
        except Exception as e:
            print(f"Error extracting imports: {e}")
            return []
    
    @staticmethod
    def analyze_code_context(file_content: str) -> Dict[str, Any]:
        """Analyzes the code context"""
        functions = CodeParser.extract_functions(file_content)
        classes = CodeParser.extract_classes(file_content)
        imports = CodeParser.extract_imports(file_content)
        
        lines = file_content.splitlines()
        line_count = len(lines)
        non_empty_lines = len([line for line in lines if line.strip()])
        
        return {
            'functions': functions,
            'classes': classes,
            'imports': imports,
            'line_count': line_count,
            'non_empty_lines': non_empty_lines,
            'empty_lines': line_count - non_empty_lines,
            'has_classes': len(classes) > 0,
            'has_functions': len(functions) > 0
        }
    
    @staticmethod
    def detect_language(file_content: str, file_extension: str = "") -> str:
        """Detects programming language based on content and file extension"""
        
        extension_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.ts': 'typescript',
            '.java': 'java',
            '.cpp': 'c++',
            '.c': 'c',
            '.html': 'html',
            '.css': 'css',
            '.rb': 'ruby',
            '.php': 'php',
            '.go': 'go',
            '.rs': 'rust',
            '.swift': 'swift',
            '.kt': 'kotlin'
        }
        
        if file_extension in extension_map:
            return extension_map[file_extension]
        
        
        content_lower = file_content.lower()
        
        if 'def ' in content_lower and 'import ' in content_lower:
            return 'python'
        elif 'function ' in content_lower and ('const ' in content_lower or 'let ' in content_lower):
            return 'javascript'
        elif 'public class ' in content_lower or 'private class ' in content_lower:
            return 'java'
        elif '#include ' in content_lower:
            return 'c++'
        elif '<?php' in content_lower:
            return 'php'
        elif 'func ' in content_lower and 'package ' in content_lower:
            return 'go'
        elif 'fn ' in content_lower and 'fn main' in content_lower:
            return 'rust'
        
        return 'unknown'
    
    @staticmethod
    def extract_code_blocks(text: str) -> List[Dict[str, str]]:
        """Extracts code blocks from markdown text"""
        code_blocks = []
        pattern = r'```(\w+)?\s*(.*?)```'
        
        matches = re.finditer(pattern, text, re.DOTALL)
        
        for match in matches:
            language = match.group(1) or 'text'
            code = match.group(2).strip()
            code_blocks.append({
                'language': language,
                'code': code
            })
        
        return code_blocks
    
    @staticmethod
    def calculate_complexity(file_content: str) -> Dict[str, Any]:
        """Calculates code complexity metrics"""
        try:
            tree = ast.parse(file_content)
            
            function_count = 0
            class_count = 0
            import_count = 0
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    function_count += 1
                elif isinstance(node, ast.ClassDef):
                    class_count += 1
                elif isinstance(node, (ast.Import, ast.ImportFrom)):
                    import_count += 1
            
            lines = file_content.splitlines()
            total_lines = len(lines)
            code_lines = len([line for line in lines if line.strip() and not line.strip().startswith('#')])
            comment_lines = len([line for line in lines if line.strip().startswith('#')])
            
            return {
                'functions': function_count,
                'classes': class_count,
                'imports': import_count,
                'total_lines': total_lines,
                'code_lines': code_lines,
                'comment_lines': comment_lines,
                'comment_ratio': comment_lines / code_lines if code_lines > 0 else 0
            }
        except Exception as e:
            print(f"Error calculating complexity: {e}")
            return {
                'functions': 0,
                'classes': 0,
                'imports': 0,
                'total_lines': 0,
                'code_lines': 0,
                'comment_lines': 0,
                'comment_ratio': 0
            }