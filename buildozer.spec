[app]
title = L'Abime de Verre
package.name = abimedeverre
package.domain = fr.jeu
source.dir = .
source.include_exts = py,json,txt
version = 1.0.0
requirements = python3,cython==0.29.36,pygame==2.5.2
orientation = landscape
fullscreen = 1

# Build Android ARM64 (compatible with the realme 12x 5G)
android.archs = arm64-v8a
android.minapi = 23
android.api = 35
android.ndk = 25b
android.build_tools_version = 35.0.0
android.permissions =
android.accept_sdk_license = True
android.sdk_path = /usr/local/lib/android/sdk

p4a.bootstrap = sdl2
p4a.branch = v2024.01.21
p4a.local_recipes = ./p4a-recipes

[buildozer]
log_level = 2
warn_on_root = 1
