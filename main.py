#!/usr/bin/env python3
import argparse
import sys
import os
from pathlib import Path
from cp_client import CodePartnerClient
from git_manager import GitManager

def setup_repository_interactive():
    """Interactive flow for repository setup"""
    git_mgr = GitManager()
    
    print("\n" + "="*60)
    print("🚀 GIT REPOSITORY SETUP - CODE PARTNER")
    print("="*60)
    
    
    ssh_url = input("\n🔗 SSH repository URL (git@github.com:user/repo.git): ").strip()
    if not ssh_url:
        print("❌ URL is required")
        return None
    
    
    import getpass
    passphrase = getpass.getpass("🔐 SSH key passphrase: ")
    
    
    default_path = Path.cwd() / Path(ssh_url).stem
    target_path = input(f"📁 Path to clone to [default: {default_path}]: ").strip()
    if not target_path:
        target_path = default_path
    
    
    print(f"\n📋 Confirmation:")
    print(f"   URL: {ssh_url}")
    print(f"   Destination: {target_path}")
    confirm = input("\n✅ Confirm clone? (y/N): ").strip().lower()
    
    if confirm not in ['s', 'sim', 'y', 'yes']:
        print("❌ Operation cancelled")
        return None
    
    
    print("\n⏳ Cloning repository...")
    success, message = git_mgr.clone_repository(ssh_url, target_path, passphrase)
    
    print(message)
    
    if success:
        return str(target_path)
    else:
        return None

def branch_management_interactive(repo_path: str):
    """Interactive branch management"""
    git_mgr = GitManager()
    
    print(f"\n🌿 BRANCH MANAGEMENT")
    print("="*40)
    
    
    success, branches = git_mgr.get_branches(repo_path)
    
    if not success:
        print(f"❌ {branches[0]}")
        return repo_path
    
    print("\n📋 Available branches:")
    for i, branch in enumerate(branches[:20], 1):  # Limit to 20 branches
        print(f"   {i:2d}. {branch}")
    
    if len(branches) > 20:
        print(f"   ... and {len(branches) - 20} more branches")
    
    
    print("\n🔧 Options:")
    print("   1. Create new branch")
    print("   2. Use existing branch")
    print("   3. Keep as is")
    
    choice = input("\n🎯 Choose an option [1-3]: ").strip()
    
    if choice == "1":
        
        new_branch = input("🌱 New branch name: ").strip()
        if not new_branch:
            print("❌ Branch name is required")
            return repo_path
        
        print("\n📋 Available base branches:")
        for i, branch in enumerate(branches[:15], 1):
            print(f"   {i:2d}. {branch}")
        
        base_choice = input("\n🔗 Choose base branch (number or name): ").strip()
        
        
        try:
            base_index = int(base_choice) - 1
            if 0 <= base_index < len(branches):
                base_branch = branches[base_index]
            else:
                base_branch = base_choice
        except ValueError:
            base_branch = base_choice
        
        
        success, message = git_mgr.create_branch(repo_path, new_branch, base_branch)
        print(message)
        
    elif choice == "2":
        
        branch_choice = input("🔗 Branch name to use: ").strip()
        if branch_choice:
            success, message = git_mgr.checkout_branch(repo_path, branch_choice)
            print(message)
    
    return repo_path

def main():
    parser = argparse.ArgumentParser(
        description="🤖 Code Partner - AI Assistant with Git SSH support",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Usage examples:
  cp-partner --setup                    # Interactive repository setup
  cp-partner "create Python function" -f utils.py
  cp-partner -d /path/project "create API" -f app.py
  cp-partner --analyze .                # Analyze directory
        """
    )
    
    parser.add_argument("prompt", nargs="?", help="Description of code to generate")
    parser.add_argument("-f", "--file", help="Target file to save code")
    parser.add_argument("-c", "--context", nargs="+", help="Context files")
    parser.add_argument("-d", "--directory", help="Working directory (default: current)")
    parser.add_argument("-a", "--analyze", help="Analyze a directory")
    parser.add_argument("-s", "--suggest", help="Get suggestions for a file")
    parser.add_argument("--setup", action="store_true", help="Interactive Git repository setup")
    parser.add_argument("--config", nargs=2, metavar=("KEY", "VALUE"), 
                       help="Configure options: model, base_url")
    
    args = parser.parse_args()
    
    
    if args.config:
        from config.settings import Config
        key, value = args.config
        if key in ['model', 'base_url']:
            Config.save_config(**{key: value})
            print(f"✅ Configuration updated: {key} = {value}")
            return
        else:
            print("❌ Invalid configuration key. Use: model or base_url")
            return
    
    
    if args.setup:
        repo_path = setup_repository_interactive()
        if repo_path:
            repo_path = branch_management_interactive(repo_path)
            print(f"\n🎉 Setup complete! Directory: {repo_path}")
            
            
            use_cp = input("\n🤖 Use Code Partner in this directory? (y/N): ").strip().lower()
            if use_cp in ['s', 'sim', 'y', 'yes']:
                args.directory = repo_path
                # Continue to normal flow
            else:
                return
        else:
            return
    
    
    cp = CodePartnerClient(args.directory)
    
    if args.analyze:
        analysis = cp.analyze_project(args.analyze)
        print("📊 Project analysis:")
        print(f"   📁 Directory: {analysis['current_directory']}")
        print(f"   📄 Files: {analysis['files_count']}")
        print(f"   📂 Directories: {analysis['directories_count']}")
        print(f"   💾 Total size: {analysis['total_size']} bytes")
        
        
        git_mgr = GitManager()
        repo_info = git_mgr.get_repo_info(analysis['current_directory'])
        if 'error' not in repo_info:
            print("\n🌿 Git information:")
            print(f"   🔗 Remote: {repo_info.get('remote_url', 'N/A')}")
            print(f"   🌿 Branch: {repo_info.get('current_branch', 'N/A')}")
            print(f"   📝 Changes: {repo_info.get('has_changes', 'N/A')}")
    
    elif args.suggest:
        suggestions = cp.get_code_suggestions(args.suggest)
        print(f"💡 Suggestions for {args.suggest}:")
        print(suggestions)
    
    elif args.prompt:
        result = cp.generate_code(args.prompt, args.file, args.context)
        print(result)
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()