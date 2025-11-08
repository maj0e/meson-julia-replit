# Meson Julia Module

A Meson build system module that enables compilation of Julia libraries into C-callable shared libraries using PackageCompiler.jl.

## Overview

Julia programs and libraries are usually shipped with a JIT compiler, but it's also possible to compile a slim C library by specifying a C interface using `Base.@ccallable`. This Meson module integrates Julia's compilation capabilities into the Meson build system, allowing you to:

- Compile Julia packages into C-callable shared libraries
- Link Julia libraries to executables written in C, C++, or other languages
- Manage Julia dependencies within your Meson build configuration
- Ensure Julia libraries are built as part of your normal build process

## Features

- **Julia Installation Detection**: Automatically finds and verifies Julia installation
- **Package Dependency Checking**: Validates that required Julia packages are installed
- **Library Compilation**: Compiles Julia packages into shared libraries (.so, .dylib, .dll)
- **Seamless Integration**: Returns standard Meson dependency objects for easy linking
- **Precompilation Support**: Optional precompilation for faster library loading

## Requirements

- **Julia**: Version 1.6 or higher
- **PackageCompiler.jl**: Julia package for creating shared libraries
  ```julia
  using Pkg
  Pkg.add("PackageCompiler")
  ```
- **Meson**: Build system version 0.50.0 or higher
- **C Compiler**: GCC, Clang, or MSVC for linking

## Installation

### Method 1: Manual Installation

1. Locate your Meson installation:
   ```bash
   python3 -c 'import mesonbuild; import os; print(os.path.dirname(mesonbuild.__file__))'
   ```

2. Copy the module file to Meson's modules directory:
   ```bash
   cp julia.py /path/to/mesonbuild/modules/
   ```

3. Register the module by editing `mesonbuild/modules/__init__.py`:
   ```python
   # Add to the imports section
   from .julia import initialize as julia_initialize
   
   # Add to the module dictionary
   'julia': julia_initialize,
   ```

### Method 2: Using Installation Script

Run the provided installation script:
```bash
python3 install.py
```

This will automatically detect your Meson installation and install the module.

## Usage

### Basic Example

**meson.build:**
```meson
project('julia-demo', 'c')

# Import the Julia module
julia_mod = import('julia')

# Find Julia installation
julia = julia_mod.find_installation(
    required: true,
    modules: ['PackageCompiler']
)

# Compile Julia library
julia_dep = julia_mod.compile_library(
    julia,
    lib_name: 'mylib',
    source_dir: 'path/to/JuliaPackage',
    precompile_file: 'path/to/precompile.jl'
)

# Link to C executable
executable('myapp', 'main.c', 
    dependencies: julia_dep
)
```

### Julia Library Structure

Your Julia package should be structured as a standard Julia package:

```
JuliaLib/
├── Project.toml
├── src/
│   └── JuliaLib.jl
└── precompile.jl (optional)
```

**src/JuliaLib.jl:**
```julia
module JuliaLib

# Export C-callable functions using Base.@ccallable
Base.@ccallable function my_function(x::Cdouble, y::Cdouble)::Cdouble
    return x + y
end

Base.@ccallable function factorial(n::Cint)::Cint
    result = 1
    for i in 2:n
        result *= i
    end
    return Cint(result)
end

end
```

**precompile.jl** (optional, for faster loading):
```julia
using JuliaLib

my_function(5.0, 3.0)
factorial(Int32(5))
```

### C Header File

Create a corresponding C header for your Julia library:

**mylib.h:**
```c
#ifndef MYLIB_H
#define MYLIB_H

#ifdef __cplusplus
extern "C" {
#endif

double my_function(double x, double y);
int factorial(int n);

#ifdef __cplusplus
}
#endif

#endif
```

### Using in C Code

**main.c:**
```c
#include <stdio.h>
#include "mylib.h"

int main() {
    double result = my_function(5.0, 3.0);
    printf("Result: %f\n", result);
    
    int fact = factorial(5);
    printf("Factorial: %d\n", fact);
    
    return 0;
}
```

## API Reference

### julia.find_installation()

Find a Julia installation on the system.

**Signature:**
```meson
julia_installation = julia_mod.find_installation(
    required: bool = true,
    modules: list[str] = []
)
```

**Parameters:**
- `required` (bool): Whether Julia is required. If true, build fails when Julia is not found.
- `modules` (list): List of Julia packages that must be installed (e.g., `['PackageCompiler', 'StaticArrays']`)

**Returns:** JuliaInstallation object

**Example:**
```meson
julia = julia_mod.find_installation(
    required: true,
    modules: ['PackageCompiler']
)
```

### julia.compile_library()

Compile a Julia package into a C-callable shared library.

**Signature:**
```meson
dependency = julia_mod.compile_library(
    julia_installation,
    lib_name: str,
    source_dir: str,
    precompile_file: str = '',
    header_files: list[str] = [],
    install: bool = false,
    install_dir: str = ''
)
```

**Parameters:**
- `julia_installation`: JuliaInstallation object from `find_installation()`
- `lib_name`: Name of the library (without 'lib' prefix or extension)
- `source_dir`: Path to the Julia package directory
- `precompile_file`: Optional Julia file to execute for precompilation
- `header_files`: List of C header files to include with the library
- `install`: Whether to install the library (default: false)
- `install_dir`: Custom installation directory

**Returns:** Dependency object that can be used with `executable()`, `shared_library()`, etc.

**Example:**
```meson
julia_dep = julia_mod.compile_library(
    julia,
    lib_name: 'juliamath',
    source_dir: meson.current_source_dir() / 'JuliaMath',
    precompile_file: meson.current_source_dir() / 'JuliaMath/precompile.jl',
    install: true
)
```

## Complete Example

A complete working example is provided in the `examples/` directory:

```bash
cd examples
meson setup builddir
meson compile -C builddir
./builddir/julia_test
```

This demonstrates:
- A Julia library with multiple C-callable functions
- C program linking to the Julia library
- Proper Meson build configuration

## Supported Julia Types

When using `Base.@ccallable`, use these Julia types that map to C types:

| Julia Type | C Type |
|------------|--------|
| `Cint` | `int` |
| `Clong` | `long` |
| `Cdouble` | `double` |
| `Cfloat` | `float` |
| `Cvoid` | `void` |
| `Cchar` | `char` |
| `Csize_t` | `size_t` |
| Custom structs | C structs (with matching memory layout) |

## How It Works

1. **Module Detection**: The module finds the Julia executable and verifies its version
2. **Package Validation**: Checks that required Julia packages (especially PackageCompiler) are installed
3. **Script Generation**: Creates a Julia script that uses PackageCompiler.create_library()
4. **Compilation**: Executes the script to compile the Julia package into a shared library
5. **Dependency Creation**: Returns a Meson dependency object with proper library paths and flags
6. **Linking**: Meson links the compiled Julia library to your executables

## Troubleshooting

### Julia not found
Ensure Julia is in your PATH:
```bash
which julia
julia --version
```

### PackageCompiler not installed
Install PackageCompiler in Julia:
```julia
using Pkg
Pkg.add("PackageCompiler")
```

### Library not found at runtime
The compiled Julia library includes the Julia runtime. Ensure the library path is in your `LD_LIBRARY_PATH` (Linux), `DYLD_LIBRARY_PATH` (macOS), or `PATH` (Windows).

### Module import errors in julia.py
The LSP errors about module imports are expected - this file is designed to be placed inside the Meson source tree where those relative imports are valid.

## Limitations

- The compiled library includes the entire Julia runtime (~100MB+)
- Library compilation can be slow for large Julia projects
- The library is platform-specific (not cross-platform portable)
- Requires Julia to be installed on the build machine

### Current Status & Limitations

This is a **v0.1 proof-of-concept** implementation. Core functionality works for basic use cases on Linux/macOS:

**✅ What Works:**
- Finding Julia installation and checking version
- Verifying Julia packages are installed (e.g., PackageCompiler)
- Compiling Julia packages to shared libraries
- Linking Julia libraries to C/C++ executables on Linux/macOS with GCC/Clang
- Platform-specific library naming (.so, .dylib, .dll)

**⚠️ Experimental / Not Yet Implemented:**
1. **Installation**: The `install` parameter is accepted but installation is not fully implemented. Libraries are built in the build directory but not installed to system locations.

2. **Header Files**: The `header_files` parameter is accepted but header installation is not implemented. Users must manually copy headers or use them from the source tree.

3. **Windows Support**: Windows builds may work with MinGW but MSVC support is incomplete. The module does not yet handle Windows import libraries (`.lib` files) correctly.

4. **Cross-compilation**: Not tested or supported.

**Recommended Use Case:**
This module is best suited for:
- Linux/macOS development with GCC/Clang
- Projects where the Julia library and executable are built together
- Prototyping and experimentation with Julia-C interop

**Future Improvements Needed:**
- Proper IncludeDirs handling for header files
- Windows import library support (.lib for MSVC, .dll.a for MinGW)
- Full installation support using Meson's installation APIs
- Cross-compilation support
- Comprehensive testing on all platforms

Contributions are very welcome! This module provides a working foundation that can be improved.

## Contributing

Contributions are welcome! To contribute:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with the example project
5. Submit a pull request

## License

This module is released under the Apache 2.0 License, consistent with Meson's licensing.

## See Also

- [Meson Build System](https://mesonbuild.com/)
- [Julia PackageCompiler.jl](https://julialang.github.io/PackageCompiler.jl/)
- [Julia C Interface](https://docs.julialang.org/en/v1/manual/calling-c-and-fortran-code/)
- [Meson Module Documentation](https://mesonbuild.com/Modules.html)

## Credits

Created for the Meson build system to enable seamless integration of Julia libraries into multi-language projects.
