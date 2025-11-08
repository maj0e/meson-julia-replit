project('julia-example', 'c', version: '0.1.0')

julia_mod = import('julia')

julia = julia_mod.find_installation(
    required: true,
    modules: ['PackageCompiler']
)

julia_dep = julia_mod.compile_library(
    julia,
    lib_name: 'julialib',
    source_dir: meson.current_source_dir() / 'JuliaLib',
    precompile_file: meson.current_source_dir() / 'JuliaLib' / 'precompile.jl',
    header_files: [meson.current_source_dir() / 'julialib.h'],
    install: true,
)

executable('julia_test',
    'c_program/main.c',
    dependencies: julia_dep,
    install: true
)
