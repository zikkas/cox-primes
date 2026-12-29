Output "demos/reciprocity.gif"
Set Shell "bash"
Set FontSize 53
Set Width 1800
Set Height 720
Set FontFamily "Adwaita Mono"
Set Padding 20
Set Theme "Catppuccin Mocha"
Set Framerate 12
Set TypingSpeed 30ms

Env PS1 "λ "

Type "uv run python -m forms reciprocity -1 13 --trace"
Enter
Sleep 1500ms

Type "uv run python -m forms reciprocity 3 5"
Enter
Sleep 1500ms

Sleep 800ms
