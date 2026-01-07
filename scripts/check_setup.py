#!/usr/bin/env python3
"""
GHOST Backend - Environment Setup Checker
Version: 1.0.0

This script checks if the development environment is properly configured.
"""

import sys
import subprocess
import importlib
import os
from pathlib import Path
from typing import List, Tuple, Dict, Any


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


class SetupChecker:
    """Environment setup checker for GHOST Backend."""
    
    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.success_count = 0
        self.total_checks = 0
    
    def print_header(self):
        """Print the header."""
        print(f"{Colors.BOLD}{Colors.BLUE}")
        print("=" * 60)
        print("🔍 GHOST Backend - Environment Setup Checker")
        print("=" * 60)
        print(f"{Colors.END}")
    
    def check_python_version(self) -> bool:
        """Check Python version."""
        self.total_checks += 1
        version = sys.version_info
        
        if version.major == 3 and version.minor >= 9:
            self.print_success(f"Python version: {version.major}.{version.minor}.{version.micro}")
            self.success_count += 1
            return True
        else:
            self.print_error(f"Python version {version.major}.{version.minor}.{version.micro} is not supported. Requires Python 3.9+")
            self.errors.append("Python version too old")
            return False
    
    def check_required_packages(self) -> bool:
        """Check if required packages are installed."""
        required_packages = [
            'fastapi',
            'uvicorn',
            'tortoise',
            'pydantic',
            'passlib',
            'jose',
            'dotenv',      # python-dotenv s'importe comme 'dotenv'
            'aiofiles',
            'httpx',
            'PIL'          # pillow s'importe comme 'PIL'
        ]
        
        all_installed = True
        
        for package in required_packages:
            self.total_checks += 1
            try:
                importlib.import_module(package.replace('-', '_'))
                self.print_success(f"Package '{package}' is installed")
                self.success_count += 1
            except ImportError:
                self.print_error(f"Package '{package}' is not installed")
                self.errors.append(f"Missing package: {package}")
                all_installed = False
        
        return all_installed
    
    def check_dev_packages(self) -> bool:
        """Check if development packages are installed."""
        dev_packages = [
            'pytest',
            'black',
            'isort',
            'flake8',
            'mypy',
            'bandit',
            'pre_commit'
        ]
        
        all_installed = True
        
        for package in dev_packages:
            self.total_checks += 1
            try:
                importlib.import_module(package.replace('-', '_'))
                self.print_success(f"Dev package '{package}' is installed")
                self.success_count += 1
            except ImportError:
                self.print_warning(f"Dev package '{package}' is not installed")
                self.warnings.append(f"Missing dev package: {package}")
                all_installed = False
        
        return all_installed
    
    def check_environment_files(self) -> bool:
        """Check if environment files exist."""
        files_to_check = [
            '.env',
            '.env.example',
            'requirements.txt',
            'pyproject.toml'
        ]
        
        all_exist = True
        
        for file_path in files_to_check:
            self.total_checks += 1
            if Path(file_path).exists():
                self.print_success(f"File '{file_path}' exists")
                self.success_count += 1
            else:
                self.print_warning(f"File '{file_path}' does not exist")
                self.warnings.append(f"Missing file: {file_path}")
                all_exist = False
        
        return all_exist
    
    def check_database_config(self) -> bool:
        """Check database configuration."""
        self.total_checks += 1
        
        try:
            # Add current directory to Python path
            import sys
            import os
            current_dir = os.getcwd()
            if current_dir not in sys.path:
                sys.path.insert(0, current_dir)
            
            from app.core.config import settings
            if hasattr(settings, 'database_url') or (hasattr(settings, 'DB_HOST') and hasattr(settings, 'DB_NAME')):
                self.print_success("Database configuration found")
                self.success_count += 1
                return True
            else:
                self.print_warning("Database configuration incomplete")
                self.warnings.append("Database configuration incomplete")
                return False
        except Exception as e:
            self.print_warning(f"Could not check database config: {e}")
            self.warnings.append("Database configuration check failed")
            return True  # Don't fail the whole check for this
    
    def check_directory_structure(self) -> bool:
        """Check if required directories exist."""
        required_dirs = [
            'app',
            'app/core',
            'app/routers',
            'app/services',
            'app/crud',
            'app/utils',
            'tests',
            'scripts'
        ]
        
        all_exist = True
        
        for dir_path in required_dirs:
            self.total_checks += 1
            if Path(dir_path).is_dir():
                self.print_success(f"Directory '{dir_path}' exists")
                self.success_count += 1
            else:
                self.print_error(f"Directory '{dir_path}' does not exist")
                self.errors.append(f"Missing directory: {dir_path}")
                all_exist = False
        
        return all_exist
    
    def check_git_setup(self) -> bool:
        """Check Git setup."""
        self.total_checks += 1
        
        try:
            result = subprocess.run(['git', 'status'], 
                                  capture_output=True, 
                                  text=True, 
                                  check=True)
            self.print_success("Git repository initialized")
            self.success_count += 1
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            self.print_warning("Git repository not initialized or Git not installed")
            self.warnings.append("Git not set up")
            return False
    
    def check_pre_commit(self) -> bool:
        """Check pre-commit setup."""
        self.total_checks += 1
        
        if Path('.pre-commit-config.yaml').exists():
            try:
                result = subprocess.run(['pre-commit', '--version'], 
                                      capture_output=True, 
                                      text=True, 
                                      check=True)
                self.print_success("Pre-commit is configured")
                self.success_count += 1
                return True
            except (subprocess.CalledProcessError, FileNotFoundError):
                self.print_warning("Pre-commit is configured but not installed")
                self.warnings.append("Pre-commit not installed")
                return False
        else:
            self.print_warning("Pre-commit configuration not found")
            self.warnings.append("Pre-commit not configured")
            return False
    
    def print_success(self, message: str):
        """Print success message."""
        print(f"{Colors.GREEN}✓{Colors.END} {message}")
    
    def print_error(self, message: str):
        """Print error message."""
        print(f"{Colors.RED}✗{Colors.END} {message}")
    
    def print_warning(self, message: str):
        """Print warning message."""
        print(f"{Colors.YELLOW}⚠{Colors.END} {message}")
    
    def print_summary(self):
        """Print summary of checks."""
        print(f"\n{Colors.BOLD}Summary:{Colors.END}")
        print(f"Total checks: {self.total_checks}")
        print(f"{Colors.GREEN}Passed: {self.success_count}{Colors.END}")
        print(f"{Colors.RED}Errors: {len(self.errors)}{Colors.END}")
        print(f"{Colors.YELLOW}Warnings: {len(self.warnings)}{Colors.END}")
        
        if self.errors:
            print(f"\n{Colors.RED}{Colors.BOLD}Errors to fix:{Colors.END}")
            for error in self.errors:
                print(f"  • {error}")
        
        if self.warnings:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}Warnings (optional):{Colors.END}")
            for warning in self.warnings:
                print(f"  • {warning}")
        
        if not self.errors:
            print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 Environment setup is ready!{Colors.END}")
            return True
        else:
            print(f"\n{Colors.RED}{Colors.BOLD}❌ Please fix the errors above before proceeding.{Colors.END}")
            return False
    
    def run_all_checks(self) -> bool:
        """Run all environment checks."""
        self.print_header()
        
        print(f"{Colors.BOLD}Checking Python environment...{Colors.END}")
        self.check_python_version()
        
        print(f"\n{Colors.BOLD}Checking required packages...{Colors.END}")
        self.check_required_packages()
        
        print(f"\n{Colors.BOLD}Checking development packages...{Colors.END}")
        self.check_dev_packages()
        
        print(f"\n{Colors.BOLD}Checking configuration files...{Colors.END}")
        self.check_environment_files()
        
        print(f"\n{Colors.BOLD}Checking database configuration...{Colors.END}")
        self.check_database_config()
        
        print(f"\n{Colors.BOLD}Checking directory structure...{Colors.END}")
        self.check_directory_structure()
        
        print(f"\n{Colors.BOLD}Checking Git setup...{Colors.END}")
        self.check_git_setup()
        
        print(f"\n{Colors.BOLD}Checking pre-commit setup...{Colors.END}")
        self.check_pre_commit()
        
        return self.print_summary()


def main():
    """Main function."""
    checker = SetupChecker()
    success = checker.run_all_checks()
    
    if success:
        print(f"\n{Colors.GREEN}Next steps:{Colors.END}")
        print("1. Run 'make install-dev' to install development dependencies")
        print("2. Run 'make db-init' to initialize the database")
        print("3. Run 'make dev' to start the development server")
        print("4. Visit http://localhost:8000/docs for API documentation")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()