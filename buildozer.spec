[app]
title = L'Abime de Verre
package.name = abimedeverre
package.domain = fr.jeu
source.dir = .
source.include_exts = py,json,txt
version = 1.0.0
requirements = python3,pygame
orientation = landscape
fullscreen = 1

# Build Android ARM64 (compatible with the realme 12x 5G)
android.archs = arm64-v8a
android.minapi = 23
android.api = 35
android.ndk = 28b
android.permissions =
android.accept_sdk_license = True

p4a.bootstrap = sdl2
p4a.local_recipes = ./p4a-recipes

[buildozer]
log_level = 2
warn_on_root = 1
