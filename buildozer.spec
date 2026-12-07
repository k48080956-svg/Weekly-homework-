

[app]

title = Weekly Homework
package.name = weeklyhomework
package.domain = org.homeworkmanager

source.dir = .
source.include_exts = py,json

version = 1.0

requirements = python3==3.12.8,hostpython3==3.12.8,kivy,pyjnius

orientation = portrait
fullscreen = 0

android.api = 35
android.minapi = 26
android.build_tools_version = 35.0.0
android.archs = arm64-v8a
android.permissions = POST_NOTIFICATIONS,VIBRATE
android.accept_sdk_license = True

p4a.bootstrap = sdl2

[buildozer]

log_level = 2
warn_on_root = 0
