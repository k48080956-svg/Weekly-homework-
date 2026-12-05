
import os
import json
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup

from jnius import autoclass

PythonActivity = autoclass(
    'org.kivy.android.PythonActivity'
)
Context = autoclass('android.content.Context')
NotificationChannel = autoclass(
    'android.app.NotificationChannel'
)
NotificationBuilder = autoclass(
    'android.app.Notification$Builder'
)
BuildVersion = autoclass('android.os.Build$VERSION')

FILE = "weekly_homework.json"

DAYS = [
    "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday"
]


class HomeworkApp(App):

    def build(self):
        self.tasks = {day: [] for day in DAYS}
        self.alarm_time = "16:10"
        self.last_sent = ""

        self.load_data()

        self.day = DAYS[datetime.now().weekday()]
        self.activity = PythonActivity.mActivity

        self.root = BoxLayout(
            orientation="vertical",
            padding=12,
            spacing=8
        )

        self.root.add_widget(
            Label(
                text="WEEKLY HOMEWORK MANAGER",
                font_size=23,
                size_hint_y=None,
                height=50
            )
        )

        self.day_select = Spinner(
            text=self.day,
            values=DAYS,
            size_hint_y=None,
            height=45
        )
        self.day_select.bind(text=self.change_day)
        self.root.add_widget(self.day_select)

        self.task_input = TextInput(
            hint_text="Enter homework...",
            multiline=False,
            size_hint_y=None,
            height=45
        )
        self.root.add_widget(self.task_input)

        buttons = GridLayout(
            cols=2,
            spacing=7,
            size_hint_y=None,
            height=150
        )

        self.add_button(buttons, "Add Task", self.add_task)
        self.add_button(buttons, "Complete Task", self.complete_task)
        self.add_button(buttons, "Delete Task", self.delete_task)
        self.add_button(buttons, "Refresh", self.refresh)
        self.add_button(buttons, "Send Notification", self.notify)
        self.add_button(buttons, "Set Alarm Time", self.set_alarm)

        self.root.add_widget(buttons)

        self.task_list = BoxLayout(
            orientation="vertical",
            spacing=4
        )
        self.root.add_widget(self.task_list)

        self.status = Label(
            text="Ready",
            size_hint_y=None,
            height=35
        )
        self.root.add_widget(self.status)

        self.refresh()

        Clock.schedule_interval(self.check_alarm, 10)

        return self.root

    def load_data(self):
        if os.path.exists(FILE):
            try:
                with open(FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)

                for day in DAYS:
                    self.tasks[day] = saved.get(day, [])

                self.alarm_time = saved.get("alarm", "16:10")

            except Exception:
                pass

    def save_data(self):
        with open(FILE, "w", encoding="utf-8") as f:
            json.dump({
                "tasks": self.tasks,
                "alarm": self.alarm_time
            }, f, ensure_ascii=False, indent=4)

    def add_button(self, layout, text, action):
        button = Button(text=text)
        button.bind(on_release=action)
        layout.add_widget(button)

    def change_day(self, spinner, value):
        self.day = value
        self.refresh()

    def add_task(self, instance):
        name = self.task_input.text.strip()

        if not name:
            self.status.text = "Enter a task name!"
            return

        self.tasks[self.day].append({
            "name": name,
            "done": False
        })

        self.task_input.text = ""
        self.save_data()
        self.refresh()
        self.status.text = "Task added!"

    def select_task(self, title, complete):
        items = self.tasks[self.day]

        if not items:
            self.status.text = "No tasks available!"
            return

        layout = BoxLayout(
            orientation="vertical",
            spacing=5,
            padding=8
        )

        popup = Popup(
            title=title,
            content=layout,
            size_hint=(0.9, 0.8)
        )

        for i, task in enumerate(items):
            button = Button(
                text=f"{i+1}. {task['name']}",
                size_hint_y=None,
                height=45
            )

            def action(instance, index=i):
                if complete:
                    items[index]["done"] = True
                    self.status.text = "Task completed!"
                else:
                    items.pop(index)
                    self.status.text = "Task deleted!"

                self.save_data()
                self.refresh()
                popup.dismiss()

            button.bind(on_release=action)
            layout.add_widget(button)

        popup.open()

    def complete_task(self, instance):
        self.select_task("Complete Task", True)

    def delete_task(self, instance):
        self.select_task("Delete Task", False)

    def refresh(self, *args):
        self.task_list.clear_widgets()

        items = self.tasks[self.day]

        if not items:
            self.task_list.add_widget(
                Label(text="No homework today!")
            )
            return

        for task in items:
            mark = "[DONE]" if task["done"] else "[TODO]"

            self.task_list.add_widget(
                Label(
                    text=f"{mark} {task['name']}",
                    font_size=17
                )
            )

    def send_android_notification(self):
        manager = self.activity.getSystemService(
            Context.NOTIFICATION_SERVICE
        )

        channel_id = "homework_channel"

        if BuildVersion.SDK_INT >= 26:
            channel = NotificationChannel(
                channel_id,
                "Homework Notifications",
                3
            )
            manager.createNotificationChannel(channel)

            builder = NotificationBuilder(
                self.activity,
                channel_id
            )
        else:
            builder = NotificationBuilder(self.activity)

        day = DAYS[datetime.now().weekday()]

        unfinished = [
            task["name"]
            for task in self.tasks[day]
            if not task["done"]
        ]

        message = (
            ", ".join(unfinished)
            if unfinished
            else "All homework completed!"
        )

        builder.setContentTitle("Homework Reminder")
        builder.setContentText(message[:200])
        builder.setSmallIcon(
            self.activity.getApplicationInfo().icon
        )
        builder.setAutoCancel(True)

        manager.notify(1001, builder.build())

    def notify(self, instance):
        try:
            self.send_android_notification()
            self.status.text = "Notification sent!"
        except Exception as e:
            self.status.text = "Notification error!"
            print(e)

    def set_alarm(self, instance):
        layout = BoxLayout(
            orientation="vertical",
            padding=10,
            spacing=10
        )

        field = TextInput(
            text=self.alarm_time,
            hint_text="HH:MM",
            multiline=False,
            size_hint_y=None,
            height=45
        )

        layout.add_widget(field)

        popup = Popup(
            title="Set Alarm Time",
            content=layout,
            size_hint=(0.85, 0.4)
        )

        button = Button(
            text="Save",
            size_hint_y=None,
            height=45
        )

        def save_alarm(instance):
            try:
                value = datetime.strptime(
                    field.text.strip(), "%H:%M"
                ).strftime("%H:%M")

                self.alarm_time = value
                self.last_sent = ""
                self.save_data()
                self.status.text = "Alarm saved: " + value
                popup.dismiss()

            except ValueError:
                self.status.text = "Use HH:MM format!"

        button.bind(on_release=save_alarm)
        layout.add_widget(button)
        popup.open()

    def check_alarm(self, dt):
        now = datetime.now()
        current = now.strftime("%Y-%m-%d %H:%M")

        if (
            now.strftime("%H:%M") == self.alarm_time
            and current != self.last_sent
        ):
            self.last_sent = current
            try:
                self.send_android_notification()
                self.status.text = "Scheduled notification sent!"
            except Exception as e:
                print("Alarm error:", e)


if __name__ == "__main__":
    HomeworkApp().run()
