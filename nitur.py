#https://github.com/zoharnahum/nitur1212
import logging
import os
import shutil
import win32con
import win32file

import urllib.parse
import webbrowser
imgs = (".jpg", ".jpeg", ".png")

#הגדרת הקבועים
FILE_ACTION_ADDED = getattr(win32file, "FILE_ACTION_ADDED", 1)
FILE_ACTION_REMOVED = getattr(win32file, "FILE_ACTION_REMOVED", 2)
FILE_ACTION_MODIFIED = getattr(win32file, "FILE_ACTION_MODIFIED", 3)
FILE_ACTION_RENAMED_OLD_NAME = getattr(win32file, "FILE_ACTION_RENAMED_OLD_NAME", 4)
FILE_ACTION_RENAMED_NEW_NAME = getattr(win32file, "FILE_ACTION_RENAMED_NEW_NAME", 5)

log_file = open("activity.log", "a")
file_handler = logging.StreamHandler(log_file)
file_handler.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))
logger = logging.getLogger("folder_monitor")
logger.setLevel(logging.INFO)
logger.handlers.clear()
logger.addHandler(file_handler)
logger.propagate = False


def log_action(action, path):
    '''
    PRINTS LOG ACTIONS AND WRITES IN LOG PAGE
    :param action:
    :param path:
    :return:
    '''
    message = f"{action}: {path}"
    print(message, flush=True)
    logger.info(message)


exited = False
while True:
    folder = input("Enter folder path or exit to quit ")
    photosFolder = input("Enter photos folder ")
    if folder == "exit":
        exited = True
        break
    elif not os.path.exists(folder):
        continue
    #the image asking part
    pic = input("what picture do u want to search: ")
    url = f"https://www.google.com/search?q={pic}&tbm=isch"
    webbrowser.open(url)

    break

if not exited:
    dir_handle = win32file.CreateFile(folder,win32con.GENERIC_READ,win32con.FILE_SHARE_READ | win32con.FILE_SHARE_WRITE | win32con.FILE_SHARE_DELETE,None,win32con.OPEN_EXISTING,win32con.FILE_FLAG_BACKUP_SEMANTICS,None,)
    notify_filter = (
        win32con.FILE_NOTIFY_CHANGE_FILE_NAME
        | win32con.FILE_NOTIFY_CHANGE_SIZE
        | win32con.FILE_NOTIFY_CHANGE_LAST_WRITE
    )
    old_name = None

    while not exited:
        changes = win32file.ReadDirectoryChangesW(dir_handle, 8192, False, notify_filter, None, None)
        for action, name in changes:
            path = os.path.join(folder, name)
            if action == FILE_ACTION_ADDED:
                log_action("CREATED", path)
                if os.path.isfile(path) and path.lower().endswith(imgs):
                    os.makedirs(photosFolder, exist_ok=True)
                    dest_path = os.path.join(photosFolder, os.path.basename(path))
                    if not os.path.exists(dest_path):
                        try:
                            shutil.copy2(path, dest_path)
                        except Exception as e:
                            print(f"got a problem when tried to copy the img: {e}") #i added it because sometimes it gave me a "PermissionError" idk
            elif action == FILE_ACTION_REMOVED:
                log_action("DELETED", path)
            elif action == FILE_ACTION_MODIFIED:
                log_action("MODIFIED", path)
            elif action == FILE_ACTION_RENAMED_OLD_NAME:
                old_name = path
            elif action == FILE_ACTION_RENAMED_NEW_NAME:
                if old_name:
                    log_action("RENAMED", f"{old_name} -> {path}")
                    old_name = None
                else:
                    log_action("RENAMED", path)
    win32file.CloseHandle(dir_handle)

log_file.close()