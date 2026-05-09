import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
from scipy.stats import multivariate_normal
import webbrowser
import urllib.parse
import time
import pyautogui

class BioStochasticSensitiveMonitor:
    def __init__(self, root):
        self.root = root
        self.root.title("Bio-Stochastic Stress Monitor Pro (High Sensitivity)")
        self.root.geometry("1100x700")
        self.root.configure(bg="#0f172a")

        # --- UPDATE FILE PATHS HERE ---
        self.hr_path = 'C:/Users/mdtha/OneDrive/Desktop/RP Data/S1/Final/HR.csv'
        self.eda_path = 'C:/Users/mdtha/OneDrive/Desktop/RP Data/S1/Final/EDA.csv'

        self.initialize_stochastic_model()
        self.setup_ui()

    def initialize_stochastic_model(self):
        try:
            hr_raw = pd.read_csv(self.hr_path, skiprows=2, header=None).values.flatten()
            hr_raw = hr_raw - 25  

            eda_raw = pd.read_csv(self.eda_path, skiprows=2, header=None).values.flatten()
            
            min_len = min(len(hr_raw) * 4, len(eda_raw))
            hr_sync = np.repeat(hr_raw, 4)[:min_len]
            eda_sync = eda_raw[:min_len]

            self.mu_hr = np.mean(hr_sync)
            self.mu_eda = np.mean(eda_sync)

            self.std_hr = 8.0 
            self.std_eda = 0.05 

            self.mean_vector = [self.mu_hr, self.mu_eda]
            self.cov_matrix = [[self.std_hr**2, 0.1], [0.1, self.std_eda**2]]

        except Exception:
            messagebox.showwarning("File Error", "Using Manual High-Sensitivity Calibration.")
            self.mu_hr, self.mu_eda = 81.0, 0.1
            self.std_hr, self.std_eda = 8.0, 0.05
            self.mean_vector = [81.0, 0.1]
            self.cov_matrix = [[64, 0.1], [0.1, 0.0025]]

    def setup_ui(self):
        ctrl_frame = tk.Frame(self.root, bg="#1e293b", padx=40, pady=40)
        ctrl_frame.pack(side="left", fill="y")

        tk.Label(ctrl_frame, text="SENSITIVE SENSOR INPUT", font=("Segoe UI", 16, "bold"),
                 fg="#38bdf8", bg="#1e293b").pack(pady=(0, 30))

        tk.Label(ctrl_frame, text="Heart Rate (BPM):", fg="#94a3b8", bg="#1e293b").pack(anchor="w")
        self.hr_ent = tk.Entry(ctrl_frame, font=("Segoe UI", 14), bg="#0f172a",
                               fg="white", relief="flat", insertbackground="white")
        self.hr_ent.pack(fill="x", pady=(5, 20))
        self.hr_ent.insert(0, str(int(self.mu_hr)))

        tk.Label(ctrl_frame, text="EDA (Skin Conductance):", fg="#94a3b8", bg="#1e293b").pack(anchor="w")
        self.eda_ent = tk.Entry(ctrl_frame, font=("Segoe UI", 14), bg="#0f172a",
                                fg="white", relief="flat", insertbackground="white")
        self.eda_ent.pack(fill="x", pady=(5, 30))
        self.eda_ent.insert(0, str(round(self.mu_eda, 4)))

        tk.Button(ctrl_frame, text="CALCULATE STRESS", command=self.run_analysis,
                  bg="#38bdf8", fg="#0f172a", font=("Segoe UI", 11, "bold"),
                  height=2, relief="flat", cursor="hand2").pack(fill="x")

        self.score_lbl = tk.Label(ctrl_frame, text="STRESS INDEX: 0%", 
                                  font=("Segoe UI", 18, "bold"), fg="white", bg="#1e293b")
        self.score_lbl.pack(pady=(40, 5))
        
        self.state_lbl = tk.Label(ctrl_frame, text="STATE: STABLE", 
                                  font=("Segoe UI", 12, "bold"), fg="#4ade80", bg="#1e293b")
        self.state_lbl.pack()

        self.fig, self.ax = plt.subplots(figsize=(7, 6), facecolor='#0f172a')
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(side="right", fill="both", expand=True, padx=20, pady=20)
        
        self.run_analysis()

    # 🚀 WhatsApp Auto Send Function (Formatted Message)
    def send_whatsapp_alert(self, hr, eda, stress):
        try:
            phone_number = "9163xxxxxx32"  # 🔴 Replace with your number (no +)

            message = f"""🚨 *STRESS ALERT SYSTEM* 🚨

📊 *Live Health Report*

• Heart Rate  : {hr} BPM  
• EDA Level   : {eda} µS  
• Stress Index: {stress}%  

🧠 Status:
{"HIGH STRESS DETECTED ⚠️" if stress > 45 or hr > 110 else "NORMAL / STABLE ✅"}

⏱ Time: {time.strftime("%H:%M:%S")}

Please take necessary action."""

            encoded_message = urllib.parse.quote(message)

            url = f"https://web.whatsapp.com/send?phone={phone_number}&text={encoded_message}"

            webbrowser.open(url)

            # Wait for WhatsApp to load properly
            time.sleep(8)

            # Ensure window focus and send message
            pyautogui.click()
            time.sleep(1)
            pyautogui.press("enter")

        except Exception as e:
            print("WhatsApp Error:", e)

    def run_analysis(self):
        try:
            curr_hr = float(self.hr_ent.get())
            curr_eda = float(self.eda_ent.get())

            diff = np.array([curr_hr, curr_eda]) - self.mean_vector
            inv_cov = np.linalg.inv(self.cov_matrix)
            dist = np.sqrt(diff.T @ inv_cov @ diff)

            stress_percent = min(100, int(dist * 28))
            self.score_lbl.config(text=f"STRESS INDEX: {stress_percent}%")

            # 🔥 SEND WHATSAPP MESSAGE EVERY BUTTON CLICK
            self.send_whatsapp_alert(curr_hr, curr_eda, stress_percent)

            if stress_percent > 45 or curr_hr > 110:
                self.state_lbl.config(text="⚠️ ALERT: HIGH STRESS", fg="#f87171")
                dot_main_color = '#f87171'
            else:
                self.state_lbl.config(text="✅ STATE: CALM / STABLE", fg="#4ade80")
                dot_main_color = 'white'

            self.ax.clear()
            self.ax.set_facecolor('#0f172a')

            hr_range = [self.mu_hr - 30, self.mu_hr + 40]
            eda_range = [self.mu_eda - 0.2, self.mu_eda + 0.6]

            plot_hr = np.clip(curr_hr, hr_range[0], hr_range[1])
            plot_eda = np.clip(curr_eda, eda_range[0], eda_range[1])

            x = np.linspace(hr_range[0], hr_range[1], 100)
            y = np.linspace(eda_range[0], eda_range[1], 100)
            X, Y = np.meshgrid(x, y)
            pos = np.dstack((X, Y))

            rv = multivariate_normal(self.mean_vector, self.cov_matrix)
            Z = rv.pdf(pos)

            self.ax.contourf(X, Y, Z, levels=15, cmap='viridis', alpha=0.6)

            self.ax.scatter(plot_hr, plot_eda, color=dot_main_color, s=220,
                            edgecolors='#38bdf8', linewidth=3, zorder=10)

            self.ax.set_xlim(hr_range[0], hr_range[1])
            self.ax.set_ylim(eda_range[0], eda_range[1])
            self.ax.set_title("Stochastic Probability Distribution", color='white', fontsize=14)
            self.ax.set_xlabel("Heart Rate (BPM)", color='#94a3b8')
            self.ax.set_ylabel("EDA (µS)", color='#94a3b8')
            self.ax.tick_params(colors='#94a3b8')

            self.canvas.draw()

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values.")

if __name__ == "__main__":
    root = tk.Tk()
    app = BioStochasticSensitiveMonitor(root)
    root.mainloop()
    