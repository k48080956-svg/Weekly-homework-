
import json
import os
from datetime import datetime
from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup

DAYS = [
    "Monday", "Tuesday", "Wednesday", "Thursday",
    "Friday", "Saturday", "Sunday"
]


class HomeworkApp(App):
    def build(self):
        self.title = "Weekly Homework"
        self.file_path = os.path.join(
            self.user_data_dir, "homework.json"
        )

        self.data = {
            day: [] for day in DAYS
        }
        self.alarm_time = "16:10"
        self.last_alarm = ""

        self.load_data()

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        title = Label(
            text="WEEKLY HOMEWORK",
            font_size="24sp",
            bold=True,
            size_hint_y=None,
            height=dp(55)
        )
        root.add_widget(title)

        self.day_spinner = Spinner(
            text=DAYS[datetime.now().weekday()],
            values=DAYS,
            size_hint_y=None,
            height=dp(48)
        )
        self.day_spinner.bind(text=self.refresh_tasks)
        root.add_widget(self.day_spinner)

        self.task_input = TextInput(
            hint_text="Enter a homework task",
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )
        root.add_widget(self.task_input)

        add_button = Button(
            text="Add Task",
            size_hint_y=None,
            height=dp(48)
        )
        add_button.bind(on_press=self.add_task)
        root.add_widget(add_button)

        self.task_list = GridLayout(
            cols=1,
            spacing=dp(5),
            size_hint_y=None
        )
        self.task_list.bind(
            minimum_height=self.task_list.setter("height")
        )

        from kivy.uix.scrollview import ScrollView
        scroll = ScrollView()
        scroll.add_widget(self.task_list)
        root.add_widget(scroll)

        buttons = GridLayout(
            cols=2,
            spacing=dp(6),
            size_hint_y=None,
            height=dp(108)
        )

        complete_button = Button(text="Complete Task")
        complete_button.bind(on_press=self.complete_task)
        buttons.add_widget(complete_button)

        delete_button = Button(text="Delete Task")
        delete_button.bind(on_press=self.delete_task)
        buttons.add_widget(delete_button)

        refresh_button = Button(text="Refresh")
        refresh_button.bind(on_press=self.refresh_tasks)
        buttons.add_widget(refresh_button)

        notify_button = Button(text="Send Notification")
        notify_button.bind(on_press=self.send_test_notification)
        buttons.add_widget(notify_button)

        root.add_widget(buttons)

        alarm_button = Button(
            text="Alarm Time: " + self.alarm_time,
            size_hint_y=None,
            height=dp(48)
        )
        alarm_button.bind(on_press=self.set_alarm)
        self.alarm_button = alarm_button
        root.add_widget(alarm_button)

        self.refresh_tasks()
        Clock.schedule_interval(self.check_alarm, 10)

        return root

    def load_data(self):
        try:
            if os.path.exists(self.file_path):
                with open(self.file_path, "r") as f:
                    saved = json.load(f)
                self.data = saved.get("tasks", self.data)
                self.alarm_time = saved.get(
                    "alarm_time", "16:10"
                )
        except Exception:
            pass

        for day in DAYS:
            if day not in self.data:
                self.data[day] = []

    def save_data(self):
        try:
            with open(self.file_path, "w") as f:
                json.dump({
                    "tasks": self.data,
                    "alarm_time": self.alarm_time
                }, f, indent=2)
        except Exception as e:
            self.show_message("Save Error", str(e))

    def current_tasks(self):
        return self.data[self.day_spinner.text]

    def refresh_tasks(self, *args):
        if not hasattr(self, "task_list"):
            return

        self.task_list.clear_widgets()

        for index, task in enumerate(self.current_tasks()):
            status = "[DONE]" if task["done"] else "[TODO]"
            color = (0.2, 0.6, 0.2, 1) if task["done"] else (0.2, 0.2, 0.2, 1)

            label = Label(
                text=f"{status}  {task['name']}",
                color=color,
                size_hint_y=None,
                height=dp(42),
                halign="left",
                valign="middle"
            )
            label.bind(size=lambda obj, size: setattr(
                obj, "text_size", size
            ))
            self.task_list.add_widget(label)

        if not self.current_tasks():
            self.task_list.add_widget(Label(
                text="No homework for this day.",
                size_hint_y=None,
                height=dp(45)
            ))

    def add_task(self, *args):
        name = self.task_input.text.strip()
        if not name:
            self.show_message(
                "Missing Task", "Please enter a task first."
            )
            return

        self.current_tasks().append({
            "name": name,
            "done": False
        })
        self.task_input.text = ""
        self.save_data()
        self.refresh_tasks()

    def choose_task(self, title, callback):
        tasks = self.current_tasks()

        if not tasks:
            self.show_message(
                "No Tasks", "There are no tasks for this day."
            )
            return

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(6),
            padding=dp(8)
        )

        popup = Popup(
            title=title,
            content=layout,
            size_hint=(0.9, 0.8)
        )

        for index, task in enumerate(tasks):
            button = Button(
                text=task["name"],
                size_hint_y=None,
                height=dp(45)
            )
            button.bind(
                on_press=lambda btn, i=index: (
                    callback(i), popup.dismiss()
                )
            )
            layout.add_widget(button)

        close_button = Button(
            text="Close",
            size_hint_y=None,
            height=dp(45)
        )
        close_button.bind(on_press=popup.dismiss)
        layout.add_widget(close_button)

        popup.open()

    def complete_task(self, *args):
        def finish(index):
            self.current_tasks()[index]["done"] = True
            self.save_data()
            self.refresh_tasks()

        self.choose_task("Select Completed Task", finish)

    def delete_task(self, *args):
        def remove(index):
            del self.current_tasks()[index]
            self.save_data()
            self.refresh_tasks()

        self.choose_task("Select Task to Delete", remove)

    def set_alarm(self, *args):
        layout = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )

        time_input = TextInput(
            text=self.alarm_time,
            hint_text="HH:MM",
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )
        layout.add_widget(Label(
            text="Enter time in 24-hour format (HH:MM)"
        ))
        layout.add_widget(time_input)

        popup = Popup(
            title="Set Alarm Time",
            content=layout,
            size_hint=(0.85, 0.4)
        )

        save_button = Button(
            text="Save",
            size_hint_y=None,
            height=dp(45)
        )

        def save_time(*args):
            value = time_input.text.strip()
            try:
                datetime.strptime(value, "%H:%M")
                self.alarm_time = value
                self.alarm_button.text = "Alarm Time: " + value
                self.save_data()
                popup.dismiss()
                self.show_message(
                    "Saved", "Alarm time updated."
                )
            except ValueError:
                self.show_message(
                    "Invalid Time", "Use a time like 16:10."
                )

        save_button.bind(on_press=save_time)
        layout.add_widget(save_button)
        popup.open()

    def show_message(self, title, message):
        Popup(
            title=title,
            content=Label(text=message),
            size_hint=(0.85, 0.35)
        ).open()

    def send_test_notification(self, *args):
        self.send_notification(
            "Homework Reminder",
            "Check your homework for today!"
        )

    def send_notification(self, title, message):
        try:
            from jnius import autoclass

            PythonActivity = autoclass(
                "org.kivy.android.PythonActivity"
            )
            Context = autoclass("android.content.Context")
            NotificationChannel = autoclass(
                "android.app.NotificationChannel"
            )
            NotificationManager = autoclass(
                "android.app.NotificationManager"
            )
            NotificationBuilder = autoclass(
                "android.app.Notification$Builder"
            )
            BuildVersion = autoclass("android.os.Build$VERSION")

            activity = PythonActivity.mActivity
            manager = activity.getSystemService(
                Context.NOTIFICATION_SERVICE
            )

            channel_id = "homework_reminders"

            if BuildVersion.SDK_INT >= 26:
                channel = NotificationChannel(
                    channel_id,
                    "Homework Reminders",
                    NotificationManager.IMPORTANCE_DEFAULT
                )
                manager.createNotificationChannel(channel)
                builder = NotificationBuilder(
                    activity, channel_id
                )
            else:
                builder = NotificationBuilder(activity)

            builder.setContentTitle(title)
            builder.setContentText(message)
            builder.setSmallIcon(
                activity.getApplicationInfo().icon
            )
            builder.setAutoCancel(True)

            manager.notify(1001, builder.build())

        except Exception as e:
            self.show_message(
                "Notification Error", str(e)
            )

    def check_alarm(self, dt):
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        today_key = now.strftime("%Y-%m-%d")

        if current_time == self.alarm_time:
            if self.last_alarm != today_key:
                self.last_alarm = today_key
                self.send_notification(
                    "Homework Reminder",
                    "Don't forget your homework!"
                )


if __name__ == "__main__":
    HomeworkApp().run()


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
