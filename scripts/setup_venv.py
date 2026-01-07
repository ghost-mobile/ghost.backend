#!/usr/bin/env python3
"""
GHOST Backend - Virtual Environment Setup Script
Version: 1.0.0

This script sets up a virtual environment and installs dependencies.
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


class VenvSetup:
    """Virtual environment setup manager."""
    
    def __init__(self):
        self.venv_path = Path("venv")
        self.system = platform.system().lower()
        self.python_executable = sys.executable
    
    def print_header(self):
        """Print the header."""
        print(f"{Colors.BOLD}{Colors.BLUE}")
        print("=" * 60)
        print("🐍 GHOST Backend - Virtual Environment Setup")
        print("=" * 60)
        print(f"{Colors.END}")
    
    def print_success(self, message: str):
        """Print success message."""
        print(f"{Colors.GREEN}✓{Colors.END} {message}")
    
    def print_error(self, message: str):
        """Print error message."""
        print(f"{Colors.RED}✗{Colors.END} {message}")
    
    def print_info(self, message: str):
        """Print info message."""
        print(f"{Colors.BLUE}ℹ{Colors.END} {message}")
    
    def print_warning(self, message: str):
        """Print warning message."""
        print(f"{Colors.YELLOW}⚠{Colors.END} {message}")
    
    def check_python_version(self) -> bool:
        """Check if Python version is compatible."""
        version = sys.version_info
        if version.major == 3 and version.minor >= 9:
            self.print_success(f"Python {version.major}.{version.minor}.{version.micro} is compatible")
            return True
        else:
            self.print_error(f"Python {version.major}.{version.minor}.{version.micro} is not supported. Requires Python 3.9+")
            return False
    
    def create_venv(self) -> bool:
        """Create virtual environment."""
        try:
            if self.venv_path.exists():
                self.print_warning("Virtual environment already exists. Removing...")
                if self.system == "windows":
                    subprocess.run(["rmdir", "/s", "/q", str(self.venv_path)], shell=True, check=True)
                else:
                    subprocess.run(["rm", "-rf", str(self.venv_path)], check=True)
            
            self.print_info("Creating virtual environment...")
            subprocess.run([self.python_executable, "-m", "venv", str(self.venv_path)], check=True)
            self.print_success("Virtual environment created successfully")
            return True
        
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to create virtual environment: {e}")
            return False
    
    def get_venv_python(self) -> str:
        """Get path to Python executable in virtual environment."""
        if self.system == "windows":
            return str(self.venv_path / "Scripts" / "python.exe")
        else:
            return str(self.venv_path / "bin" / "python")
    
    def get_venv_pip(self) -> str:
        """Get path to pip executable in virtual environment."""
        if self.system == "windows":
            return str(self.venv_path / "Scripts" / "pip.exe")
        else:
            return str(self.venv_path / "bin" / "pip")
    
    def upgrade_pip(self) -> bool:
        """Upgrade pip in virtual environment."""
        try:
            self.print_info("Upgrading pip...")
            pip_path = self.get_venv_pip()
            subprocess.run([pip_path, "install", "--upgrade", "pip"], check=True)
            self.print_success("Pip upgraded successfully")
            return True
        
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to upgrade pip: {e}")
            return False
    
    def install_requirements(self, requirements_file: str) -> bool:
        """Install requirements from file."""
        try:
            if not Path(requirements_file).exists():
                self.print_warning(f"Requirements file '{requirements_file}' not found. Skipping...")
                return True
            
            self.print_info(f"Installing requirements from {requirements_file}...")
            pip_path = self.get_venv_pip()
            subprocess.run([pip_path, "install", "-r", requirements_file], check=True)
            self.print_success(f"Requirements from {requirements_file} installed successfully")
            return True
        
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to install requirements from {requirements_file}: {e}")
            return False
    
    def install_pre_commit(self) -> bool:
        """Install pre-commit hooks."""
        try:
            if not Path(".pre-commit-config.yaml").exists():
                self.print_warning("Pre-commit config not found. Skipping...")
                return True
            
            self.print_info("Installing pre-commit hooks...")
            pip_path = self.get_venv_pip()
            
            # Install pre-commit if not already installed
            subprocess.run([pip_path, "install", "pre-commit"], check=True)
            
            # Install hooks
            if self.system == "windows":
                precommit_path = str(self.venv_path / "Scripts" / "pre-commit.exe")
            else:
                precommit_path = str(self.venv_path / "bin" / "pre-commit")
            
            subprocess.run([precommit_path, "install"], check=True)
            self.print_success("Pre-commit hooks installed successfully")
            return True
        
        except subprocess.CalledProcessError as e:
            self.print_error(f"Failed to install pre-commit hooks: {e}")
            return False
    
    def create_activation_scripts(self):
        """Create activation scripts for convenience."""
        # Windows batch script
        batch_content = f"""@echo off
echo Activating GHOST Backend virtual environment...
call venv\\Scripts\\activate.bat
echo Virtual environment activated!
echo.
echo Available commands:
echo   make dev          - Start development server
echo   make test         - Run tests
echo   make lint         - Run linting
echo   make format       - Format code
echo   make help         - Show all commands
echo.
"""
        
        with open("activate.bat", "w") as f:
            f.write(batch_content)
        
        # Unix shell script
        shell_content = f"""#!/bin/bash
echo "Activating GHOST Backend virtual environment..."
source venv/bin/activate
echo "Virtual environment activated!"
echo ""
echo "Available commands:"
echo "  make dev          - Start development server"
echo "  make test         - Run tests"
echo "  make lint         - Run linting"
echo "  make format       - Format code"
echo "  make help         - Show all commands"
echo ""
"""
        
        with open("activate.sh", "w") as f:
            f.write(shell_content)
        
        # Make shell script executable on Unix systems
        if self.system != "windows":
            os.chmod("activate.sh", 0o755)
        
        self.print_success("Activation scripts created (activate.bat, activate.sh)")
    
    def print_final_instructions(self):
        """Print final setup instructions."""
        print(f"\n{Colors.BOLD}{Colors.GREEN}🎉 Virtual environment setup complete!{Colors.END}")
        print(f"\n{Colors.BOLD}To activate the virtual environment:{Colors.END}")
        
        if self.system == "windows":
            print(f"  {Colors.BLUE}activate.bat{Colors.END}")
            print(f"  or: {Colors.BLUE}venv\\Scripts\\activate{Colors.END}")
        else:
            print(f"  {Colors.BLUE}source activate.sh{Colors.END}")
            print(f"  or: {Colors.BLUE}source venv/bin/activate{Colors.END}")
        
        print(f"\n{Colors.BOLD}Next steps:{Colors.END}")
        print("1. Activate the virtual environment")
        print("2. Run 'make check-setup' to verify installation")
        print("3. Run 'make dev' to start the development server")
        print("4. Visit http://localhost:8000/docs for API documentation")
    
    def setup(self, install_dev: bool = True) -> bool:
        """Run the complete setup process."""
        self.print_header()
        
        # Check Python version
        if not self.check_python_version():
            return False
        
        # Create virtual environment
        if not self.create_venv():
            return False
        
        # Upgrade pip
        if not self.upgrade_pip():
            return False
        
        # Install production requirements
        if not self.install_requirements("requirements.txt"):
            return False
        
        # Install pre-commit hooks if requested
        if install_dev:
            if not self.install_pre_commit():
                return False
        
        # Create activation scripts
        self.create_activation_scripts()
        
        # Print final instructions
        self.print_final_instructions()
        
        return True


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Setup virtual environment for GHOST Backend")
    parser.add_argument("--prod-only", action="store_true", 
                       help="Install only production dependencies")
    
    args = parser.parse_args()
    
    setup = VenvSetup()
    success = setup.setup(install_dev=not args.prod_only)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()