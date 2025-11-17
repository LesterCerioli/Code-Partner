import subprocess
import os
import re
from pathlib import Path
from typing import List, Optional, Tuple, Dict
from ssh_handler import SSHHandler

class GitManager:
    def __init__(self):
        self.ssh_handler = SSHHandler()
        self.current_repo_path: Optional[Path] = None
    
    def clone_repository(self, ssh_url: str, target_path: str, passphrase: str) -> Tuple[bool, str]:
        """
        Clones a repository via SSH
        Returns: (success, message)
        """
        try:
            target_path = Path(target_path).resolve()
            
            
            if target_path.exists():
                if any(target_path.iterdir()):
                    return False, f"❌ Directory {target_path} already exists and is not empty"
            
            
            print("🔑 Configuring SSH...")
            ssh_success, ssh_message = self.ssh_handler.setup_ssh_for_repo(ssh_url, passphrase)
            
            if not ssh_success:
                return False, f"❌ SSH configuration failed: {ssh_message}"
            
            
            print("🔍 Testing SSH connection...")
            if not self.ssh_handler.test_ssh_connection(ssh_url):
                return False, "❌ Could not connect via SSH. Please check the URL and keys."
            
            
            target_path.parent.mkdir(parents=True, exist_ok=True)
            
            
            print(f"📥 Cloning repository: {ssh_url}")
            result = subprocess.run(
                ['git', 'clone', ssh_url, str(target_path)],
                capture_output=True,
                text=True,
                timeout=300  # 5 minutes timeout
            )
            
            if result.returncode == 0:
                self.current_repo_path = target_path
                return True, f"✅ Repository cloned successfully at: {target_path}"
            else:
                error_msg = result.stderr.strip()
                return False, f"❌ Clone error: {error_msg}"
                
        except subprocess.TimeoutExpired:
            return False, "❌ Timeout: Clone took too long"
        except Exception as e:
            return False, f"❌ Unexpected error: {str(e)}"
    
    def get_branches(self, repo_path: str) -> Tuple[bool, List[str]]:
        """Gets list of branches from the repository"""
        try:
            repo_path = Path(repo_path)
            
            if not (repo_path / '.git').exists():
                return False, ["❌ Not a Git repository"]
            
            result = subprocess.run(
                ['git', 'branch', '-a'],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                branches = []
                for line in result.stdout.split('\n'):
                    line = line.strip()
                    if line and not line.startswith('*'):
                        # Remove 'remotes/origin/' from the beginning if it exists
                        branch = re.sub(r'^\s*remotes/origin/', '', line)
                        branches.append(branch)
                
                return True, sorted(branches)
            else:
                return False, [f"Error: {result.stderr.strip()}"]
                
        except Exception as e:
            return False, [f"Error: {str(e)}"]
    
    def create_branch(self, repo_path: str, new_branch: str, base_branch: str) -> Tuple[bool, str]:
        """Creates a new branch based on an existing branch"""
        try:
            repo_path = Path(repo_path)
            
            
            result = subprocess.run(
                ['git', 'checkout', base_branch],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                return False, f"❌ Could not checkout branch {base_branch}"
            
            
            result = subprocess.run(
                ['git', 'pull', 'origin', base_branch],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            
            result = subprocess.run(
                ['git', 'checkout', '-b', new_branch],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, f"✅ Branch '{new_branch}' created successfully from '{base_branch}'"
            else:
                return False, f"❌ Error creating branch: {result.stderr.strip()}"
                
        except Exception as e:
            return False, f"❌ Unexpected error: {str(e)}"
    
    def get_repo_info(self, repo_path: str) -> Dict[str, str]:
        """Gets repository information"""
        try:
            repo_path = Path(repo_path)
            info = {}
            
            
            result = subprocess.run(
                ['git', 'config', '--get', 'remote.origin.url'],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            info['remote_url'] = result.stdout.strip() if result.returncode == 0 else "N/A"
            
            
            result = subprocess.run(
                ['git', 'branch', '--show-current'],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            info['current_branch'] = result.stdout.strip() if result.returncode == 0 else "N/A"
            
            
            result = subprocess.run(
                ['git', 'status', '--short'],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            info['has_changes'] = "Yes" if result.stdout.strip() else "No"
            
            return info
            
        except Exception:
            return {"error": "Could not retrieve information"}
    
    def checkout_branch(self, repo_path: str, branch: str) -> Tuple[bool, str]:
        """Checks out an existing branch"""
        try:
            result = subprocess.run(
                ['git', 'checkout', branch],
                cwd=repo_path,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, f"✅ Checkout to branch '{branch}' completed"
            else:
                return False, f"❌ Checkout error: {result.stderr.strip()}"
                
        except Exception as e:
            return False, f"❌ Error: {str(e)}"