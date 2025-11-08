# SPDX-License-Identifier: Apache-2.0
# Copyright 2024 The Meson development team

"""
Meson module for Julia language support.

This module provides functionality to compile Julia libraries
into C-callable shared libraries using PackageCompiler.jl.
"""

from __future__ import annotations
import os
import typing as T

from . import ExtensionModule, ModuleReturnValue, ModuleInfo
from .. import mlog
from ..build import CustomTarget, Executable
from ..coredata import UserFeatureOption
from ..dependencies import Dependency, ExternalLibrary, InternalDependency
from ..interpreter.type_checking import NoneType
from ..interpreterbase import typed_pos_args, typed_kwargs, KwargInfo, noPosargs
from ..mesonlib import MachineChoice, MesonException, version_compare
from ..programs import ExternalProgram

if T.TYPE_CHECKING:
    from typing_extensions import TypedDict

    from . import ModuleState
    from ..build import BuildTarget
    from ..interpreter import Interpreter

    class CompileLibraryKwargs(TypedDict):
        """Keyword arguments for compile_library method."""
        lib_name: str
        source_dir: str
        precompile_file: T.Optional[str]
        header_files: T.List[str]
        install: bool
        install_dir: T.Optional[str]


class JuliaModule(ExtensionModule):
    """Meson module for Julia language support."""

    INFO = ModuleInfo('julia', '0.1.0')

    def __init__(self, interpreter: Interpreter) -> None:
        super().__init__(interpreter)
        self.methods.update({
            'find_installation': self.find_installation,
            'compile_library': self.compile_library,
        })

    @noPosargs
    @typed_kwargs(
        'julia.find_installation',
        KwargInfo('required', (bool, UserFeatureOption), default=True),
        KwargInfo('modules', (list, NoneType), default=None, listify=True),
    )
    def find_installation(self, state: ModuleState, args: T.Tuple, kwargs: T.Dict[str, T.Any]) -> JuliaInstallation:
        """
        Find a Julia installation.

        Args:
            required: Whether Julia is required (default: True)
            modules: List of Julia packages that must be available

        Returns:
            JuliaInstallation object
        """
        required = kwargs['required']
        modules = kwargs['modules']

        # Find julia executable
        julia_exe = state.find_program('julia', required=required, for_machine=MachineChoice.HOST)
        
        if not julia_exe.found():
            if required:
                raise MesonException('Julia not found')
            return JuliaInstallation(None, state)

        # Get Julia version
        version_cmd = [julia_exe, '--version']
        res = self.interpreter.run_command_impl(state.current_node, version_cmd,
                                                  {}, True)
        if res.returncode != 0:
            raise MesonException('Failed to get Julia version')
        
        version_str = res.stdout.strip()
        # Parse version from output like "julia version 1.9.0"
        try:
            version = version_str.split()[2]
        except (IndexError, ValueError):
            mlog.warning('Could not parse Julia version string:', version_str)
            version = 'unknown'

        mlog.log('Found Julia:', version)

        installation = JuliaInstallation(julia_exe, state, version=version)

        # Check for required modules
        if modules:
            for module in modules:
                if not installation.has_module(module):
                    if required:
                        raise MesonException(f'Julia module {module} not found. '
                                           f'Install it with: julia -e \'using Pkg; Pkg.add("{module}")\'')
                    else:
                        mlog.warning(f'Julia module {module} not found')

        return installation

    @typed_pos_args('julia.compile_library', object)
    @typed_kwargs(
        'julia.compile_library',
        KwargInfo('lib_name', str, required=True),
        KwargInfo('source_dir', str, required=True),
        KwargInfo('precompile_file', (str, NoneType), default=None),
        KwargInfo('header_files', (list, NoneType), default=None, listify=True),
        KwargInfo('install', bool, default=False),
        KwargInfo('install_dir', (str, NoneType), default=None),
    )
    def compile_library(self, state: ModuleState, args: T.Tuple[object], 
                       kwargs: CompileLibraryKwargs) -> ModuleReturnValue:
        """
        Compile a Julia package into a C-callable shared library.

        Args:
            julia_installation: JuliaInstallation object from find_installation()
            lib_name: Name of the library (without 'lib' prefix or extension)
            source_dir: Directory containing the Julia package
            precompile_file: Optional Julia file to run for precompilation
            header_files: Optional list of C header files to include
            install: Whether to install the library (default: False)
            install_dir: Custom installation directory

        Returns:
            Dependency object that can be linked to executables
        """
        julia_installation = args[0]
        
        if not isinstance(julia_installation, JuliaInstallation):
            raise MesonException('First argument must be a JuliaInstallation object from julia.find_installation()')

        if not julia_installation.found():
            raise MesonException('Julia installation not found')

        lib_name = kwargs['lib_name']
        source_dir = kwargs['source_dir']
        precompile_file = kwargs.get('precompile_file')
        header_files = kwargs.get('header_files', [])
        install = kwargs['install']
        install_dir = kwargs.get('install_dir')

        # Determine platform-specific library naming
        # Note: PackageCompiler keeps 'lib' prefix on all platforms
        host_system = state.environment.machines.host.system
        lib_prefix = 'lib'
        
        if host_system == 'darwin':
            lib_suffix = '.dylib'
            lib_dir = 'lib'
        elif host_system == 'windows':
            lib_suffix = '.dll'
            lib_dir = 'bin'
        else:
            lib_suffix = '.so'
            lib_dir = 'lib'
        
        lib_filename = f'{lib_prefix}{lib_name}{lib_suffix}'

        # Build the Julia compilation script
        build_dir = os.path.join(state.environment.get_build_dir(), 'julia_build', lib_name)
        compile_script = self._generate_compile_script(
            lib_name, source_dir, build_dir, precompile_file
        )

        # Create custom target to compile Julia library
        script_file = os.path.join(state.environment.get_build_dir(), f'compile_{lib_name}.jl')
        
        # Write compile script
        with open(script_file, 'w') as f:
            f.write(compile_script)

        # Run Julia compilation
        julia_exe = julia_installation.julia_exe
        compile_command = [julia_exe, script_file]
        
        # Determine installation settings
        if install:
            if install_dir:
                install_target_dir = install_dir
            else:
                install_target_dir = state.environment.get_libdir() if host_system != 'windows' else state.environment.get_bindir()
            install_mode = (False, False, 0o644)
            install_tag = ['runtime']
        else:
            install_target_dir = None
            install_mode = None
            install_tag = None

        # Note: install, install_dir, and header_files are parsed but not fully implemented
        # This would require deeper Meson API integration for proper IncludeDirs handling
        # and Windows import library support. For now, libraries are built but not installed.
        if install:
            mlog.warning('Installation support is experimental and may not work correctly.')
        if header_files:
            mlog.warning('Header file installation is not yet implemented.')

        compile_target = CustomTarget(
            f'{lib_name}_compile',
            state.subdir,
            state.subproject,
            state.environment,
            compile_command,
            [],  # inputs
            [f'julia_build/{lib_name}/{lib_dir}/{lib_filename}'],  # outputs (platform-specific)
            state.is_build_only_subproject,
            build_by_default=True,
        )

        # Create dependency for linking
        lib_path = os.path.join(build_dir, lib_dir, lib_filename)
        
        # Platform-specific link arguments
        # Note: Windows MSVC may require the import library (.lib) which is not yet handled
        if host_system == 'windows':
            mlog.warning('Windows support is experimental. MSVC users may need to manually link the import library.')
            link_args = [lib_path]
        else:
            link_args = [f'-L{os.path.join(build_dir, lib_dir)}', f'-l{lib_name}']
        
        julia_dep = InternalDependency(
            f'julia_{lib_name}',
            [],  # include_dirs - not yet implemented
            link_args,
            [],  # compile_args
            [],
            [],
            [compile_target],
            [],
            {},
            {},
            '',
        )

        return ModuleReturnValue(julia_dep, [compile_target])

    def _generate_compile_script(self, lib_name: str, source_dir: str, 
                                 build_dir: str, precompile_file: T.Optional[str]) -> str:
        """Generate Julia script to compile the library."""
        script = f'''
using PackageCompiler

# Ensure output directory exists
mkpath("{build_dir}")

# Compile the library
create_library(
    "{source_dir}",
    "{build_dir}";
    lib_name="{lib_name}",
'''
        
        if precompile_file:
            script += f'    precompile_execution_file="{precompile_file}",\n'
        
        script += '''
    incremental=false,
    filter_stdlibs=false,
)

println("Julia library compiled successfully to {build_dir}")
'''
        return script


class JuliaInstallation:
    """Represents a Julia installation."""

    def __init__(self, julia_exe: T.Optional[ExternalProgram], state: ModuleState, 
                 version: str = 'unknown') -> None:
        self.julia_exe = julia_exe
        self.state = state
        self.version = version
        self._cached_modules: T.Dict[str, bool] = {}

    def found(self) -> bool:
        """Check if Julia installation was found."""
        return self.julia_exe is not None and self.julia_exe.found()

    def has_module(self, module_name: str) -> bool:
        """
        Check if a Julia module/package is available.

        Args:
            module_name: Name of the Julia package

        Returns:
            True if the module is available, False otherwise
        """
        if module_name in self._cached_modules:
            return self._cached_modules[module_name]

        if not self.found():
            return False

        # Check if module can be loaded
        check_cmd = [self.julia_exe, '-e', f'using {module_name}']
        res = self.state.run_command(check_cmd, {})
        
        has_module = res.returncode == 0
        self._cached_modules[module_name] = has_module
        
        if has_module:
            mlog.log(f'Julia module {module_name}: found')
        else:
            mlog.log(f'Julia module {module_name}: not found')
            
        return has_module

    def get_version(self) -> str:
        """Get Julia version string."""
        return self.version


def initialize(interp: Interpreter) -> JuliaModule:
    """Initialize the Julia module."""
    return JuliaModule(interp)
