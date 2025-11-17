import os
import subprocess
from pathlib import Path
from typing import Tuple
from config.settings import Config

class SSHHandler:
    def __init__(self):
        # ✅ Use EXISTING variables from settings
        self.private_key_path = Path(Config.SSH_PRIVATE_KEY_PATH)
    
    def setup_ssh_for_repo(self, ssh_url: str, passphrase: str) -> Tuple[bool, str]:
        """
        Configure SSH - SUPER SIMPLE method
        """
        try:
            print(f"🔑 Using SSH key: {self.private_key_path}")
            
            # 1. Check if key exists
            if not self.private_key_path.exists():
                return False, f"SSH key not found: {self.private_key_path}"
            
            # 2. Test if it's already working
            if self.test_ssh_connection(ssh_url):
                return True, "SSH is already configured and working"
            
            # 3. If not, try to add the key
            print("🔐 Trying to add SSH key...")
            success = self._add_ssh_key(passphrase)
            
            if success:
                return True, "SSH key added successfully"
            else:
                return False, "Failed to add SSH key"
                
        except Exception as e:
            return False, f"SSH Error: {str(e)}"
    
    def _add_ssh_key(self, passphrase: str) -> bool:
        """Add SSH key - DIRECT method"""
        try:
            process = subprocess.Popen(
                ['ssh-add', str(self.private_key_path)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            stdout, stderr = process.communicate(input=passphrase + '\n', timeout=10)
            return process.returncode == 0
            
        except Exception:
            return False
    
    def test_ssh_connection(self, ssh_url: str) -> bool:
        """Test SSH connection"""
        try:
            domain = ssh_url.split('@')[1].split(':')[0]
            result = subprocess.run(
                ['ssh', '-o', 'BatchMode=yes', '-T', f'git@{domain}'],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode in [0, 1]
        except:
            return False