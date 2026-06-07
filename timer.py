#!/usr/bin/env python3
import time
import sys
import os
import signal
import subprocess
import json
from datetime import datetime

CONFIG = {
    "work": 25,
    "short_break": 5,
    "long_break": 15,
    "cycles_before_long": 4,
}

STATS_FILE = os.path.join(os.path.dirname(__file__), "stats.json")

COLORS = {
    "red":    "\033[91m",
    "green":  "\033[92m",
    "yellow": "\033[93m",
    "blue":   "\033[94m",
    "cyan":   "\033[96m",
    "bold":   "\033[1m",
    "dim":    "\033[2m",
    "reset":  "\033[0m",
}

def c(color, text):
    return f"{COLORS[color]}{text}{COLORS['reset']}"

def clear():
    os.system("clear")

def notify(title, message):
    try:
        subprocess.run(
            ["osascript", "-e", f'display notification "{message}" with title "{title}" sound name "Glass"'],
            capture_output=True
        )
    except Exception:
        pass

def beep():
    print("\a", end="", flush=True)

def load_stats():
    if os.path.exists(STATS_FILE):
        with open(STATS_FILE) as f:
            return json.load(f)
    return {"total_sessions": 0, "total_minutes": 0, "today": {}}

def save_stats(stats):
    with open(STATS_FILE, "w") as f:
        json.dump(stats, f, indent=2)

def record_session(minutes):
    stats = load_stats()
    today = datetime.now().strftime("%Y-%m-%d")
    stats["total_sessions"] += 1
    stats["total_minutes"] += minutes
    stats["today"][today] = stats["today"].get(today, 0) + minutes
    save_stats(stats)
    return stats

def format_time(seconds):
    m, s = divmod(seconds, 60)
    return f"{m:02d}:{s:02d}"

def progress_bar(elapsed, total, width=30):
    filled = int(width * elapsed / total)
    bar = "█" * filled + "░" * (width - filled)
    pct = int(100 * elapsed / total)
    return f"[{bar}] {pct}%"

def run_timer(label, minutes, color):
    total = minutes * 60
    start = time.time()
    paused = False
    pause_start = 0
    pause_total = 0

    def handle_sigint(sig, frame):
        nonlocal paused
        if not paused:
            sys.exit(0)

    signal.signal(signal.SIGINT, handle_sigint)

    print(f"\n  Press {c('bold', 'p')} to pause · {c('bold', 'q')} to quit · {c('bold', 's')} to skip\n")
    time.sleep(1)

    # Make stdin non-blocking
    import tty, termios, select
    old_settings = termios.tcgetattr(sys.stdin)
    try:
        tty.setraw(sys.stdin.fileno())
        while True:
            if not paused:
                elapsed = time.time() - start - pause_total
            remaining = max(0, total - elapsed)

            clear()
            print()
            print(f"  {c(color, c('bold', f'  {label}  '))}")
            print()
            print(f"  {c(color, format_time(int(remaining)))}", end="")
            print(f"  {c('dim', 'remaining')}")
            print()
            print(f"  {c(color, progress_bar(elapsed, total))}")
            print()
            if paused:
                print(f"  {c('yellow', '⏸  PAUSED')}  — press {c('bold', 'p')} to resume")
            else:
                print(f"  {c('dim', 'p = pause · q = quit · s = skip')}")
            print()

            if remaining <= 0:
                return "done"

            # Check for keypresses (non-blocking)
            r, _, _ = select.select([sys.stdin], [], [], 0.1)
            if r:
                ch = sys.stdin.read(1)
                if ch == "q":
                    return "quit"
                elif ch == "s":
                    return "skip"
                elif ch == "p":
                    if paused:
                        pause_total += time.time() - pause_start
                        paused = False
                    else:
                        pause_start = time.time()
                        paused = True
            else:
                if not paused:
                    time.sleep(0.1)

    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        signal.signal(signal.SIGINT, signal.SIG_DFL)

def show_stats():
    stats = load_stats()
    today = datetime.now().strftime("%Y-%m-%d")
    today_min = stats["today"].get(today, 0)
    clear()
    print()
    print(f"  {c('bold', '📊  Vos statistiques')}")
    print()
    print(f"  Sessions totales  {c('cyan', str(stats['total_sessions']))}")
    print(f"  Minutes de focus  {c('cyan', str(stats['total_minutes']))}")
    print(f"  Aujourd'hui       {c('green', str(today_min))} min")
    print()
    print(f"  {c('dim', 'Appuyez sur Entrée pour continuer...')}")
    input()

def splash():
    clear()
    print()
    print(c("bold", "  🍅  FOCUS TIMER"))
    print(f"  {c('dim', 'Pomodoro · ' + datetime.now().strftime('%A %d %B %Y'))}")
    print()

def main():
    cycle = 0
    session_count = 0

    splash()
    w, sb, lb = CONFIG["work"], CONFIG["short_break"], CONFIG["long_break"]
    print(f"  Durées : {c('green', f'{w}min')} travail · "
          f"{c('blue', f'{sb}min')} pause courte · "
          f"{c('cyan', f'{lb}min')} pause longue")
    print()
    print(f"  {c('dim', 'Appuyez sur Entrée pour démarrer...')}")
    try:
        input()
    except (EOFError, KeyboardInterrupt):
        return

    while True:
        cycle += 1
        session_count += 1

        # Work session
        clear()
        print()
        cbl = CONFIG["cycles_before_long"]
        print(f"  {c('dim', f'Session #{session_count}  ·  Cycle {cycle}/{cbl}')}")
        result = run_timer("🎯  FOCUS", CONFIG["work"], "red")

        if result == "quit":
            break
        if result == "done":
            record_session(CONFIG["work"])
            beep()
            notify("Focus terminé ! 🎯", f"Session #{session_count} complète. Prenez une pause.")

        # Break
        if cycle >= CONFIG["cycles_before_long"]:
            break_min = CONFIG["long_break"]
            break_label = "☕  GRANDE PAUSE"
            break_color = "cyan"
            cycle = 0
        else:
            break_min = CONFIG["short_break"]
            break_label = "🌿  PAUSE COURTE"
            break_color = "blue"

        if result != "quit":
            result = run_timer(break_label, break_min, break_color)
            if result == "done":
                beep()
                notify("Pause terminée !", "Prêt pour la prochaine session ?")
            if result == "quit":
                break

    # End screen
    stats = load_stats()
    today = datetime.now().strftime("%Y-%m-%d")
    today_min = stats["today"].get(today, 0)
    clear()
    print()
    print(f"  {c('bold', '✅  Bonne session !')}")
    print()
    print(f"  Sessions aujourd'hui : {c('green', str(session_count))}")
    print(f"  Minutes de focus     : {c('green', str(today_min))}")
    print()

if __name__ == "__main__":
    main()
