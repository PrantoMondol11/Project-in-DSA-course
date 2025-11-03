import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
from routine_generator import RoutineGenerator
import os

class RoutineGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Class Routine Generator")
        self.root.geometry("1200x800")
        
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.basic_tab = ttk.Frame(self.notebook)
        self.courses_tab = ttk.Frame(self.notebook)
        self.teachers_tab = ttk.Frame(self.notebook)
        
        self.notebook.add(self.basic_tab, text="Basic Settings")
        self.notebook.add(self.courses_tab, text="Courses")
        self.notebook.add(self.teachers_tab, text="Teachers")
        
        self.time_slots = []
        self.days = []
        self.break_time = ""
        self.courses_by_year = {}
        self.teacher_rankings = {}
        self.teacher_preferences = {}
        
        self.create_basic_tab()
        self.create_courses_tab()
        self.create_teachers_tab()
        self.create_buttons()

    def create_basic_tab(self):
        time_frame = ttk.LabelFrame(self.basic_tab, text="Time Slots", padding=10)
        time_frame.pack(fill='x', padx=10, pady=5)
        
        self.time_slots_list = tk.Listbox(time_frame, height=5)
        self.time_slots_list.pack(side='left', fill='both', expand=True)
        
        time_buttons = ttk.Frame(time_frame)
        time_buttons.pack(side='right', padx=5)
        
        self.time_entry = ttk.Entry(time_buttons, width=15)
        self.time_entry.pack(pady=5)
        
        ttk.Button(time_buttons, text="Add", command=self.add_time_slot).pack(pady=2)
        ttk.Button(time_buttons, text="Remove", command=self.remove_time_slot).pack(pady=2)
        
        days_frame = ttk.LabelFrame(self.basic_tab, text="Days", padding=10)
        days_frame.pack(fill='x', padx=10, pady=5)
        
        self.days_list = tk.Listbox(days_frame, height=5)
        self.days_list.pack(side='left', fill='both', expand=True)
        
        days_buttons = ttk.Frame(days_frame)
        days_buttons.pack(side='right', padx=5)
        
        self.day_entry = ttk.Entry(days_buttons, width=15)
        self.day_entry.pack(pady=5)
        
        ttk.Button(days_buttons, text="Add", command=self.add_day).pack(pady=2)
        ttk.Button(days_buttons, text="Remove", command=self.remove_day).pack(pady=2)
        
        break_frame = ttk.LabelFrame(self.basic_tab, text="Break Time", padding=10)
        break_frame.pack(fill='x', padx=10, pady=5)
        
        self.break_time_var = tk.StringVar()
        ttk.Entry(break_frame, textvariable=self.break_time_var, width=15).pack(pady=5)

    def create_courses_tab(self):
        years_frame = ttk.LabelFrame(self.courses_tab, text="Years", padding=10)
        years_frame.pack(fill='x', padx=10, pady=5)
        
        self.years_list = tk.Listbox(years_frame, height=3)
        self.years_list.pack(side='left', fill='both', expand=True)
        self.years_list.bind('<<ListboxSelect>>', self.update_courses_display)
        
        years_buttons = ttk.Frame(years_frame)
        years_buttons.pack(side='right', padx=5)
        
        self.year_entry = ttk.Entry(years_buttons, width=15)
        self.year_entry.pack(pady=5)
        
        ttk.Button(years_buttons, text="Add", command=self.add_year).pack(pady=2)
        ttk.Button(years_buttons, text="Remove", command=self.remove_year).pack(pady=2)
        
        courses_frame = ttk.LabelFrame(self.courses_tab, text="Courses", padding=10)
        courses_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        columns = ('code', 'credit', 'teacher')
        self.courses_tree = ttk.Treeview(courses_frame, columns=columns, show='headings')
        self.courses_tree.heading('code', text='Course Code')
        self.courses_tree.heading('credit', text='Credit Hours')
        self.courses_tree.heading('teacher', text='Teacher')
        self.courses_tree.pack(fill='both', expand=True)
        
        course_entry_frame = ttk.Frame(courses_frame)
        course_entry_frame.pack(fill='x', pady=5)
        
        ttk.Label(course_entry_frame, text="Course Code:").pack(side='left', padx=5)
        self.course_code_entry = ttk.Entry(course_entry_frame, width=10)
        self.course_code_entry.pack(side='left', padx=5)
        
        ttk.Label(course_entry_frame, text="Credit Hours:").pack(side='left', padx=5)
        self.credit_hours_entry = ttk.Entry(course_entry_frame, width=5)
        self.credit_hours_entry.pack(side='left', padx=5)
        
        ttk.Label(course_entry_frame, text="Teacher:").pack(side='left', padx=5)
        self.teacher_entry = ttk.Entry(course_entry_frame, width=15)
        self.teacher_entry.pack(side='left', padx=5)
        
        ttk.Button(course_entry_frame, text="Add Course", command=self.add_course).pack(side='left', padx=5)
        ttk.Button(course_entry_frame, text="Remove Course", command=self.remove_course).pack(side='left', padx=5)

    def update_courses_display(self, event=None):
        self.courses_tree.delete(*self.courses_tree.get_children())
        selection = self.years_list.curselection()
        if not selection:
            return
        year = self.years_list.get(selection[0])
        if not year or year not in self.courses_by_year:
            return
        for code, (credit, teacher) in self.courses_by_year[year].items():
            self.courses_tree.insert('', 'end', values=(code, credit, teacher))

    def create_teachers_tab(self):
        rankings_frame = ttk.LabelFrame(self.teachers_tab, text="Teacher Rankings", padding=10)
        rankings_frame.pack(fill='x', padx=10, pady=5)
        
        columns = ('teacher', 'ranking')
        self.rankings_tree = ttk.Treeview(rankings_frame, columns=columns, show='headings')
        self.rankings_tree.heading('teacher', text='Teacher')
        self.rankings_tree.heading('ranking', text='Ranking')
        self.rankings_tree.pack(fill='both', expand=True)
        
        ranking_entry_frame = ttk.Frame(rankings_frame)
        ranking_entry_frame.pack(fill='x', pady=5)
        
        ttk.Label(ranking_entry_frame, text="Teacher:").pack(side='left', padx=5)
        self.ranking_teacher_entry = ttk.Entry(ranking_entry_frame, width=15)
        self.ranking_teacher_entry.pack(side='left', padx=5)
        
        ttk.Label(ranking_entry_frame, text="Ranking:").pack(side='left', padx=5)
        self.ranking_entry = ttk.Entry(ranking_entry_frame, width=5)
        self.ranking_entry.pack(side='left', padx=5)
        
        ttk.Button(ranking_entry_frame, text="Add Ranking", command=self.add_ranking).pack(side='left', padx=5)
        ttk.Button(ranking_entry_frame, text="Remove Ranking", command=self.remove_ranking).pack(side='left', padx=5)
        
        preferences_frame = ttk.LabelFrame(self.teachers_tab, text="Teacher Preferences", padding=10)
        preferences_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        columns = ('teacher', 'day', 'time')
        self.preferences_tree = ttk.Treeview(preferences_frame, columns=columns, show='headings')
        self.preferences_tree.heading('teacher', text='Teacher')
        self.preferences_tree.heading('day', text='Day')
        self.preferences_tree.heading('time', text='Time Slot')
        self.preferences_tree.pack(fill='both', expand=True)
        
        preference_entry_frame = ttk.Frame(preferences_frame)
        preference_entry_frame.pack(fill='x', pady=5)
        
        ttk.Label(preference_entry_frame, text="Teacher:").pack(side='left', padx=5)
        self.preference_teacher_entry = ttk.Entry(preference_entry_frame, width=15)
        self.preference_teacher_entry.pack(side='left', padx=5)
        
        ttk.Label(preference_entry_frame, text="Day:").pack(side='left', padx=5)
        self.preference_day_entry = ttk.Entry(preference_entry_frame, width=10)
        self.preference_day_entry.pack(side='left', padx=5)
        
        ttk.Label(preference_entry_frame, text="Time:").pack(side='left', padx=5)
        self.preference_time_entry = ttk.Entry(preference_entry_frame, width=15)
        self.preference_time_entry.pack(side='left', padx=5)
        
        ttk.Button(preference_entry_frame, text="Add Preference", command=self.add_preference).pack(side='left', padx=5)
        ttk.Button(preference_entry_frame, text="Remove Preference", command=self.remove_preference).pack(side='left', padx=5)

    def create_buttons(self):
        button_frame = ttk.Frame(self.root)
        button_frame.pack(fill='x', padx=10, pady=10)
        
        ttk.Button(button_frame, text="Generate Routine", command=self.generate_routine).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Save Data", command=self.save_data).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Load Data", command=self.load_data).pack(side='left', padx=5)

    def add_time_slot(self):
        time = self.time_entry.get()
        if time and time not in self.time_slots:
            self.time_slots.append(time)
            self.time_slots_list.insert(tk.END, time)
            self.time_entry.delete(0, tk.END)

    def remove_time_slot(self):
        selection = self.time_slots_list.curselection()
        if selection:
            index = selection[0]
            self.time_slots.pop(index)
            self.time_slots_list.delete(index)

    def add_day(self):
        day = self.day_entry.get()
        if day and day not in self.days:
            self.days.append(day)
            self.days_list.insert(tk.END, day)
            self.day_entry.delete(0, tk.END)

    def remove_day(self):
        selection = self.days_list.curselection()
        if selection:
            index = selection[0]
            self.days.pop(index)
            self.days_list.delete(index)

    def add_year(self):
        year = self.year_entry.get()
        if year and year not in self.courses_by_year:
            self.courses_by_year[year] = {}
            self.years_list.insert(tk.END, year)
            self.year_entry.delete(0, tk.END)
            messagebox.showinfo("Success", f"Year {year} added successfully")

    def remove_year(self):
        selection = self.years_list.curselection()
        if selection:
            index = selection[0]
            year = self.years_list.get(index)
            del self.courses_by_year[year]
            self.years_list.delete(index)

    def add_course(self):
        code = self.course_code_entry.get()
        credit = self.credit_hours_entry.get()
        teacher = self.teacher_entry.get()
        if not code or not credit or not teacher:
            messagebox.showerror("Error", "Please fill in all course details")
            return
        try:
            credit = int(credit)
        except ValueError:
            messagebox.showerror("Error", "Credit hours must be a number")
            return
        selection = self.years_list.curselection()
        if not selection:
            messagebox.showerror("Error", "Please select a year first")
            return
        year = self.years_list.get(selection[0])
        self.courses_by_year[year][code] = (credit, teacher)
        self.courses_tree.insert('', 'end', values=(code, credit, teacher))
        self.course_code_entry.delete(0, tk.END)
        self.credit_hours_entry.delete(0, tk.END)
        self.teacher_entry.delete(0, tk.END)

    def remove_course(self):
        selection = self.courses_tree.selection()
        if not selection:
            return
        item = selection[0]
        values = self.courses_tree.item(item)['values']
        year_selection = self.years_list.curselection()
        if not year_selection:
            return
        year = self.years_list.get(year_selection[0])
        del self.courses_by_year[year][values[0]]
        self.courses_tree.delete(item)

    def add_ranking(self):
        teacher = self.ranking_teacher_entry.get()
        ranking = self.ranking_entry.get()
        if teacher and ranking:
            try:
                ranking = int(ranking)
                self.teacher_rankings[teacher] = ranking
                self.rankings_tree.insert('', 'end', values=(teacher, ranking))
                self.ranking_teacher_entry.delete(0, tk.END)
                self.ranking_entry.delete(0, tk.END)
            except ValueError:
                messagebox.showerror("Error", "Ranking must be a number")

    def remove_ranking(self):
        selection = self.rankings_tree.selection()
        if selection:
            item = selection[0]
            values = self.rankings_tree.item(item)['values']
            del self.teacher_rankings[values[0]]
            self.rankings_tree.delete(item)

    def add_preference(self):
        teacher = self.preference_teacher_entry.get()
        day = self.preference_day_entry.get()
        time = self.preference_time_entry.get()
        if teacher and day and time:
            if teacher not in self.teacher_preferences:
                self.teacher_preferences[teacher] = []
            self.teacher_preferences[teacher].append((day, time))
            self.preferences_tree.insert('', 'end', values=(teacher, day, time))
            self.preference_teacher_entry.delete(0, tk.END)
            self.preference_day_entry.delete(0, tk.END)
            self.preference_time_entry.delete(0, tk.END)

    def remove_preference(self):
        selection = self.preferences_tree.selection()
        if selection:
            item = selection[0]
            values = self.preferences_tree.item(item)['values']
            teacher, day, time = values
            self.teacher_preferences[teacher].remove((day, time))
            if not self.teacher_preferences[teacher]:
                del self.teacher_preferences[teacher]
            self.preferences_tree.delete(item)

    def generate_routine(self):
        if not self.time_slots or not self.days or not self.break_time_var.get() or not self.courses_by_year or not self.teacher_rankings:
            messagebox.showerror("Error", "Please fill in all required fields")
            return
        data = {
            "TIME_SLOTS": self.time_slots,
            "DAYS": self.days,
            "BREAK_TIME": self.break_time_var.get(),
            "COURSES_BY_YEAR": self.courses_by_year,
            "TEACHER_RANKINGS": self.teacher_rankings,
            "TEACHER_PREFERENCES": self.teacher_preferences
        }
        with open("sample_data.py", "w") as f:
            f.write("# Auto-generated data for routine\n\n")
            for key, value in data.items():
                f.write(f"{key} = {repr(value)}\n\n")
        for year in self.courses_by_year.keys():
            generator = RoutineGenerator(year)
            if generator.generate_routine():
                generator.save_routine_to_file()
                generator.save_routine_to_pdf(f"{year.lower().replace(' ', '_')}_routine.pdf")
            else:
                messagebox.showerror("Error", f"Could not generate a valid routine for {year}")
        complete_generator = RoutineGenerator()
        if complete_generator.generate_routine():
            complete_generator.save_routine_to_file()
            complete_generator.save_routine_to_pdf("complete_routine.pdf")
        else:
            messagebox.showerror("Error", "Could not generate a valid complete routine")
        messagebox.showinfo("Success", "Routines generated successfully!")

    def save_data(self):
        data = {
            "time_slots": self.time_slots,
            "days": self.days,
            "break_time": self.break_time_var.get(),
            "courses_by_year": self.courses_by_year,
            "teacher_rankings": self.teacher_rankings,
            "teacher_preferences": self.teacher_preferences
        }
        filename = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if filename:
            with open(filename, "w") as f:
                json.dump(data, f, indent=4)

    def load_data(self):
        filename = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if filename:
            try:
                # Verify JSON file exists and can be read
                if not os.path.exists(filename):
                    messagebox.showerror("Error", f"File not found: {filename}")
                    return
                
                # Read JSON data
                with open(filename, "r") as f:
                    data = json.load(f)
                
                # Get the current directory
                current_dir = os.path.dirname(os.path.abspath(__file__))
                sample_data_path = os.path.join(current_dir, "sample_data.py")
                
                # Verify we can write to the file
                try:
                    with open(sample_data_path, "w") as f:
                        f.write("# Sample data for the Automatic Class Routine Generator\n\n")
                        
                        # Time slots
                        f.write("# Available time slots (24-hour format)\n")
                        f.write("TIME_SLOTS = [\n")
                        for slot in data['TIME_SLOTS']:
                            f.write(f"    \"{slot}\",\n")
                        f.write("]\n\n")
                        
                        # Days
                        f.write("# Available days (starting from Sunday)\n")
                        f.write("DAYS = [\n")
                        for day in data['DAYS']:
                            f.write(f"    \"{day}\",\n")
                        f.write("]\n\n")
                        
                        # Break time
                        f.write("# Break time (1-2 PM)\n")
                        f.write(f"BREAK_TIME = \"{data['BREAK_TIME']}\"\n\n")
                        
                        # Courses by year
                        f.write("# Course information by year\n")
                        f.write("# Format: {year: {course_code: (credit_hours, teacher_name)}}\n")
                        f.write("COURSES_BY_YEAR = {\n")
                        for year, courses in data['COURSES_BY_YEAR'].items():
                            f.write(f"    \"{year}\": {{\n")
                            for code, (credit, teacher) in courses.items():
                                f.write(f"        \"{code}\": [{credit}, \"{teacher}\"],\n")
                            f.write("    },\n")
                        f.write("}\n\n")
                        
                        # Teacher rankings
                        f.write("# Teacher rankings (lower number = higher priority)\n")
                        f.write("TEACHER_RANKINGS = {\n")
                        for teacher, ranking in data['TEACHER_RANKINGS'].items():
                            f.write(f"    \"{teacher}\": {ranking},\n")
                        f.write("}\n\n")
                        
                        # Teacher preferences
                        f.write("# Teacher preferences\n")
                        f.write("# Format: {teacher_name: [(day, time_slot), ...]}\n")
                        f.write("TEACHER_PREFERENCES = {\n")
                        for teacher, preferences in data['TEACHER_PREFERENCES'].items():
                            f.write(f"    \"{teacher}\": [\n")
                            for day, time in preferences:
                                f.write(f"        [\"{day}\", \"{time}\"],\n")
                            f.write("    ],\n")
                        f.write("}\n")
                    
                    # Verify the file was written successfully
                    if os.path.exists(sample_data_path):
                        with open(sample_data_path, "r") as f:
                            content = f.read()
                            if not content:
                                raise Exception("File was created but is empty")
                    else:
                        raise Exception("File was not created")
                
                except PermissionError:
                    messagebox.showerror("Error", f"Permission denied: Cannot write to {sample_data_path}")
                    return
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to write to sample_data.py: {str(e)}")
                    return
                
                # Update GUI
                self.time_slots_list.delete(0, tk.END)
                self.days_list.delete(0, tk.END)
                self.years_list.delete(0, tk.END)
                self.courses_tree.delete(*self.courses_tree.get_children())
                self.rankings_tree.delete(*self.rankings_tree.get_children())
                self.preferences_tree.delete(*self.preferences_tree.get_children())
                
                self.time_slots = data["TIME_SLOTS"]
                self.days = data["DAYS"]
                self.break_time_var.set(data["BREAK_TIME"])
                self.courses_by_year = data["COURSES_BY_YEAR"]
                self.teacher_rankings = data["TEACHER_RANKINGS"]
                self.teacher_preferences = data["TEACHER_PREFERENCES"]
                
                for time in self.time_slots:
                    self.time_slots_list.insert(tk.END, time)
                for day in self.days:
                    self.days_list.insert(tk.END, day)
                for year in self.courses_by_year.keys():
                    self.years_list.insert(tk.END, year)
                for teacher, ranking in self.teacher_rankings.items():
                    self.rankings_tree.insert('', 'end', values=(teacher, ranking))
                for teacher, preferences in self.teacher_preferences.items():
                    for day, time in preferences:
                        self.preferences_tree.insert('', 'end', values=(teacher, day, time))
                
                if self.years_list.size() > 0:
                    self.years_list.selection_set(0)
                    self.update_courses_display()
                
                messagebox.showinfo("Success", f"Data loaded successfully into {sample_data_path} and GUI!")
            
            except json.JSONDecodeError:
                messagebox.showerror("Error", "Invalid JSON file format")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load data: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = RoutineGUI(root)
    root.mainloop() 