# Step 4, live mode: the startup script of the hidden second Slicer, where the job process (live_worker.py)
# runs the local model's before and after attempts while the user keeps working in their own Slicer.
# Started with --disable-settings (its own temporary settings) and --python-script; everything it needs
# comes in the BG_CONFIG environment variable (JSON). Exits by itself when the job process is gone.
import json
import os
import slicer
import qt

CONFIG = json.loads(os.environ["BG_CONFIG"])
# port: the WebServer's port (the job process picked a free one); parent_pid: the job process;
# server_url, models, effort: copied from the user's Slicey; chat_dir: where this Slicer's chats go


# hidden, not headless: without a main window Slicer has no layout and no slice views, so requests about
# views couldn't be done. With it hidden, any small window closing would count as the last one and quit Slicer
def hide_window():
    if slicer.util.mainWindow() is not None:
        slicer.util.mainWindow().hide()
    slicer.app.setQuitOnLastWindowClosed(False)


# Slicey in this Slicer: the user's local server and models, plus what an unattended Slicer needs.
# The server's API key, if any, is in the system keychain, which this Slicer reads too
def set_up_slicey():
    from SliceyLib import Settings
    Settings.setBackend("server")
    Settings.setLlmServerUrl(CONFIG["server_url"])
    Settings.setBackendModels("server", CONFIG["models"])
    Settings.setBackendModel("server", CONFIG["models"][0]["id"])   # the worker picks the job's model by name
    Settings.setBackendChecked("server", True)
    Settings.setEffort(CONFIG.get("effort", ""))
    Settings.setApprovalMode("accept")          # nobody is there to approve tool calls
    Settings.setExecutionTarget("current")
    Settings.setRenderMarkdown(False)           # on (the default) crashes Slicer in Slicey's _markdownFragment here
    Settings.setPastChatsAccess(False)
    Settings.setChatLogFolder(CONFIG["chat_dir"])   # keeps these chats out of the user's past chats


# the WebServer with exec, like the benchmark Slicer's, but only reachable from this machine:
# WebServerLogic.start() would listen on every network interface
def start_web_server():
    from WebServer import WebServerLogic, SlicerHTTPServer
    web = WebServerLogic(port=CONFIG["port"], enableSlicer=True, enableExec=True,
                         enableDICOM=False, enableStaticPages=False)
    web.server = SlicerHTTPServer(requestHandlers=web.requestHandlers, docroot=web.docroot,
                                  server_address=("127.0.0.1", CONFIG["port"]), logMessage=lambda *args: None,
                                  certfile=None, keyfile=None, enableCORS=False)
    web.server.start()
    web.serverStarted = True
    return web


# whether a process still runs, on macOS, Linux and Windows (no psutil in Slicer's Python)
def alive(pid):
    if os.name == "nt":   # os.kill(pid, 0) would end the process on Windows
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        code = ctypes.c_ulong()
        ok = kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        kernel32.CloseHandle(handle)
        return bool(ok) and code.value == 259   # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:   # exists, but belongs to another user
        return True


# quits once the job process is gone (closed, crashed, or the user's Slicer closed it), so no hidden Slicer stays behind
def check_parent():
    if not alive(CONFIG["parent_pid"]):
        print("background Slicer: the job process is gone, exiting", flush=True)
        slicer.util.exit(0)


hide_window()
set_up_slicey()
WEB = start_web_server()        # module-level names keep the server and the timer alive
PARENT_TIMER = qt.QTimer()
PARENT_TIMER.timeout.connect(check_parent)
PARENT_TIMER.start(2000)
print(f"background Slicer ready on port {CONFIG['port']}", flush=True)
