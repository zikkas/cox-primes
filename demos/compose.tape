Output "demos/compose.gif"
Set Shell "bash"
Set FontSize 14
Set FontFamily "Adwaita Mono"
Set Columns 74
Set Rows 8
Set Padding 20
Set Theme "Catppuccin Mocha"
Set Framerate 12
Set TypingSpeed 30ms

Env PS1 "λ "

Type "uv run python -m forms compose 2 -1 3 2 1 3"
Enter
Sleep 1500ms

Type "uv run python -m forms compose 1 1 6 2 1 3"
Enter
Sleep 1500ms

Sleep 800ms