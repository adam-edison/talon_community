os: mac
win.title: /Finances.*(- Google Sheets|docs\.google\.com\/spreadsheets)/
-

today:
    insert(user.time_format("%Y-%m-%d"))
    sleep(100ms)
    key(enter)


