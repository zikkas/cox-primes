Output "demos/genera.gif"
Set Shell "bash"
Set FontSize 14
Set FontFamily "Adwaita Mono"
Set Columns 93
Set Rows 12
Set Padding 20
Set Theme "Catppuccin Mocha"
Set Framerate 12
Set TypingSpeed 30ms

Env PS1 "λ "

Type "uv run python -m forms genera -56"
Enter
Sleep 1500ms

Type "uv run python -m forms genera -20 --congruences"
Enter
Sleep 1500ms

Sleep 800ms