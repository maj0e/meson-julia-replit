# Meson Julia Module

## Overview

This project is a Meson build system module that enables compilation of Julia libraries into C-callable shared libraries using PackageCompiler.jl. The module allows developers to integrate Julia code into projects written in C, C++, or other languages by compiling Julia packages into standard shared libraries (.so, .dylib, .dll) that can be linked during the build process.

The module acts as a bridge between the Meson build system and Julia's PackageCompiler.jl, handling Julia installation detection, package dependency validation, and library compilation while providing seamless integration through standard Meson dependency objects.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Build System Integration

**Problem**: Enable Julia library compilation within Meson build workflows without requiring manual compilation steps.

**Solution**: Implement a Meson extension module that hooks into Meson's module system and provides Julia-specific build targets.

**Architecture**:
- Extension module pattern following Meson's module API (ExtensionModule base class)
- Custom target generation for Julia library compilation
- Dependency object creation for seamless linking with other build targets

**Key Design Decision**: The module returns standard Meson dependency objects, allowing Julia libraries to be treated like any other library dependency in the build system. This ensures compatibility with existing Meson workflows and build configurations.

### Julia Toolchain Detection

**Problem**: Locate and validate Julia installation across different platforms and installation methods.

**Solution**: Implement a `find_installation()` method that:
- Searches system PATH for Julia executable
- Validates Julia version (requires 1.6+)
- Checks for required Julia packages (PackageCompiler.jl)
- Returns an ExternalProgram object representing the Julia installation

**Rationale**: This approach follows Meson's conventions for external tool detection while providing Julia-specific validation to ensure the build environment is properly configured.

### Library Compilation Workflow

**Problem**: Transform Julia packages into C-callable shared libraries during the build process.

**Solution**: The `compile_library()` method orchestrates a multi-step compilation:
1. Validates source directory and Julia project structure
2. Invokes PackageCompiler.jl through the Julia executable
3. Generates shared library (.so/.dylib/.dll) and header files
4. Creates Meson CustomTarget objects for build dependency tracking
5. Returns InternalDependency objects for linking

**Key Components**:
- **Source Directory**: Julia project containing Project.toml and source files
- **Precompile File**: Optional Julia script defining C-callable interface (@ccallable exports)
- **Header Files**: C header files defining the library API
- **Output Library**: Platform-specific shared library artifact

**Design Rationale**: Using CustomTarget allows Meson to properly track dependencies and rebuild Julia libraries only when source files change, integrating Julia compilation into the incremental build process.

### Module Registration System

**Problem**: Install and register the module with an existing Meson installation.

**Solution**: Provide an `install.py` script that:
- Locates the Meson installation directory via Python introspection
- Copies the module file to Meson's modules directory
- Provides instructions for registering the module in Meson's module registry

**Alternatives Considered**: 
- Package as a pip-installable extension (rejected due to complexity of modifying Meson internals)
- Subproject approach (rejected as modules are better suited for toolchain integration)

**Trade-offs**: Manual installation requires user intervention but provides maximum compatibility across Meson versions and installation methods.

## External Dependencies

### Core Dependencies

1. **Julia Runtime** (version 1.6+)
   - Purpose: Execute Julia code and compile packages
   - Detection: System PATH search for `julia` executable
   - Validation: Version checking and package availability verification

2. **PackageCompiler.jl**
   - Purpose: Compile Julia packages into shared libraries
   - Type: Julia package dependency
   - Installation: Via Julia package manager (`Pkg.add("PackageCompiler")`)
   - Critical for: Generating C-callable shared libraries from Julia code

3. **Meson Build System** (version 0.50.0+)
   - Purpose: Host build system that loads and executes this module
   - Integration: Module extends ExtensionModule base class
   - APIs Used: CustomTarget, Dependency, ExternalProgram, ModuleReturnValue

4. **C Compiler Toolchain**
   - Purpose: Link compiled Julia libraries with C/C++ executables
   - Type: System dependency (GCC, Clang, MSVC)
   - Managed by: Meson's native compiler detection

### Python Dependencies

1. **mesonbuild** package
   - Purpose: Provides module API, type checking, and build system integration
   - Key modules used:
     - `ExtensionModule`: Base class for module implementation
     - `CustomTarget`: Build target for Julia compilation
     - `Dependency`, `ExternalLibrary`, `InternalDependency`: Dependency modeling
     - `ExternalProgram`: Julia executable wrapper

### Build Artifacts

- **Shared Libraries**: Platform-specific (.so on Linux, .dylib on macOS, .dll on Windows)
- **Header Files**: C API definitions for compiled Julia libraries
- **Installation**: Optional installation to system directories via Meson install targets