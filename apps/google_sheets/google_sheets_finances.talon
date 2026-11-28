os: mac
win.title: /Finances.*Google Sheets/
-

today:
    insert(user.time_format("%Y-%m-%d"))
    sleep(100ms)
    key(enter)


