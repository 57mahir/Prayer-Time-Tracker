# created by Mahir

import tkinter as tk # import the main gui library
from tkinter import ttk, messagebox # import styled widgets and error popups
import requests # import library to fetch api data
import datetime # import library for clock and countdown math
import ctypes # import library to force windows dark mode title bar

BG_COLOR = "#1e1e1e"       
FRAME_BG = "#2d2d30"       
TEXT_COLOR = "#ffffff"     
SUBTEXT_COLOR = "#aaaaaa"  
ACCENT_COLOR = "#ff9800"   
COUNTDOWN_COLOR = "#ffb74d" 

MAIN_FONT = "Segoe UI"
SECONDARY_FONT = "Helvetica"

LOCATION_DATA = {
    "United Kingdom": ["London", "Leicester", "Birmingham", "Manchester", "Glasgow"],
    "United States": ["New York", "Chicago", "Los Angeles", "Houston", "Dearborn"],
    "Canada": ["Toronto", "Montreal", "Vancouver", "Calgary"],
    "Australia": ["Sydney", "Melbourne", "Brisbane", "Perth"],
    "United Arab Emirates": ["Dubai", "Abu Dhabi", "Sharjah"]
}

SCHOOL_DATA = {
    "Standard (Shafi, Maliki, Hanbali)": 0,
    "Hanafi": 1
}

prayer_datetimes = {}
time_labels = {} 

def update_cities(event):
    # force the city box to go blank when a new country is selected
    selected_country = country_var.get()
    cities = LOCATION_DATA.get(selected_country, [])
    
    city_dropdown['values'] = cities
    city_dropdown.set('')

def get_prayer_times():
    global prayer_datetimes
    country = country_var.get()
    city = city_var.get()
    school_name = school_var.get() 

    if not country or not city or not school_name:
        messagebox.showwarning("Input Error", "Please select a Country, City, and Madhab.")
        return

    school_code = SCHOOL_DATA[school_name]

    # fetch data from the aladhan api using the selected variables
    url = f"https://api.aladhan.com/v1/timingsByCity?city={city}&country={country}&school={school_code}"

    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        timings = data['data']['timings']
        
        now = datetime.datetime.now()
        prayer_list = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
        
        # loop through the prayers to update labels and create datetime objects for the countdown
        for prayer in prayer_list:
            time_labels[prayer].config(text=timings[prayer])
            hour, minute = map(int, timings[prayer].split(':'))
            prayer_datetimes[prayer] = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
        update_countdown()
        
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Network Error", f"Failed to connect to the API.\n{e}")

def update_countdown():
    # calculate the time remaining until the next prayer
    if not prayer_datetimes:
        return
        
    now = datetime.datetime.now()
    next_prayer = None
    time_diff = None
    
    for prayer in ["Fajr", "Zuhr", "Asr", "Maghrib", "Isha"]:
        if now < prayer_datetimes[prayer]:
            next_prayer = prayer
            time_diff = prayer_datetimes[prayer] - now
            break
            
    # if all prayers have passed today, target fajr for tomorrow morning
    if not next_prayer:
        next_prayer = "Fajr"
        tomorrow_fajr = prayer_datetimes["Fajr"] + datetime.timedelta(days=1)
        time_diff = tomorrow_fajr - now
        
    total_seconds = int(time_diff.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    countdown_label.config(text=f"Next: {next_prayer} in {hours:02d}:{minutes:02d}:{seconds:02d}")
    countdown_label.after(1000, update_countdown) # run loop again in 1 second

def update_clock():
    # update the live clock in the top right corner
    now = datetime.datetime.now()
    current_time_str = now.strftime("%A, %b %d, %Y\n%I:%M:%S %p")
    datetime_label.config(text=current_time_str)
    datetime_label.after(1000, update_clock)

root = tk.Tk()
root.title("Prayer Time Tracker")
root.geometry("350x600") 
root.configure(bg=BG_COLOR, padx=20, pady=20)

# force windows title bar to dark mode
try:
    root.update()
    DWMWA_USE_IMMERSIVE_DARK_MODE = 20
    set_window_attribute = ctypes.windll.dwmapi.DwmSetWindowAttribute
    get_parent = ctypes.windll.user32.GetParent
    hwnd = get_parent(root.winfo_id())
    rendering_policy = ctypes.c_int(2)
    set_window_attribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(rendering_policy), ctypes.sizeof(rendering_policy))
except Exception:
    pass 

# style comboboxes for dark mode
style = ttk.Style()
style.theme_use('clam')

style.configure('TCombobox', 
                fieldbackground=FRAME_BG, 
                background=FRAME_BG, 
                foreground=TEXT_COLOR,
                arrowcolor=TEXT_COLOR)

style.map('TCombobox', 
          fieldbackground=[('readonly', FRAME_BG)], 
          background=[('readonly', FRAME_BG)],
          foreground=[('readonly', TEXT_COLOR)],
          selectbackground=[('readonly', ACCENT_COLOR)], 
          selectforeground=[('readonly', 'black')])

root.option_add('*TCombobox*Listbox.background', FRAME_BG)
root.option_add('*TCombobox*Listbox.foreground', TEXT_COLOR)
root.option_add('*TCombobox*Listbox.selectBackground', ACCENT_COLOR)
root.option_add('*TCombobox*Listbox.selectForeground', 'black')

top_frame = tk.Frame(root, bg=BG_COLOR)
top_frame.pack(fill="x", pady=(0, 10))

creator_label = tk.Label(top_frame, text="Created by Mahir", font=(SECONDARY_FONT, 9, "italic"), bg=BG_COLOR, fg=SUBTEXT_COLOR)
creator_label.pack(side="left", anchor="nw")

datetime_label = tk.Label(top_frame, text="", font=(SECONDARY_FONT, 9), bg=BG_COLOR, fg=SUBTEXT_COLOR, justify="right")
datetime_label.pack(side="right", anchor="ne")

title_label = tk.Label(root, text="Today's Salah Times", font=(MAIN_FONT, 16, "bold"), bg=BG_COLOR, fg=TEXT_COLOR)
title_label.pack(pady=(0, 10))

countdown_label = tk.Label(root, text="Select location & Madhab", font=(MAIN_FONT, 12, "bold"), bg=BG_COLOR, fg=COUNTDOWN_COLOR)
countdown_label.pack(pady=(0, 15))

tk.Label(root, text="Select Country", font=(MAIN_FONT, 10), bg=BG_COLOR, fg=TEXT_COLOR).pack(anchor="center")
country_var = tk.StringVar()
country_dropdown = ttk.Combobox(root, textvariable=country_var, values=list(LOCATION_DATA.keys()), state="readonly", font=(MAIN_FONT, 10))
country_dropdown.pack(fill="x", pady=(0, 10))
country_dropdown.bind("<<ComboboxSelected>>", update_cities)

tk.Label(root, text="Select City", font=(MAIN_FONT, 10), bg=BG_COLOR, fg=TEXT_COLOR).pack(anchor="center")
city_var = tk.StringVar()
city_dropdown = ttk.Combobox(root, textvariable=city_var, state="readonly", font=(MAIN_FONT, 10))
city_dropdown.pack(fill="x", pady=(0, 10))

tk.Label(root, text="Madhab", font=(MAIN_FONT, 10), bg=BG_COLOR, fg=TEXT_COLOR).pack(anchor="center")
school_var = tk.StringVar()
school_dropdown = ttk.Combobox(root, textvariable=school_var, values=list(SCHOOL_DATA.keys()), state="readonly", font=(MAIN_FONT, 10))
school_dropdown.pack(fill="x", pady=(0, 20))

go_button = tk.Button(root, text="Get Prayer Times", command=get_prayer_times, 
                      bg=ACCENT_COLOR, fg="black", activebackground="#e68a00", 
                      font=(MAIN_FONT, 10, "bold"), relief="flat")
go_button.pack(pady=(0, 20), fill="x", ipady=5)

results_frame = tk.Frame(root, bg=FRAME_BG, bd=0, relief="flat")
results_frame.pack(fill="both", expand=True, ipadx=10, ipady=10)

inner_center_frame = tk.Frame(results_frame, bg=FRAME_BG)
inner_center_frame.pack(expand=True) 

font_style = (MAIN_FONT, 12)
prayer_names = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]

for i, prayer in enumerate(prayer_names):
    name_label = tk.Label(inner_center_frame, text=prayer, font=font_style, bg=FRAME_BG, fg=TEXT_COLOR, width=8, anchor="e")
    name_label.grid(row=i, column=0, pady=3)

    colon_label = tk.Label(inner_center_frame, text=":", font=font_style, bg=FRAME_BG, fg=TEXT_COLOR)
    colon_label.grid(row=i, column=1, pady=3, padx=5)

    time_label = tk.Label(inner_center_frame, text="--:--", font=font_style, bg=FRAME_BG, fg=TEXT_COLOR, width=8, anchor="w")
    time_label.grid(row=i, column=2, pady=3)
    
    time_labels[prayer] = time_label

update_clock()
root.mainloop()