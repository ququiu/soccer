# -*- coding: utf-8 -*-
"""
冒烟测试（无头模式）
==================
用 dummy 音视频驱动加载游戏，验证：
  1. 模块可加载、球队数据完整
  2. 菜单两种模式都能渲染
  3. 点球流程各状态的 handler 与绘制不抛异常
  4. 内嵌足球源码可载入独立命名空间，且红黄 AI 参数对称
  5. 源码可编译

运行： python tests/test_smoke.py
"""
import os
import sys
import re
import ast
import base64
import pathlib
import py_compile

# 无头环境：避免在无显示器/远程桌面时创建窗口失败
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "penalty_battle.py"
passed = 0
failed = 0


def check(name, fn):
    global passed, failed
    try:
        fn()
        print("PASS  %s" % name)
        passed += 1
    except Exception as e:
        print("FAIL  %s : %s: %s" % (name, type(e).__name__, e))
        failed += 1


def test_compile():
    py_compile.compile(str(SRC), doraise=True)


def test_load_module():
    import pygame
    pygame.init()
    import importlib.util
    spec = importlib.util.spec_from_file_location("pb", str(SRC))
    m = importlib.util.module_from_spec(spec)
    sys.modules["pb"] = m
    spec.loader.exec_module(m)
    assert len(m.TEAMS) >= 6, "球队数量不足"
    assert m.STATE_MENU == 0
    return m


_m = None


def _module():
    global _m
    if _m is None:
        _m = test_load_module()
    return _m


def test_menu_render():
    m = _module()
    for mode in (0, 1):
        m.game.mode = mode
        m.draw_menu()


def test_penalty_states():
    m = _module()
    m._start_penalties()
    cases = [
        (m.STATE_AIM, m.handle_aim, True),
        (m.STATE_RUNUP, m.handle_runup, False),
        (m.STATE_SHOOTING, m.handle_shooting, False),
        (m.STATE_KEEPER, m.handle_keeper, True),
        (m.STATE_AI_RUNUP, m.handle_ai_runup, False),
        (m.STATE_AI_SHOOT, m.handle_ai_shoot, False),
        (m.STATE_REBOUND, m.handle_rebound, False),
        (m.STATE_TRANSITION, m.handle_transition, False),
        (m.STATE_RESULT, m.handle_result, False),
        (m.STATE_GAMEOVER, m.handle_gameover, True),
    ]
    for state, handler, with_events in cases:
        m.game.state = state
        if with_events:
            handler([], 0.016)
        else:
            handler(0.016)
        (m.draw_gameover if state == m.STATE_GAMEOVER else m.draw_game)()


def test_embedded_soccer():
    m = _module()
    ns = m._load_soccer_ns()
    assert "robot" in ns, "内嵌足球源码未加载 robot 类"
    assert "MySprite" in ns, "内嵌足球源码未加载 MySprite 类"


def test_ai_symmetry():
    src = SRC.read_text(encoding="utf-8")
    mat = re.search(r"_SOCCER_B64\s*=\s*\((.*?)^\)", src, re.S | re.M)
    assert mat, "找不到内嵌足球源码"
    embedded = base64.b64decode("".join(re.findall(r"'([^']*)'", mat.group(1)))).decode("utf-8")
    assert embedded.count("if self.X < 400 and self.tag == 2 and self.X > 100:") == 1, "红队射程参数异常"
    assert embedded.count("if self.X > 780 and self.tag == 1 and self.X < 1100:") == 1, "黄队射程参数异常"
    calls = embedded.count("aimed_kick(") - embedded.count("def aimed_kick")
    assert calls == 0, "存在未对称的精确瞄准调用"


def test_no_missing_globals():
    src = SRC.read_text(encoding="utf-8")
    tree = ast.parse(src)
    defined = set()
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
            defined.add(n.name)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            ts = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in ts:
                if isinstance(t, ast.Name):
                    defined.add(t.id)
    import builtins
    globals_set = defined | set(dir(builtins)) | {
        "pygame", "os", "sys", "math", "random", "urllib", "struct",
        "base64", "zlib", "io", "itertools", "time",
    }
    missing = set()
    for fn in tree.body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        local = set()
        for n in ast.walk(fn):
            if isinstance(n, ast.Name):
                local.add(n.id)
            if isinstance(n, ast.arg):
                local.add(n.arg)
        for n in ast.walk(fn):
            if (isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
                    and n.id not in local and n.id not in globals_set):
                missing.add(n.id)
    assert not missing, "缺失全局引用: %s" % sorted(missing)


if __name__ == "__main__":
    print("=== 足球·点球大战 冒烟测试 ===")
    check("源码可编译", test_compile)
    check("模块加载与球队数据", test_load_module)
    check("菜单双模式渲染", test_menu_render)
    check("点球 10 个状态冒烟", test_penalty_states)
    check("内嵌足球源码加载", test_embedded_soccer)
    check("红黄 AI 参数对称", test_ai_symmetry)
    check("无缺失全局引用", test_no_missing_globals)
    print("-" * 40)
    print("结果: %d passed, %d failed" % (passed, failed))
    if failed:
        sys.exit(1)
    print("ALL TESTS PASSED")
