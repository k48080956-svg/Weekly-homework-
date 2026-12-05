
[app]

title = Weekly Homework
package.name = homeworkmanager
package.domain = org.example
source.dir = .
source.include_exts = py,json
version = 1.0

requirements = python3,kivy,pyjnius

orientation = portrait
fullscreen = 0

android.permissions = POST_NOTIFICATIONS,VIBRATE
android.api = 35
android.minapi = 23
android.archs = arm64-v8a

[buildozer]

log_level = 2
warn_on_root = 1
