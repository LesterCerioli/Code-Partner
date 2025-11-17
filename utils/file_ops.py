import os
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any
import json

class FileOperations:
    def __init__(self, base_path: Path = None):
        
        self.base_path = base_path or Path.cwd()
    
    def set_base_path(self, new_path: str):
        """Changes the base directory for operations"""
        self.base_path = Path(new_path).resolve()
    
    def read_file(self, file_path: str) -> Optional[str]:
        """Reads a file and returns its content"""
        try:
            full_path = self.base_path / file_path
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return None
    
    def write_file(self, file_path: str, content: str) -> bool:
        """Writes content to a file"""
        try:
            full_path = self.base_path / file_path
            full_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ File saved: {full_path}")
            return True
        except Exception as e:
            print(f"❌ Error writing file {file_path}: {e}")
            return False
    
    def file_exists(self, file_path: str) -> bool:
        """Checks if a file exists"""
        full_path = self.base_path / file_path
        return full_path.exists() and full_path.is_file()
    
    def directory_exists(self, directory: str) -> bool:
        """Checks if a directory exists"""
        full_path = self.base_path / directory
        return full_path.exists() and full_path.is_dir()
    
    def list_files(self, directory: str = "", extensions: List[str] = None) -> List[str]:
        """Lists files in a directory"""
        if extensions is None:
            extensions = ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.html', '.css', 
                         '.json', '.txt', '.md', '.yml', '.yaml', '.xml', '.sql', '.rb',
                         '.php', '.go', '.rs', '.swift', '.kt']
        
        dir_path = self.base_path / directory
        files = []
        
        try:
            for ext in extensions:
                pattern = f"**/*{ext}" if directory else f"*{ext}"
                files.extend([str(p.relative_to(self.base_path)) 
                             for p in dir_path.glob(pattern) if p.is_file()])
        except Exception as e:
            print(f"Error listing files: {e}")
        
        return files
    
    def get_project_structure(self, directory: str = "") -> Dict[str, Any]:
        """Returns the project structure as a dictionary"""
        dir_path = self.base_path / directory
        structure = {
            'base_directory': str(self.base_path),
            'files': [],
            'directories': []
        }
        
        try:
            for item in dir_path.rglob('*'):
                if item.is_file():
                    rel_path = str(item.relative_to(self.base_path))
                    structure['files'].append(rel_path)
                elif item.is_dir():
                    rel_path = str(item.relative_to(self.base_path))
                    structure['directories'].append(rel_path)
        except Exception as e:
            print(f"Error analyzing structure: {e}")
        
        return structure
    
    def get_current_directory_info(self) -> Dict[str, Any]:
        """Returns information about the current directory"""
        return {
            'current_directory': str(self.base_path),
            'files_count': len(self.list_files()),
            'directory_size': self.get_directory_size()
        }
    
    def get_directory_size(self, directory: str = "") -> int:
        """Calculates the total directory size in bytes"""
        dir_path = self.base_path / directory
        total_size = 0
        
        try:
            for file_path in dir_path.rglob('*'):
                if file_path.is_file():
                    total_size += file_path.stat().st_size
        except Exception as e:
            print(f"Error calculating directory size: {e}")
        
        return total_size
    
    def create_directory(self, directory: str) -> bool:
        """Creates a directory"""
        try:
            full_path = self.base_path / directory
            full_path.mkdir(parents=True, exist_ok=True)
            return True
        except Exception as e:
            print(f"Error creating directory {directory}: {e}")
            return False
    
    def delete_file(self, file_path: str) -> bool:
        """Deletes a file"""
        try:
            full_path = self.base_path / file_path
            if full_path.exists():
                full_path.unlink()
                return True
            return False
        except Exception as e:
            print(f"Error deleting file {file_path}: {e}")
            return False
    
    def copy_file(self, source_path: str, dest_path: str) -> bool:
        """Copies a file"""
        try:
            source_full = self.base_path / source_path
            dest_full = self.base_path / dest_path
            
            dest_full.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_full, dest_full)
            return True
        except Exception as e:
            print(f"Error copying file {source_path} to {dest_path}: {e}")
            return False
    
    def find_files_by_pattern(self, pattern: str, directory: str = "") -> List[str]:
        """Finds files by pattern (glob)"""
        try:
            dir_path = self.base_path / directory
            files = [str(p.relative_to(self.base_path)) 
                    for p in dir_path.rglob(pattern) if p.is_file()]
            return files
        except Exception as e:
            print(f"Error searching files with pattern {pattern}: {e}")
            return []