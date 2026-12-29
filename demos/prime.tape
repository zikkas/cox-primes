Output "demos/prime.gif"
Set Shell "bash"
Set FontSize 14
Set FontFamily "Adwaita Mono"
Set Columns 110
Set Rows 16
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