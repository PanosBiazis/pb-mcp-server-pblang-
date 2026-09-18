"""Enrollment on the caller-owned synthetic Xvfb display; never the user desktop."""
import os
from pathlib import Path
import shutil
import subprocess
import time
from verify_desktop_operator import command, kill


def run(release, pin, stage, env, children):
    model=stage/"enrollment-model";model.mkdir();(model/"src").mkdir()
    shutil.copy2(release/"pb-mcp-server/src/desktop_enrollment.sapp",model/"src/desktop_enrollment.sapp")
    shutil.copy2(Path(__file__).resolve().parents[1]/"tests/integration/desktop_enrollment_test.sapp",model/"main.sapp")
    (model/"pblang.toml").write_text('[package]\nname="enrollment-test"\nversion="0.1.0"\nentry="main.sapp"\n')
    subprocess.run([str(release/"pblang/target/release/pblang"),"run","main.sapp","--allow-all"],cwd=model,env=env,check=True,timeout=15)
    process=None
    def start(control):
        return subprocess.Popen(["/usr/bin/python3","-I","-B",str(release/"transport/desktop_enroll.py"),pin,str(control)],
            env=env,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
    def window():
        value=command(["/usr/bin/xdotool","search","--sync","--name","^PB-MCP Create Local Code$"],env).splitlines()[0]
        command(["/usr/bin/xdotool","windowfocus","--sync",value],env);time.sleep(.3)
        return value
    def click(win,y):command(["/usr/bin/xdotool","mousemove","--window",win,"250",str(y),"click","1"],env)
    def enter(win,y,text):
        click(win,y);command(["/usr/bin/xdotool","type","--clearmodifiers",text],env)
    try:
        cancelled=stage/"enrollment-cancelled";cancelled.mkdir(mode=0o700)
        process=start(cancelled);win=window()
        assert len(children(release))==1,"enrollment started unexpected runtime processes"
        # Synthetic, empty password fields only. Useful for layout diagnostics.
        command(["/usr/bin/import","-display",env["DISPLAY"],"-window",win,str(stage/"enrollment-layout.png")],env)
        click(win,217)
        out,err=process.communicate(timeout=5);assert process.returncode==0 and out==b"cancelled\n",err
        process=None;assert list(cancelled.iterdir())==[] and not children(release)
        print("PASS native enrollment cancellation without a worker or credential",flush=True)
        control=stage/"control";process=start(control);win=window()
        enter(win,79,"launcher-synthetic-nonce");enter(win,125,"mismatched-synthetic-code");click(win,171);time.sleep(.2)
        assert process.poll() is None and list(control.iterdir())==[],"mismatched enrollment persisted"
        # No select-all: successful retry also proves both fields were cleared.
        enter(win,79,"launcher-synthetic-nonce");enter(win,125,"launcher-synthetic-nonce");click(win,171)
        out,err=process.communicate(timeout=5);assert process.returncode==0 and out==b"enrolled\n",err
        process=None;token=control/".pb_master_control_unlock"
        assert token.read_bytes()==b"launcher-synthetic-nonce" and token.stat().st_mode&0o777==0o600 and token.stat().st_nlink==1
        assert list(control.iterdir())==[token] and not children(release)
        process=start(control);out,err=process.communicate(timeout=5)
        assert process.returncode==1 and out==b"" and b"launcher-synthetic-nonce" not in err
        assert token.read_bytes()==b"launcher-synthetic-nonce" and not children(release);process=None
        print("PASS native enrollment mismatch, cleared retry, private save and existing-code preservation",flush=True)
    except BaseException:
        if (stage/"enrollment-layout.png").exists():shutil.copy2(stage/"enrollment-layout.png","/tmp/pb-enrollment-layout.png")
        raise
    finally:
        if process is not None:
            process.terminate()
            try:process.communicate(timeout=5)
            except subprocess.TimeoutExpired:kill(process)
