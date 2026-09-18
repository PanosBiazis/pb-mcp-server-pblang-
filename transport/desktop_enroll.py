"""Private local enrollment OS boundary. Never an MCP entry or desktop worker.

PBLang owns the form, confirmation and foreground decision. This host validates
the bounded private frame again and publishes one new owner-only credential.
"""
import contextlib
import importlib.util
import os
from pathlib import Path
import secrets
import select
import socket
import stat
import subprocess
import sys
import tempfile
import time


_modules={}


def load(name):
    if name not in ("desktop_launch","desktop_guard"):raise ValueError("unsupported bootstrap module")
    if name in _modules:return _modules[name]
    spec=importlib.util.spec_from_file_location("pb_enroll_"+name,Path(__file__).absolute().parent/(name+".py"))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    _modules[name]=module;return module


def credential(secret):
    if type(secret) is not str or not 8 <= len(secret) <= 256 or secret.strip()!=secret:
        raise ValueError("invalid local code")
    raw=secret.encode("utf-8")
    if len(raw)>256 or any(b<32 or b==127 for b in raw):raise ValueError("invalid local code")
    return raw


def publish(control, secret):
    """Write/fsync a private temporary inode, then link without replacing a name."""
    raw=credential(secret)
    control=Path(control).absolute()
    if control!=control.resolve():raise ValueError("invalid control directory")
    directory=os.open(control,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
    temp=".enroll-"+secrets.token_hex(16);file=None
    try:
        info=os.fstat(directory)
        if info.st_uid!=os.getuid() or stat.S_IMODE(info.st_mode)!=0o700:raise ValueError("invalid control directory")
        file=os.open(temp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600,dir_fd=directory)
        os.fchmod(file,0o600)
        offset=0
        while offset<len(raw):
            count=os.write(file,raw[offset:])
            if count<=0:raise OSError("incomplete local write")
            offset+=count
        os.fsync(file)
        current=control.lstat()
        if (current.st_dev,current.st_ino)!=(info.st_dev,info.st_ino):raise ValueError("control directory changed")
        # O_EXCL semantics on publication: an existing file, link or directory
        # is never overwritten, including concurrent enrollment attempts.
        os.link(temp,".pb_master_control_unlock",src_dir_fd=directory,dst_dir_fd=directory,follow_symlinks=False)
        os.unlink(temp,dir_fd=directory);os.fsync(directory)
    finally:
        if file is not None:
            with contextlib.suppress(FileNotFoundError):
                current=os.stat(temp,dir_fd=directory,follow_symlinks=False)
                own=os.fstat(file)
                if (current.st_dev,current.st_ino)==(own.st_dev,own.st_ino):os.unlink(temp,dir_fd=directory)
            os.close(file)
        os.close(directory)


def session(channel, control, guard, deadline_seconds=600, heartbeat_seconds=5):
    channel.setblocking(False)
    initial=guard.encode({"event":"ready"})
    if channel.send(initial)!=len(initial):raise OSError("enrollment channel unavailable")
    reader=guard.Lines(4096);start=beat=time.monotonic()
    while True:
        now=time.monotonic()
        if now-start>=deadline_seconds or now-beat>=heartbeat_seconds:
            return "cancelled"
        if reader.started is not None and now-reader.started>=5:return "cancelled"
        ready,_,_=select.select([channel],[],[],min(.25,deadline_seconds-(now-start),heartbeat_seconds-(now-beat)))
        if not ready:continue
        raw=channel.recv(4096)
        if not raw:return "cancelled"
        for line in reader.feed(raw,now):
            message=guard.decode(line)
            if message=={"action":"heartbeat"}:beat=now;continue
            if message=={"action":"cancel"}:return "cancelled"
            if type(message) is not dict or set(message)!={"action","secret","foreground"} or message["action"]!="enroll" or message["foreground"] is not True:
                raise ValueError("invalid private enrollment message")
            publish(control,message["secret"])
            # Once published, closing the UI cannot undo a completed save.
            answer=guard.encode({"event":"enrolled"})
            with contextlib.suppress(OSError):channel.send(answer)
            return "enrolled"


def run(root, pin, control, environment):
    launch=load("desktop_launch")
    root=launch.verify(root,pin);display=launch._display(environment)
    control=Path(control).absolute()
    if control!=control.resolve():raise ValueError("invalid control directory")
    launch._directory(control,0o700)
    try:os.lstat(control/".pb_master_control_unlock")
    except FileNotFoundError:pass
    else:raise ValueError("already enrolled")
    guard=load("desktop_guard");ui=None
    with tempfile.TemporaryDirectory(prefix="pb-desktop-enroll-") as temporary:
        env=launch.ui_environment(Path(temporary),display,environment)
        left,right=socket.socketpair()
        try:
            ui=subprocess.Popen(["/usr/bin/prlimit","--as=1610612736","--nofile=128","--core=0","--",
                str(root/"pblang/target/release/pblang"),"run","tools/desktop_enrollment.sapp","--allow-all"],
                cwd=root/"pb-mcp-server",env=env,stdin=right.fileno(),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                start_new_session=True,close_fds=True)
            right.close()
            try:result=session(left,control,guard)
            except guard.GuardError:raise ValueError("invalid private enrollment frame") from None
            if result=="enrolled":
                # Let the UI consume the acknowledgement and close itself.
                # waitid WNOWAIT keeps its leader reserved until group cleanup.
                end=time.monotonic()+1
                while time.monotonic()<end:
                    if os.waitid(os.P_PID,ui.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT) is not None:break
                    time.sleep(.025)
            return result
        finally:
            launch._kill(ui);left.close();right.close()


if __name__=="__main__":
    launch=load("desktop_launch")
    try:
        if len(sys.argv)!=3:raise ValueError("release pin and enrollment directory required")
        launch.configure_process()
        print(run(Path(__file__).absolute().parent.parent,sys.argv[1],sys.argv[2],os.environ))
    except (OSError,ValueError,RecursionError,launch.LaunchError,launch.LaunchInterrupted):
        print("PB-MCP local code setup did not complete. Existing enrollment was preserved; if Save was pressed, check local enrollment before retrying.",file=sys.stderr)
        raise SystemExit(1)
