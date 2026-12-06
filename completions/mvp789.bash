# Tambahkan ke ~/.bashrc: eval "$(mvp789 completion bash)"
_mvp789() {
    local cur="${COMP_WORDS[COMP_CWORD]}"
    local cmds="start open background home restart play stop status info apk update install reinstall uninstall settings logs admin doctor version completion help"
    if [ "$COMP_CWORD" -eq 1 ]; then
        COMPREPLY=( $(compgen -W "$cmds" -- "$cur") )
    else
        COMPREPLY=( $(compgen -f -- "$cur") )
    fi
}
complete -F _mvp789 mvp789
complete -F _mvp789 m789
