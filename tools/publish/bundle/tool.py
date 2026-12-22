"""묶는 도구(esbuild)를 찾아 돌린다. 설치: npm ci --prefix tools/publish/bundle --ignore-scripts"""
import hashlib
import os
import pathlib
import subprocess

OWN = pathlib.Path(__file__).parent / "node_modules" / ".bin" / "esbuild"
LIMIT = 60


def command():
    """도구의 자리. 설치되어 있지 않으면 빈 글."""
    named = os.environ.get("ESBUILD", "")
    return named or (str(OWN) if OWN.exists() else "")


def run(source, *options):
    """파일 하나를 넣어 돌린다. (결과 글, 하지 못한 까닭)을 돌려준다."""
    tool = command()
    if not tool:
        return "", "묶는 도구(esbuild)가 설치되어 있지 않음"
    try:
        done = subprocess.run([tool, str(source), "--charset=utf8", "--legal-comments=none", "--log-level=error", *options], capture_output=True, timeout=LIMIT)
    except (OSError, subprocess.TimeoutExpired) as error:
        return "", f"도구를 돌리지 못함({type(error).__name__})"
    made = done.stdout.decode("utf-8", "replace")
    if done.returncode or not made.strip():
        return "", f"도구가 오류를 냄: {done.stderr.decode('utf-8', 'replace').strip()[:300]}"
    return made, ""


def save(out, name, body):
    """묶은 글을 적고, 내용에서 만든 번호를 붙인 주소를 돌려준다. 내용이 같으면 주소도 같다."""
    (pathlib.Path(out) / name).write_text(body, encoding="utf-8")
    return f"{name}?v={hashlib.sha256(body.encode('utf-8')).hexdigest()[:10]}"
