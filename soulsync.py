"""
SoulSync - Console prototype
Features:
- Add tasks with start/end times
- Detect overlaps
- View day organized time-wise
- Time left to next task
- Motivational quote
- Care Mode toggle (for menstrual support)
- Save to CSV or JSON
- Mood tracker with AI suggestions
- Personal goals
- Complete tasks and productivity score
- Weekly report
"""
import csv
import datetime
import json
import os
import random
import sys
from dataclasses import dataclass, field
from typing import List

QUOTES = [
    "Believe in yourself — small steps build big change.",
    "Take a breath. You’ve got this.",
    "Focus on progress, not perfection.",
    "One task at a time — that’s enough for today."
]

@dataclass(order=True)
class Task:
    start: datetime.time = field(compare=True)
    end: datetime.time
    name: str
    category: str  # e.g., Class, Study, Break
    priority: str  # High / Medium / Low
    completed: bool = False

    def duration_minutes(self):
        s = datetime.timedelta(hours=self.start.hour, minutes=self.start.minute)
        e = datetime.timedelta(hours=self.end.hour, minutes=self.end.minute)
        # handle overnight spanning (not expected but safe)
        if e < s:
            e += datetime.timedelta(days=1)
        return int((e - s).total_seconds() // 60)

def parse_time(t: str):
    """Parse time like '09:30' or '9:30' -> datetime.time"""
    try:
        parts = t.strip().split(':')
        h, m = int(parts[0]), int(parts[1])
        return datetime.time(hour=h, minute=m)
    except Exception:
        raise ValueError("Time must be in HH:MM format (24-hour)")

class SoulSync:
    def __init__(self, user_name="User", gender="neutral", care_mode=False):
        self.tasks: List[Task] = []
        self.user_name = user_name
        self.gender = gender.lower()
        self.care_mode = care_mode
        self.mood = 'neutral'  # happy, sad, stressed, neutral
        self.productivity_score = 0
        self.personal_goals = []
        self.weekly_report = {'completed_tasks': 0, 'total_tasks': 0, 'average_mood': 'neutral'}

    def add_task(self, name, start_str, end_str, category="General", priority="Medium"):
        start = parse_time(start_str)
        end = parse_time(end_str)
        if (datetime.timedelta(hours=end.hour, minutes=end.minute) <=
            datetime.timedelta(hours=start.hour, minutes=start.minute)):
            print("Warning: End time is not after start time. Please check.")
        t = Task(start=start, end=end, name=name, category=category, priority=priority)
        self.tasks.append(t)
        self.tasks.sort()
        self.weekly_report['total_tasks'] += 1
        self._check_overlaps_for_task(t)

    def _check_overlaps_for_task(self, new_task: Task):
        conflicts = []
        for t in self.tasks:
            if t is new_task:
                continue
            # if times overlap
            s1 = datetime.timedelta(hours=new_task.start.hour, minutes=new_task.start.minute)
            e1 = datetime.timedelta(hours=new_task.end.hour, minutes=new_task.end.minute)
            s2 = datetime.timedelta(hours=t.start.hour, minutes=t.start.minute)
            e2 = datetime.timedelta(hours=t.end.hour, minutes=t.end.minute)
            # overlap condition
            if s1 < e2 and s2 < e1:
                conflicts.append(t)
        if conflicts:
            print("\n⚠ Overlap detected with the following task(s):")
            for c in conflicts:
                print(f" - {c.name} ({c.start.strftime('%H:%M')} - {c.end.strftime('%H:%M')}) | Priority: {c.priority}")
            print("Consider editing one of the conflicting tasks.\n")

    def view_day(self):
        if not self.tasks:
            print("No tasks for today.")
            return
        print("\nToday's Schedule (time-wise):")
        print("-" * 60)
        print(f"{'Start':<7} {'End':<7} {'Task':<20} {'Cat':<10} {'Pri':<6} {'Dur(min)':>8} {'Done':<5}")
        print("-" * 60)
        for t in self.tasks:
            done = "✓" if t.completed else ""
            print(f"{t.start.strftime('%H:%M'):<7} {t.end.strftime('%H:%M'):<7} {t.name:<20} {t.category:<10} {t.priority:<6} {t.duration_minutes():>8} {done:<5}")
        print("-" * 60)
        if self.care_mode and self.gender in ('female','f','girl','woman'):
            print("💜 Care Mode is ON today — schedule adjusted for comfort (extra breaks suggested).")

    def time_left_to_next(self):
        now = datetime.datetime.now().time()
        upcoming = None
        for t in self.tasks:
            if t.start > now:
                upcoming = t
                break
            # if currently in a task
            if t.start <= now < t.end:
                print(f"You are currently in: {t.name} (ends at {t.end.strftime('%H:%M')})")
                remain = datetime.timedelta(hours=t.end.hour, minutes=t.end.minute) - datetime.timedelta(hours=now.hour, minutes=now.minute, seconds=now.second)
                mins = int(remain.total_seconds() // 60)
                print(f"Time left in current task: {mins} minute(s).")
                return
        if upcoming:
            delta = datetime.timedelta(hours=upcoming.start.hour, minutes=upcoming.start.minute) - datetime.timedelta(hours=now.hour, minutes=now.minute, seconds=now.second)
            mins = int(delta.total_seconds() // 60)
            if mins < 0:
                mins = 0
            print(f"Next: {upcoming.name} at {upcoming.start.strftime('%H:%M')} — starts in {mins} minute(s).")
        else:
            print("No more tasks today.")

    def daily_quote(self):
        print("\n✨ Daily motivation:")
        print(random.choice(QUOTES))

    def set_mood(self, mood):
        self.mood = mood.lower()
        # Adjust suggestions based on mood
        if mood == 'stressed':
            print("AI Suggestion: Take a 10-minute break to relax.")
        elif mood == 'sad':
            print("AI Suggestion: Listen to your favorite song or call a friend.")
        else:
            print(f"Mood set to {mood}.")

    def add_personal_goal(self, goal):
        self.personal_goals.append(goal)
        print("Personal goal added.")

    def complete_task(self, task_name):
        for task in self.tasks:
            if task.name.lower() == task_name.lower():
                if not task.completed:
                    task.completed = True
                    self.productivity_score += 10 if task.priority.lower() == 'high' else 5
                    self.weekly_report['completed_tasks'] += 1
                    print(f"Task '{task.name}' marked as completed. Productivity score: {self.productivity_score}")
                else:
                    print(f"Task '{task.name}' is already completed.")
                return
        print(f"Task '{task_name}' not found.")

    def generate_weekly_report(self):
        completion_rate = (self.weekly_report['completed_tasks'] / self.weekly_report['total_tasks']) * 100 if self.weekly_report['total_tasks'] > 0 else 0
        print(f"\n--- Weekly Report ---")
        print(f"Tasks Completed: {self.weekly_report['completed_tasks']}/{self.weekly_report['total_tasks']} ({completion_rate:.1f}%)")
        print(f"Average Mood: {self.weekly_report['average_mood']}")
        print(f"Personal Goals: {len(self.personal_goals)} set")
        print("--- End Report ---")

    def save_to_csv(self, filename="schedule.csv"):
        with open(filename,'w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Start","End","Name","Category","Priority","DurationMin","Completed"])
            for t in self.tasks:
                writer.writerow([t.start.strftime('%H:%M'), t.end.strftime('%H:%M'), t.name, t.category, t.priority, t.duration_minutes(), t.completed])
        print(f"Saved schedule to {filename}")

    def save_to_json(self, filename="schedule.json"):
        data = {
            'user_name': self.user_name,
            'gender': self.gender,
            'care_mode': self.care_mode,
            'mood': self.mood,
            'productivity_score': self.productivity_score,
            'personal_goals': self.personal_goals,
            'weekly_report': self.weekly_report,
            'tasks': [{'start': t.start.strftime('%H:%M'), 'end': t.end.strftime('%H:%M'), 'name': t.name, 'category': t.category, 'priority': t.priority, 'completed': t.completed} for t in self.tasks]
        }
        with open(filename, 'w') as f:
            json.dump(data, f)
        print(f"Saved schedule to {filename}")

    def load_from_json(self, filename="schedule.json"):
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                data = json.load(f)
            self.user_name = data.get('user_name', 'User')
            self.gender = data.get('gender', 'neutral')
            self.care_mode = data.get('care_mode', False)
            self.mood = data.get('mood', 'neutral')
            self.productivity_score = data.get('productivity_score', 0)
            self.personal_goals = data.get('personal_goals', [])
            self.weekly_report = data.get('weekly_report', {'completed_tasks': 0, 'total_tasks': 0, 'average_mood': 'neutral'})
            self.tasks = [Task(parse_time(t['start']), parse_time(t['end']), t['name'], t['category'], t['priority'], t['completed']) for t in data['tasks']]
            print(f"Loaded data from {filename}")
        else:
            print(f"No file {filename} found.")

def main():
    print("Welcome to SoulSync (prototype) 💜")
    name = input("Your name: ").strip() or "User"
    gender = input("Gender (male/female/neutral) [optional]: ").strip().lower() or "neutral"
    care = False
    if gender in ('female','f','girl','woman'):
        ans = input("Enable Care Mode for menstrual support if needed today? (y/n): ").strip().lower()
        care = ans == 'y'
    app = SoulSync(user_name=name, gender=gender, care_mode=care)
    app.load_from_json()

    while True:
        print("\nMenu: 1) Add task  2) View day  3) Time left  4) Daily quote  5) Set mood  6) Add goal  7) Complete task  8) Weekly report  9) Save CSV  10) Save JSON  11) Quit")
        choice = input("Choice: ").strip()
        if choice == '1':
            nm = input("Task name: ").strip()
            st = input("Start time (HH:MM 24h): ").strip()
            en = input("End time (HH:MM 24h): ").strip()
            cat = input("Category (Class/Study/Break/Personal): ").strip() or "General"
            pri = input("Priority (High/Medium/Low): ").strip() or "Medium"
            try:
                app.add_task(nm, st, en, category=cat, priority=pri)
            except Exception as e:
                print("Failed to add task:", e)
        elif choice == '2':
            app.view_day()
        elif choice == '3':
            app.time_left_to_next()
        elif choice == '4':
            app.daily_quote()
        elif choice == '5':
            mood = input("Set mood (happy/sad/stressed/neutral): ").strip().lower()
            app.set_mood(mood)
        elif choice == '6':
            goal = input("Personal goal: ").strip()
            app.add_personal_goal(goal)
        elif choice == '7':
            task_name = input("Task name to complete: ").strip()
            app.complete_task(task_name)
        elif choice == '8':
            app.generate_weekly_report()
        elif choice == '9':
            filename = input("Filename (default schedule.csv): ").strip() or "schedule.csv"
            app.save_to_csv(filename)
        elif choice == '10':
            filename = input("Filename (default schedule.json): ").strip() or "schedule.json"
            app.save_to_json(filename)
        elif choice == '11':
            app.save_to_json()
            print("Good luck! ✨")
            break
        else:
            print("Invalid choice. Enter 1-11.")

if __name__ == "__main__":
    main()
