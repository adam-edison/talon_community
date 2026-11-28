os: mac
app: iterm2
-

tag(): terminal
#tag(): user.file_manager
tag(): user.generic_unix_shell
tag(): user.git
tag(): user.kubectl
tag(): user.tabs
tag(): user.readline

session <user.text>:
    key(cmd-i)
    sleep(100ms)
    key(tab:2)
    insert(text)
    key(enter)
    sleep(100ms)
    key(esc)

# requires keyboard shortcut defined in iterm settings
pane new [vertical]: key(shift-alt-cmd-n)

pane (max | min): key(shift-cmd-enter)

jump <number_small> <number_small>: user.pane_jump_into(number_small_1, number_small_2)

arrangement restore: key(shift-cmd-r)

primary <number_small>: user.set_iterm_tab_primary(number_small)

total <number_small>: user.set_iterm_tab_total(number_small)

cycle tabs: user.cycle_tabs()

skip <number_small>: user.skip_tab(number_small)

skip clear: user.clear_skip_list()

start ember <number>: insert("/start emb-{number}")

(term clear | clear term):
    insert("clear")
    key(enter)

clear everything: user.clear_panes_after_first()

clear everything everywhere: user.clear_panes_after_first_in_all_tabs()