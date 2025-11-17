#!/bin/bash

set -e  # Exit on error

echo ""
echo "🚀 CODE PARTNER - AUTOMATED INSTALLATION"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Log functions
log_info() { echo -e "${BLUE}ℹ️  $1${NC}"; }
log_success() { echo -e "${GREEN}✅ $1${NC}"; }
log_warning() { echo -e "${YELLOW}⚠️  $1${NC}"; }
log_error() { echo -e "${RED}❌ $1${NC}"; }

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    log_error "Do not run as root/sudo. The script will request permission when needed."
    exit 1
fi

# Current directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
log_info "Script directory: $SCRIPT_DIR"

# Check required files
check_required_files() {
    local missing_files=()
    
    for file in "main.py" "cp_client.py" "config/settings.py" "utils/file_ops.py" "utils/code_parser.py"; do
        if [ ! -f "$SCRIPT_DIR/$file" ]; then
            missing_files+=("$file")
        fi
    done
    
    if [ ${#missing_files[@]} -ne 0 ]; then
        log_error "Required files not found:"
        for file in "${missing_files[@]}"; do
            echo "  - $file"
        done
        exit 1
    fi
}

log_info "Checking required files..."
check_required_files
log_success "All required files found"

# Check system dependencies
check_system_dependencies() {
    log_info "Checking system dependencies..."
    
    local missing_deps=()
    
    for cmd in git ssh; do
        if ! command -v $cmd &> /dev/null; then
            missing_deps+=("$cmd")
        fi
    done
    
    # Ollama is optional at installation time
    if ! command -v ollama &> /dev/null; then
        log_warning "Ollama not found. You will need to install it later."
    else
        log_success "Ollama found"
    fi
    
    if [ ${#missing_deps[@]} -ne 0 ]; then
        log_error "Dependencies not found: ${missing_deps[*]}"
        echo "Install with:"
        for dep in "${missing_deps[@]}"; do
            echo "  - $dep: sudo apt-get install $dep (Ubuntu/Debian)"
        done
        exit 1
    fi
    
    log_success "All system dependencies found"
}

check_system_dependencies

# Install Python dependencies
install_python_dependencies() {
    log_info "Installing Python dependencies..."
    
    # Check if requirements.txt exists
    if [ ! -f "$SCRIPT_DIR/requirements.txt" ]; then
        log_warning "requirements.txt not found, creating default..."
        cat > "$SCRIPT_DIR/requirements.txt" << EOF
requests>=2.31.0
python-dotenv>=1.0.0
gitpython>=3.1.30
pexpect>=4.8.0
EOF
    fi
    
    # Check if pip is available
    if ! command -v pip3 &> /dev/null; then
        log_error "pip3 not found. Install with: sudo apt-get install python3-pip"
        exit 1
    fi
    
    # Install dependencies
    if pip3 install -r "$SCRIPT_DIR/requirements.txt"; then
        log_success "Python dependencies installed successfully"
    else
        log_error "Failed to install Python dependencies"
        exit 1
    fi
}

install_python_dependencies

# Make scripts executable
make_scripts_executable() {
    log_info "Setting up scripts as executable..."
    
    for script in "main.py" "interactive.py"; do
        if [ -f "$SCRIPT_DIR/$script" ]; then
            chmod +x "$SCRIPT_DIR/$script"
            log_success "$script configured as executable"
        else
            log_warning "$script not found, skipping..."
        fi
    done
}

make_scripts_executable

# Create global symbolic links
create_global_links() {
    log_info "Creating global symbolic links..."
    
    # Check if /usr/local/bin exists and is writable
    if [ ! -w "/usr/local/bin" ]; then
        log_info "Requesting sudo permission to create links in /usr/local/bin..."
    fi
    
    # Create links with sudo if necessary
    for script in "main.py" "interactive.py"; do
        if [ -f "$SCRIPT_DIR/$script" ]; then
            local cmd_name="cp-${script%.py}"  # cp-main -> cp-partner?
            
            # Rename cp-main to cp-partner
            if [ "$script" = "main.py" ]; then
                cmd_name="cp-partner"
            elif [ "$script" = "interactive.py" ]; then
                cmd_name="cp-interactive"
            fi
            
            sudo ln -sf "$SCRIPT_DIR/$script" "/usr/local/bin/$cmd_name"
            sudo chmod +x "/usr/local/bin/$cmd_name"
            log_success "Link created: $cmd_name -> $SCRIPT_DIR/$script"
        fi
    done
}

create_global_links

# Setup configuration directory
setup_config_dir() {
    log_info "Setting up configuration directory..."
    
    local config_dir="$HOME/.config/code-partner"
    mkdir -p "$config_dir"
    
    # Create config.json if it doesn't exist
    local config_file="$config_dir/config.json"
    if [ ! -f "$config_file" ]; then
        cat > "$config_file" << EOF
{
  "model": "codellama:7b",
  "base_url": "http://localhost:11434"
}
EOF
        log_success "Configuration file created: $config_file"
    else
        log_info "Configuration file already exists: $config_file"
    fi
    
    # Set permissions
    chmod 600 "$config_file"
    log_success "Configuration permissions set"
}

setup_config_dir

# Final verification
final_check() {
    log_info "Performing final check..."
    
    # Test if commands are available
    if command -v cp-partner &> /dev/null; then
        log_success "Command 'cp-partner' available globally"
    else
        log_error "Command 'cp-partner' not found"
        exit 1
    fi
    
    if command -v cp-interactive &> /dev/null; then
        log_success "Command 'cp-interactive' available globally"
    else
        log_warning "Command 'cp-interactive' not found"
    fi
    
    # Check Ollama
    if command -v ollama &> /dev/null; then
        log_success "Ollama is installed"
        # Test if service is running
        if curl -s http://localhost:11434/api/tags > /dev/null; then
            log_success "Ollama service is running"
        else
            log_warning "Ollama installed but service is not running"
            echo "  Start with: ollama serve"
        fi
    else
        log_warning "Ollama is not installed"
        echo "  Install with: curl -fsSL https://ollama.ai/install.sh | sh"
    fi
}

final_check

# Installation summary
echo ""
echo "🎉 INSTALLATION COMPLETED SUCCESSFULLY!"
echo "======================================"
log_success "Code Partner installed globally"
echo ""
echo "🚀 HOW TO USE:"
echo "   cp-partner --setup                    # Git repository setup"
echo "   cp-partner \"create Python function\"   # Code generation"
echo "   cp-partner -d /project \"create API\"   # In specific directory"
echo "   cp-interactive                        # Interactive mode"
echo ""
echo "🔧 USEFUL COMMANDS:"
echo "   cp-partner --config model deepseek-coder  # Change model"
echo "   cp-partner -a .                          # Analyze project"
echo "   cp-partner -s file.py                    # File suggestions"
echo ""
echo "📝 NEXT STEPS:"
echo "   1. Configure your repository: cp-partner --setup"
echo "   2. Download a model: ollama pull codellama:7b"
echo "   3. Test: cp-partner \"create hello world in Python\" -f hello.py"
echo ""
echo "❓ HELP:"
echo "   cp-partner --help                      # See all commands"
echo ""

# Quick test (optional)
read -p "🤔 Do you want to test the installation now? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    log_info "Running quick test..."
    if cp-partner --help > /dev/null 2>&1; then
        log_success "Test passed! Code Partner is working."
    else
        log_error "Test failed. Please check the installation."
    fi
fi

echo ""
log_success "Code Partner ready to use! 🎊"