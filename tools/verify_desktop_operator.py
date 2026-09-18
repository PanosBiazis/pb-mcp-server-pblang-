"""Native GTK operator on a private authenticated Xvfb display; synthetic worker."""
import contextlib
import os
from pathlib import Path
import secrets
import select
import signal
import json
import statistics
import subprocess
import time
from verify_desktop_transport import Harness, POLY


def command(args, env, timeout=10):
    return subprocess.check_output(args, env=env, stderr=subprocess.STDOUT, timeout=timeout).decode()


def kill(process):
    if process is None: return
    with contextlib.suppress(ProcessLookupError): os.killpg(process.pid, signal.SIGKILL)
    process.wait(timeout=3)


def request_window_close(display, auth, window):
    # A window-manager close request, unlike xdotool windowclose's forced
    # XDestroyWindow. Only the authenticated disposable display is targeted.
    program = r'''
import ctypes as c,sys
class Data(c.Union): _fields_=[('longs',c.c_long*5),('bytes',c.c_char*20)]
class Client(c.Structure):
 _fields_=[('type',c.c_int),('serial',c.c_ulong),('send_event',c.c_int),('display',c.c_void_p),('window',c.c_ulong),('message_type',c.c_ulong),('format',c.c_int),('data',Data)]
class Event(c.Union): _fields_=[('client',Client),('pad',c.c_long*24)]
lib=c.CDLL('libX11.so.6')
lib.XOpenDisplay.argtypes=[c.c_char_p];lib.XOpenDisplay.restype=c.c_void_p
lib.XInternAtom.argtypes=[c.c_void_p,c.c_char_p,c.c_int];lib.XInternAtom.restype=c.c_ulong
lib.XSendEvent.argtypes=[c.c_void_p,c.c_ulong,c.c_int,c.c_long,c.POINTER(Event)]
lib.XFlush.argtypes=[c.c_void_p];lib.XCloseDisplay.argtypes=[c.c_void_p]
display=lib.XOpenDisplay(sys.argv[1].encode());assert display
event=Event();event.client.type=33;event.client.display=display;event.client.window=int(sys.argv[2]);event.client.format=32
event.client.message_type=lib.XInternAtom(display,b'WM_PROTOCOLS',0)
event.client.data.longs[0]=lib.XInternAtom(display,b'WM_DELETE_WINDOW',0)
assert lib.XSendEvent(display,int(sys.argv[2]),0,0,c.byref(event))
lib.XFlush(display);lib.XCloseDisplay(display)
'''
    command(["/usr/bin/python3","-I","-B","-c",program,display,window],{"PATH":"/usr/bin:/bin","XAUTHORITY":auth})


def run(stage):
    binary = stage/"pblang/target/release/pblang"
    # No host session bus or autolaunched accessibility services in this fixture.
    # This test does not establish screen-reader compatibility of the product UI.
    env = {"PATH": "/usr/bin:/bin", "HOME": str(stage), "LANG": "C.UTF-8", "GSK_RENDERER": "cairo", "GDK_BACKEND": "x11", "GDK_DISABLE": "gl,vulkan", "LP_NUM_THREADS": "1",
           "GTK_A11Y": "none", "NO_AT_BRIDGE": "1",
           "DBUS_SESSION_BUS_ADDRESS": "unix:path=" + str(stage / "no-session-bus")}
    native=stage/"pb-mcp-server/transport"
    native.mkdir(exist_ok=True)
    native_source = stage / "operator_gtk_abi.c"
    native_source.write_text(POLY.extract_boundaries(profile="desktop_abi")["operator_gtk_abi"])
    subprocess.run(["/usr/bin/cc","-shared","-fPIC","-O2","-Wall","-Wextra","-Werror","-Wl,-z,relro,-z,now",
        str(native_source),"-Wl,--no-as-needed","-l:libgtk-4.so.1","-o",str(native/"operator_gtk_abi.so")],env=env,check=True,timeout=20)
    subprocess.run([str(binary),"run","tests/integration/desktop_operator_test.sapp","--allow-all"],cwd=stage/"pb-mcp-server",env=env,check=True,timeout=20)
    auth = stage/"operator.auth"; auth.touch(mode=0o600)
    command(["/usr/bin/xauth","-f",str(auth),"add",":9999",".",secrets.token_hex(16)],env)
    read_fd, write_fd = os.pipe(); server = ui = None; h = None
    with (stage/"operator-errors").open("wb") as log:
        try:
            server = subprocess.Popen(["/usr/bin/Xvfb","-displayfd",str(write_fd),"-screen","0","800x600x24","-nolisten","tcp","-auth",str(auth)],env=env,pass_fds=(write_fd,),stdout=log,stderr=log,start_new_session=True)
            os.close(write_fd); write_fd = None
            assert select.select([read_fd],[],[],10)[0]
            display_number=os.read(read_fd,32).strip(); assert display_number.isdigit() and display_number!=b"0"
            display=":"+display_number.decode()
            # Reuse the server cookie on the actual allocated display.
            cookie=command(["/usr/bin/xauth","-f",str(auth),"list"],env).split()[-1]
            command(["/usr/bin/xauth","-f",str(auth),"add",display,".",cookie],env)
            env.update(DISPLAY=display,XAUTHORITY=str(auth))
            h=Harness(stage,"input-hang")
            ui=subprocess.Popen(["/usr/bin/prlimit","--as=1610612736","--core=0","--",str(binary),"run","tests/integration/desktop_operator_fixture.sapp","--allow-all"],cwd=h.root,env=env,stdin=h.operator.fileno(),stdout=log,stderr=log,start_new_session=True)
            h.heartbeats=False
            window=command(["/usr/bin/xdotool","search","--sync","--name","^PB-MCP Local Control$"],env).splitlines()[0]
            command(["/usr/bin/xdotool","windowfocus","--sync",window],env)
            h.send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18"}})
            assert h.read(h.out_read)["result"]
            os.write(h.in_write,b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n'+b'{"jsonrpc":"2.0","id":2,"method":"tools/list"}\n')
            assert len(h.read(h.out_read)["result"]["tools"])==6
            h.send({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"pbremote_control_request","arguments":{"scopes":["keyboard"],"max_events":2}}})
            assert not h.read(h.out_read)["result"]["isError"]
            time.sleep(.4)
            assert not h.done.is_set() and ui.poll() is None, ("operator terminated before interaction",h.result)
            # This is an owned display containing only the synthetic operator.
            command(["/usr/bin/import","-display",display,"-window","root",str(stage/"operator.png")],env)
            print("Operator visual fixture: "+str(stage/"operator.png"),flush=True)
            # Keyboard navigation begins at the entry using a fixed native-widget
            # layout; coordinates are relative to this owned 520x420 window.
            command(["/usr/bin/xdotool","mousemove","--window",window,"250","166","click","1","type","--clearmodifiers","transport-synthetic-nonce"],env)
            command(["/usr/bin/xdotool","mousemove","--window",window,"250","258","click","1"],env)
            time.sleep(.4)
            h.send({"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"pbremote_control_status","arguments":{}}})
            reply=h.read(h.out_read)
            assert reply["result"]["structuredContent"]["state"]=="active",reply
            command(["/usr/bin/xdotool","mousemove","--window",window,"250","212","click","1"],env)
            h.send({"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"pbremote_desktop_status","arguments":{}}})
            assert h.read(h.out_read)["result"]["structuredContent"]["capture_enabled"] is False
            samples=[]
            def cpu_ticks():
                fields=Path(f"/proc/{ui.pid}/stat").read_text().split(") ",1)[1].split()
                return int(fields[11])+int(fields[12])
            for iteration in range(7):
                before=cpu_ticks();start=time.monotonic();time.sleep(1)
                after=cpu_ticks()
                if iteration>=2:samples.append({"cpu_ms":(after-before)*1000/os.sysconf("SC_CLK_TCK"),"wall_s":time.monotonic()-start})
            memory={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in Path(f"/proc/{ui.pid}/status").read_text().splitlines() if line.startswith(('VmRSS:','VmHWM:','VmSize:'))}
            print(json.dumps({"operator_idle":samples,"median_cpu_ms":statistics.median(s['cpu_ms'] for s in samples),"p95_cpu_ms":max(s['cpu_ms'] for s in samples),"memory":memory}),flush=True)
            h.effect(6);h.wait_file("fixture-effects")
            start=time.monotonic()
            command(["/usr/bin/xdotool","mousemove","--window",window,"250","350","click","1"],env)
            h.terminal("local_stop",3)
            elapsed=time.monotonic()-start
            assert (h.root/"fixture-effects").read_text()=="one\n"
            assert ui.wait(timeout=3)==0, "operator did not exit cleanly after Stop"
            print(f"PASS real GTK approval and Stop during blocked input: {elapsed*1000:.1f} ms",flush=True)
            h.close();h=None;ui=None
            for operation in ("windowunmap","wm-delete","windowclose"):
                h=Harness(stage)
                ui=subprocess.Popen(["/usr/bin/prlimit","--as=1610612736","--core=0","--",str(binary),"run","tests/integration/desktop_operator_fixture.sapp","--allow-all"],cwd=h.root,env=env,stdin=h.operator.fileno(),stdout=log,stderr=log,start_new_session=True)
                h.heartbeats=False
                window=command(["/usr/bin/xdotool","search","--sync","--name","^PB-MCP Local Control$"],env).splitlines()[0]
                command(["/usr/bin/xdotool","windowfocus","--sync",window],env)
                time.sleep(.3)
                start=time.monotonic()
                if operation=="wm-delete":request_window_close(display,str(auth),window)
                else:command(["/usr/bin/xdotool",operation,window],env)
                h.terminal("operator_disconnected" if operation=="windowclose" else "local_stop",3)
                code=ui.wait(timeout=3)
                if operation!="windowclose":assert code==0
                print(f"PASS GTK {operation}: session closed in {(time.monotonic()-start)*1000:.1f} ms",flush=True)
                h.close();h=None;ui=None
        except BaseException:
            log.flush()
            print((stage/"operator-errors").read_text()[-2500:],flush=True)
            # Keep only a bounded synthetic screenshot for debugging.
            if (stage/"operator.png").exists():
                import shutil
                shutil.copy2(stage/"operator.png","/tmp/pb-operator-synthetic.png")
            raise
        finally:
            if h: h.close()
            kill(ui);kill(server);os.close(read_fd)
            if write_fd is not None: os.close(write_fd)
