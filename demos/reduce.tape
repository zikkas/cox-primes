Output "demos/reduce.gif"
Set Shell "bash"
Set FontSize 14
Set FontFamily "Adwaita Mono"
Set Columns 64
Set Rows 18
Set Padding 20
Set Theme "Catppuccin Mocha"
Set Framerate 12
Set TypingSpeed 30ms

Env PS1 "λ "

Type "uv run python -m forms reduce 3 -3 1 --trace"
Enter
Sleep 1500ms

Type "uv run python -m forms reduce 29 -37 15"
Enter
Sleep 1500ms

Sleep 800ms