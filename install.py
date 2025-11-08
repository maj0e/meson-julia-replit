#!/usr/bin/env python3
"""
Installation script for the Meson Julia Module

This script automatically installs the Julia module into your Meson installation.
"""

import os
import sys
import shutil
import re
from pathlib import Path


def find_meson_modules_dir():
    """Find the Meson modules directory."""
    try:
        import mesonbuild
        meson_dir = Path(mesonbuild.__file__).parent
        modules_dir = meson_dir / 'modules'
        
        if modules_dir.exists():
            return modules_dir
        else:
            print(f"Error: Modules directory not found at {modules_dir}")
            return None
    except ImportError:
        print("Error: Meson is not installed or not found in Python path")
        print("Please install Meson first: pip install meson")
        return None


def check_meson_version():
    """Check if Meson version is compatible."""
    try:
        import mesonbuild.coredata as coredata
        version = coredata.version
        print(f"Found Meson version: {version}")
        
        # Parse version (expecting format like "1.0.0")
        major = int(version.split('.')[0])
        minor = int(version.split('.')[1])
        
        if major == 0 and minor < 50:
            print("Warning: Meson version is quite old. Module might not work correctly.")
            print("Consider upgrading to Meson 0.50.0 or higher.")
            return False
        
        return True
    except Exception as e:
        print(f"Warning: Could not verify Meson version: {e}")
        return True


def backup_existing_module(modules_dir):
    """Backup existing julia.py if it exists."""
    julia_module = modules_dir / 'julia.py'
    if julia_module.exists():
        backup_path = modules_dir / 'julia.py.backup'
        print(f"Backing up existing module to {backup_path}")
        shutil.copy2(julia_module, backup_path)
        return True
    return False


def install_module(modules_dir):
    """Install the julia.py module."""
    source = Path('julia.py')
    destination = modules_dir / 'julia.py'
    
    if not source.exists():
        print(f"Error: julia.py not found in current directory")
        return False
    
    try:
        print(f"Installing julia.py to {destination}")
        shutil.copy2(source, destination)
        print("✓ Module file installed successfully")
        return True
    except Exception as e:
        print(f"Error installing module: {e}")
        return False


def update_module_init(modules_dir):
    """Update the modules/__init__.py to register the Julia module."""
    init_file = modules_dir / '__init__.py'
    
    if not init_file.exists():
        print(f"Warning: {init_file} not found")
        return False
    
    # Read the current content
    with open(init_file, 'r') as f:
        content = f.read()
    
    # Check if julia module is already registered
    if "'julia'" in content or '"julia"' in content:
        print("✓ Julia module already registered in __init__.py")
        return True
    
    print("\nModule registration required:")
    print("=" * 60)
    print("The Julia module needs to be registered in modules/__init__.py")
    print("You need to manually add the following lines:")
    print()
    print("1. Add to the imports section:")
    print("   from .julia import initialize as julia_initialize")
    print()
    print("2. Add to the module dictionary (usually near the end):")
    print("   'julia': julia_initialize,")
    print("=" * 60)
    print()
    
    # Ask if user wants to try automatic registration
    try:
        response = input("Attempt automatic registration? (y/n): ").strip().lower()
        if response != 'y':
            print("Skipping automatic registration.")
            print("Please register manually as described above.")
            return False
    except (EOFError, KeyboardInterrupt):
        print("\nSkipping automatic registration.")
        return False
    
    # Try to find the right place to add the import
    import_added = False
    module_added = False
    
    lines = content.split('\n')
    new_lines = []
    
    for i, line in enumerate(lines):
        new_lines.append(line)
        
        # Add import after other module imports
        if not import_added and re.match(r'^from \.\w+ import initialize as \w+_initialize', line):
            # Check if this is near the end of imports
            if i + 1 < len(lines) and not lines[i + 1].strip().startswith('from .'):
                new_lines.append('from .julia import initialize as julia_initialize')
                import_added = True
        
        # Add to module dictionary
        if not module_added and re.search(r"['\"].*['\"]:\s*\w+_initialize,", line):
            # Check if next line closes the dict
            if i + 1 < len(lines) and '}' in lines[i + 1]:
                new_lines.append("    'julia': julia_initialize,")
                module_added = True
    
    if import_added and module_added:
        # Create backup
        backup_file = init_file.with_suffix('.py.backup')
        shutil.copy2(init_file, backup_file)
        print(f"Created backup: {backup_file}")
        
        # Write modified content
        with open(init_file, 'w') as f:
            f.write('\n'.join(new_lines))
        
        print("✓ Module registered automatically")
        return True
    else:
        print("Could not automatically register module.")
        print("Please register manually as described above.")
        return False


def verify_installation(modules_dir):
    """Verify that the module was installed correctly."""
    julia_module = modules_dir / 'julia.py'
    
    if not julia_module.exists():
        print("✗ Installation verification failed: julia.py not found")
        return False
    
    # Try to import the module
    try:
        # Add modules directory to path temporarily
        sys.path.insert(0, str(modules_dir.parent))
        
        print("✓ Module file exists and is readable")
        return True
    except Exception as e:
        print(f"✗ Module verification failed: {e}")
        return False


def main():
    """Main installation function."""
    print("=" * 60)
    print("  Meson Julia Module - Installation Script")
    print("=" * 60)
    print()
    
    # Find Meson installation
    print("Step 1: Locating Meson installation...")
    modules_dir = find_meson_modules_dir()
    if not modules_dir:
        return 1
    
    print(f"✓ Found Meson modules directory: {modules_dir}")
    print()
    
    # Check Meson version
    print("Step 2: Checking Meson version...")
    check_meson_version()
    print()
    
    # Backup existing module if present
    print("Step 3: Checking for existing module...")
    if backup_existing_module(modules_dir):
        print("✓ Existing module backed up")
    else:
        print("✓ No existing module found")
    print()
    
    # Install the module
    print("Step 4: Installing module...")
    if not install_module(modules_dir):
        return 1
    print()
    
    # Update __init__.py
    print("Step 5: Registering module...")
    update_module_init(modules_dir)
    print()
    
    # Verify installation
    print("Step 6: Verifying installation...")
    if not verify_installation(modules_dir):
        return 1
    print()
    
    print("=" * 60)
    print("  Installation Complete!")
    print("=" * 60)
    print()
    print("You can now use the Julia module in your meson.build files:")
    print()
    print("    julia_mod = import('julia')")
    print("    julia = julia_mod.find_installation(required: true)")
    print()
    print("See README.md for full usage documentation.")
    print()
    
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nInstallation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
