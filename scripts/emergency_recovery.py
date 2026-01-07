#!/usr/bin/env python3
"""
GHOST Backend - Emergency Recovery Script
Version: 1.0.0

Ce script tente de récupérer automatiquement d'une panne ou d'un problème critique.
"""

import os
import sys
import subprocess
import shutil
import logging
from pathlib import Path
from typing import List, Dict, Any


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'


class EmergencyRecovery:
    """Système de récupération d'urgence pour GHOST Backend."""
    
    def __init__(self):
        self.logger = self._setup_logging()
        self.recovery_steps = []
        self.failed_steps = []
        
    def _setup_logging(self):
        """Configure logging for recovery operations."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('recovery.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def print_header(self):
        """Print the header."""
        print(f"{Colors.BOLD}{Colors.RED}")
        print("=" * 70)
        print("🚨 GHOST Backend - Emergency Recovery System")
        print("=" * 70)
        print(f"{Colors.END}")
    
    def print_success(self, message: str):
        """Print success message."""
        print(f"{Colors.GREEN}✓{Colors.END} {message}")
        self.logger.info(message)
    
    def print_error(self, message: str):
        """Print error message."""
        print(f"{Colors.RED}✗{Colors.END} {message}")
        self.logger.error(message)
    
    def print_warning(self, message: str):
        """Print warning message."""
        print(f"{Colors.YELLOW}⚠{Colors.END} {message}")
        self.logger.warning(message)
    
    def print_info(self, message: str):
        """Print info message."""
        print(f"{Colors.BLUE}ℹ{Colors.END} {message}")
        self.logger.info(message)
    
    def run_command(self, command: List[str], description: str) -> bool:
        """Run a command and handle errors."""
        try:
            self.print_info(f"Running: {description}")
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            self.print_success(f"✅ {description} completed successfully")
            return True
        except subprocess.CalledProcessError as e:
            self.print_error(f"❌ {description} failed: {e}")
            self.print_error(f"Error output: {e.stderr}")
            self.failed_steps.append(description)
            return False
        except Exception as e:
            self.print_error(f"❌ Unexpected error in {description}: {e}")
            self.failed_steps.append(description)
            return False
    
    def backup_current_state(self) -> bool:
        """Create a backup of the current state."""
        try:
            backup_dir = Path("backup_recovery")
            backup_dir.mkdir(exist_ok=True)
            
            # Backup important files
            important_files = [
                ".env",
                "requirements.txt",
                "requirements-dev.txt",
                "pyproject.toml"
            ]
            
            for file_path in important_files:
                if Path(file_path).exists():
                    shutil.copy2(file_path, backup_dir / file_path)
            
            # Backup database if SQLite
            if Path("ghost.db").exists():
                shutil.copy2("ghost.db", backup_dir / "ghost.db")
            
            self.print_success("Current state backed up to backup_recovery/")
            return True
            
        except Exception as e:
            self.print_error(f"Failed to backup current state: {e}")
            return False
    
    def check_python_environment(self) -> bool:
        """Check and fix Python environment issues."""
        self.print_info("Checking Python environment...")
        
        # Check Python version
        version = sys.version_info
        if version.major != 3 or version.minor < 9:
            self.print_error(f"Python {version.major}.{version.minor} is not supported. Need Python 3.9+")
            return False
        
        self.print_success(f"Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    
    def fix_virtual_environment(self) -> bool:
        """Fix virtual environment issues."""
        self.print_info("Checking virtual environment...")
        
        # Check if we're in a virtual environment
        if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
            self.print_warning("Not running in a virtual environment")
            
            # Try to activate if venv exists
            if Path("venv").exists():
                self.print_info("Virtual environment found, please activate it manually")
                if os.name == 'nt':  # Windows
                    print(f"{Colors.YELLOW}Run: venv\\Scripts\\activate{Colors.END}")
                else:  # Unix/Mac
                    print(f"{Colors.YELLOW}Run: source venv/bin/activate{Colors.END}")
                return False
            else:
                self.print_info("Creating new virtual environment...")
                return self.run_command([sys.executable, "-m", "venv", "venv"], "Create virtual environment")
        
        self.print_success("Virtual environment is active")
        return True
    
    def fix_dependencies(self) -> bool:
        """Fix dependency issues."""
        self.print_info("Fixing dependencies...")
        
        steps = [
            ([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], "Upgrade pip"),
            ([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "--force-reinstall"], "Reinstall all dependencies"),
        ]
        
        success = True
        for command, description in steps:
            if not self.run_command(command, description):
                success = False
        
        return success
    
    def fix_configuration(self) -> bool:
        """Fix configuration issues."""
        self.print_info("Checking configuration...")
        
        # Check if .env exists
        if not Path(".env").exists():
            if Path(".env.example").exists():
                self.print_info("Creating .env from .env.example")
                shutil.copy2(".env.example", ".env")
                self.print_warning("Please edit .env file with your configuration")
            else:
                self.print_error(".env.example not found, cannot create .env")
                return False
        
        # Create necessary directories
        directories = ["uploads", "logs", "static"]
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
            self.print_success(f"Directory '{directory}' ensured")
        
        return True
    
    def fix_database(self) -> bool:
        """Fix database issues."""
        self.print_info("Checking database configuration...")
        
        try:
            # Try to import database configuration
            sys.path.insert(0, '.')
            from app.core.config import settings
            
            self.print_success("Database configuration loaded successfully")
            
            # Try to initialize database (this will fail if DB is not accessible)
            # We'll just check if the configuration is valid
            if hasattr(settings, 'database_url') or hasattr(settings, 'DB_HOST'):
                self.print_success("Database configuration appears valid")
                return True
            else:
                self.print_error("Database configuration is incomplete")
                return False
                
        except Exception as e:
            self.print_error(f"Database configuration error: {e}")
            return False
    
    def run_health_checks(self) -> bool:
        """Run comprehensive health checks."""
        self.print_info("Running health checks...")
        
        # Test dependency imports
        if Path("scripts/test_dependencies.py").exists():
            return self.run_command([sys.executable, "scripts/test_dependencies.py"], "Test dependencies")
        else:
            self.print_warning("Dependency test script not found, skipping")
            return True
    
    def clean_cache_files(self) -> bool:
        """Clean cache and temporary files."""
        self.print_info("Cleaning cache files...")
        
        try:
            # Remove Python cache
            for root, dirs, files in os.walk('.'):
                for dir_name in dirs[:]:  # Use slice to avoid modification during iteration
                    if dir_name == '__pycache__':
                        shutil.rmtree(os.path.join(root, dir_name))
                        dirs.remove(dir_name)
                
                for file_name in files:
                    if file_name.endswith('.pyc'):
                        os.remove(os.path.join(root, file_name))
            
            # Remove other cache directories
            cache_dirs = ['.pytest_cache', '.mypy_cache', 'htmlcov']
            for cache_dir in cache_dirs:
                if Path(cache_dir).exists():
                    shutil.rmtree(cache_dir)
            
            self.print_success("Cache files cleaned")
            return True
            
        except Exception as e:
            self.print_error(f"Failed to clean cache files: {e}")
            return False
    
    def generate_recovery_report(self) -> Dict[str, Any]:
        """Generate a recovery report."""
        return {
            'total_steps': len(self.recovery_steps),
            'successful_steps': len(self.recovery_steps) - len(self.failed_steps),
            'failed_steps': self.failed_steps,
            'success_rate': (len(self.recovery_steps) - len(self.failed_steps)) / len(self.recovery_steps) * 100 if self.recovery_steps else 0
        }
    
    def print_final_report(self):
        """Print final recovery report."""
        report = self.generate_recovery_report()
        
        print(f"\n{Colors.BOLD}=" * 70)
        print("RECOVERY REPORT")
        print("=" * 70 + f"{Colors.END}")
        
        print(f"Total recovery steps: {report['total_steps']}")
        print(f"{Colors.GREEN}Successful: {report['successful_steps']}{Colors.END}")
        print(f"{Colors.RED}Failed: {len(report['failed_steps'])}{Colors.END}")
        print(f"Success rate: {report['success_rate']:.1f}%")
        
        if report['failed_steps']:
            print(f"\n{Colors.RED}{Colors.BOLD}Failed steps:{Colors.END}")
            for step in report['failed_steps']:
                print(f"  ❌ {step}")
        
        if report['success_rate'] >= 80:
            print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 Recovery mostly successful!{Colors.END}")
            print(f"{Colors.GREEN}Try running 'make dev' to start the application.{Colors.END}")
        elif report['success_rate'] >= 50:
            print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠️ Partial recovery completed.{Colors.END}")
            print(f"{Colors.YELLOW}Some issues remain. Check the failed steps above.{Colors.END}")
        else:
            print(f"\n{Colors.RED}{Colors.BOLD}❌ Recovery failed.{Colors.END}")
            print(f"{Colors.RED}Manual intervention required. Check the logs and failed steps.{Colors.END}")
    
    def run_full_recovery(self) -> bool:
        """Run the complete recovery process."""
        self.print_header()
        
        # Define recovery steps
        recovery_operations = [
            ("Backup current state", self.backup_current_state),
            ("Check Python environment", self.check_python_environment),
            ("Fix virtual environment", self.fix_virtual_environment),
            ("Clean cache files", self.clean_cache_files),
            ("Fix dependencies", self.fix_dependencies),
            ("Fix configuration", self.fix_configuration),
            ("Fix database", self.fix_database),
            ("Run health checks", self.run_health_checks),
        ]
        
        self.recovery_steps = [step[0] for step in recovery_operations]
        
        print(f"{Colors.BOLD}Starting emergency recovery process...{Colors.END}")
        print(f"Total steps: {len(recovery_operations)}")
        
        for step_name, step_function in recovery_operations:
            print(f"\n{Colors.BOLD}Step: {step_name}{Colors.END}")
            try:
                success = step_function()
                if not success:
                    self.print_warning(f"Step '{step_name}' had issues but continuing...")
            except Exception as e:
                self.print_error(f"Step '{step_name}' failed with exception: {e}")
                self.failed_steps.append(step_name)
        
        self.print_final_report()
        
        # Return True if most steps succeeded
        report = self.generate_recovery_report()
        return report['success_rate'] >= 70


def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Emergency recovery for GHOST Backend")
    parser.add_argument("--force", action="store_true", help="Force recovery even if environment seems OK")
    parser.add_argument("--backup-only", action="store_true", help="Only create backup, don't run recovery")
    
    args = parser.parse_args()
    
    recovery = EmergencyRecovery()
    
    if args.backup_only:
        recovery.print_header()
        success = recovery.backup_current_state()
        sys.exit(0 if success else 1)
    
    success = recovery.run_full_recovery()
    
    if success:
        print(f"\n{Colors.GREEN}Recovery completed successfully!{Colors.END}")
        print("Next steps:")
        print("1. Review any warnings above")
        print("2. Run 'make test-deps' to verify dependencies")
        print("3. Run 'make dev' to start the development server")
    else:
        print(f"\n{Colors.RED}Recovery completed with issues.{Colors.END}")
        print("Manual intervention may be required.")
        print("Check the recovery.log file for detailed information.")
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()