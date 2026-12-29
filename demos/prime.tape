Output "demos/prime.gif"
Set Shell "bash"
Set FontSize 35
Set Width 2560
Set Height 720
Set FontFamily "Adwaita Mono"
Set Padding 20
Set Theme "Catppuccin Mocha"
Set Framerate 12
Set TypingSpeed 30ms

Env PS1 "λ "

Type "uv run python -m forms prime 43 5"
Enter
Sleep 1500ms

Type "uv run python -m forms prime 29 5"
Enter
Sleep 1500ms

Sleep 800ms
