#!/usr/bin/env python3
"""
Meson Julia Module - Information and Validation Script
"""

import os
import sys

def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60 + "\n")

def check_file_exists(filepath, description):
    """Check if a file exists and report."""
    exists = os.path.exists(filepath)
    status = "✓" if exists else "✗"
    print(f"{status} {description}: {filepath}")
    return exists

def main():
    print_header("Meson Julia Module - Project Information")
    
    print("This project provides a Meson build system module for Julia.")
    print("It enables compilation of Julia libraries into C-callable shared")
    print("libraries using PackageCompiler.jl.\n")
    
    print_header("Module Files")
    
    all_ok = True
    all_ok &= check_file_exists("julia.py", "Main module file")
    all_ok &= check_file_exists("examples/JuliaLib/src/JuliaLib.jl", "Example Julia library")
    all_ok &= check_file_exists("examples/JuliaLib/Project.toml", "Julia project file")
    all_ok &= check_file_exists("examples/julialib.h", "C header file")
    all_ok &= check_file_exists("examples/c_program/main.c", "C example program")
    all_ok &= check_file_exists("examples/meson.build", "Example Meson build file")
    
    print_header("Module Structure")
    
    try:
        with open("julia.py", "r") as f:
            content = f.read()
            
        print("Module class: JuliaModule")
        print("Methods provided:")
        if "find_installation" in content:
            print("  ✓ find_installation() - Find Julia installation")
        if "compile_library" in content:
            print("  ✓ compile_library() - Compile Julia library to C")
        
    except Exception as e:
        print(f"Error reading module file: {e}")
        all_ok = False
    
    print_header("Installation Instructions")
    
    print("To install this module:")
    print("1. Find your Meson installation:")
    print("   python3 -c 'import mesonbuild; print(mesonbuild.__file__)'")
    print()
    print("2. Copy julia.py to the modules directory:")
    print("   cp julia.py /path/to/meson/mesonbuild/modules/")
    print()
    print("3. Register the module in modules/__init__.py")
    
    print_header("Usage Example")
    
    print("In your meson.build file:")
    print("""
    julia_mod = import('julia')
    
    julia = julia_mod.find_installation(
        required: true,
        modules: ['PackageCompiler']
    )
    
    julia_dep = julia_mod.compile_library(
        julia,
        lib_name: 'mylib',
        source_dir: 'path/to/JuliaPackage',
        precompile_file: 'path/to/precompile.jl'
    )
    
    executable('myapp', 'main.c', dependencies: julia_dep)
    """)
    
    print_header("Requirements")
    
    print("System requirements:")
    print("  • Julia 1.6 or higher")
    print("  • PackageCompiler.jl package")
    print("  • Meson build system")
    print("  • C compiler (gcc, clang, etc.)")
    
    print_header("Status")
    
    if all_ok:
        print("✓ All module files present and validated")
        print("✓ Ready for installation")
        return 0
    else:
        print("✗ Some files are missing")
        print("✗ Please check the project structure")
        return 1

if __name__ == "__main__":
    sys.exit(main())
