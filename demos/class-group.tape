Output "demos/class-group.gif"
Set Shell "bash"
Set FontSize 24
Set Width 882
Set Height 720
Set FontFamily "Adwaita Mono"
Set Padding 20
Set Theme "Catppuccin Mocha"
Set Framerate 12
Set TypingSpeed 30ms

Env PS1 "λ "

Type "uv run python -m forms class-group -56 --structure"
Enter
Sleep 1500ms

Type "uv run python -m forms class-group -20 --table"
Enter
Sleep 1500ms

Sleep 800ms
