Output "demos/equiv.gif"
Set Shell "bash"
Set FontSize 48
Set Width 2480
Set Height 720
Set FontFamily "Adwaita Mono"
Set Padding 20
Set Theme "Catppuccin Mocha"
Set Framerate 12
Set TypingSpeed 30ms

Env PS1 "λ "

Type "uv run python -m forms equiv 2 2 3 2 -2 3"
Enter
Sleep 1500ms

Type "uv run python -m forms equiv 3 -2 5 3 2 5 --improper"
Enter
Sleep 1500ms

Type "uv run python -m forms equiv 2 2 3 1 1 1"
Enter
Sleep 1500ms

Sleep 800ms
