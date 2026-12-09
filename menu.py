
import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os


class PongMenu:

    def __init__(self, root):
        self.root = root
        self.root.title("Pong - Multiplayer")
        self.root.geometry("500x450")
        self.root.resizable(False, False)
        self.root.configure(bg="#101827")

        self.create_interface()

    def create_interface(self):

        # Main title
        title = tk.Label(
            self.root,
            text="PONG ARENA",
            font=("Arial", 28, "bold"),
            fg="#60A5FA",
            bg="#101827"
        )
        title.pack(pady=(35, 5))

        subtitle = tk.Label(
            self.root,
            text="MULTIPLAYER EXPERIENCE",
            font=("Arial", 15),
            fg="white",
            bg="#101827"
        )
        subtitle.pack(pady=(0, 30))

        # Login section
        login_frame = tk.Frame(
            self.root,
            bg="#1E293B",
            padx=30,
            pady=25
        )
        login_frame.pack(padx=40, fill="x")

        tk.Label(
            login_frame,
            text="PLAYER LOGIN",
            font=("Arial", 16, "bold"),
            fg="white",
            bg="#1E293B"
        ).pack(pady=(0, 20))

        # Username
        tk.Label(
            login_frame,
            text="Username",
            fg="white",
            bg="#1E293B"
        ).pack(anchor="w")

        self.username_entry = tk.Entry(
            login_frame,
            font=("Arial", 13),
            width=35
        )
        self.username_entry.pack(pady=(5, 15))

        # Server IP
        tk.Label(
            login_frame,
            text="Server IP Address",
            fg="white",
            bg="#1E293B"
        ).pack(anchor="w")

        self.ip_entry = tk.Entry(
            login_frame,
            font=("Arial", 12),
            width=35
        )
        self.ip_entry.insert(0, "127.0.0.1")
        self.ip_entry.pack(pady=(5, 20))

        # Connect button
        self.connect_button = tk.Button(
            login_frame,
            text="CONNECT TO GAME",
            font=("Arial", 11, "bold"),
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            width=25,
            command=self.connect
        )
        self.connect_button.pack(pady=5)

        # Exit button
        exit_button = tk.Button(
            self.root,
            text="EXIT GAME",
            font=("Arial", 10),
            bg="#334155",
            fg="white",
            width=20,
            command=self.root.destroy
        )
        exit_button.pack(pady=20)

    def connect(self):

        username = self.username_entry.get().strip()
        server_ip = self.ip_entry.get().strip()

        # Validate username
        if not username:
            messagebox.showerror(
                "Login Error",
                "Please enter a username."
            )
            return

        # Validate server IP
        if not server_ip:
            messagebox.showerror(
                "Connection Error",
                "Please enter the server IP address."
            )
            return

        # Locate client.py
        project_folder = os.path.dirname(
            os.path.abspath(__file__)
        )

        client_path = os.path.join(
            project_folder,
            "client.py"
        )

        if not os.path.isfile(client_path):
            messagebox.showerror(
                "Error",
                "client.py was not found."
            )
            return

        try:

            # Launch the multiplayer client
            subprocess.Popen(
                [
                    sys.executable,
                    client_path,
                    server_ip,
                    username
                ],
                cwd=project_folder
            )

            # Close menu after launching client
            self.root.destroy()

        except OSError as error:

            messagebox.showerror(
                "Launch Error",
                str(error)
            )


if __name__ == "__main__":

    root = tk.Tk()

    app = PongMenu(root)

    root.mainloop()
