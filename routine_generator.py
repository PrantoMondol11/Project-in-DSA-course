from typing import Dict, List, Tuple, Set
from collections import defaultdict
from sample_data import (
    TIME_SLOTS,
    DAYS,
    COURSES_BY_YEAR,
    TEACHER_RANKINGS,
    TEACHER_PREFERENCES,
    BREAK_TIME
)
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

class RoutineGenerator:
    def __init__(self, year=None):
        # Main schedule storage: {day: {time_slot: (course, teacher)}}
        self.schedule = defaultdict(dict)
        
        # Track teacher schedules to prevent conflicts
        self.teacher_schedule = defaultdict(set)  # {teacher: {(day, time_slot)}}
        
        # Track course schedules to prevent conflicts
        self.course_schedule = defaultdict(set)  # {course: {(day, time_slot)}}
        
        # Track remaining slots needed for each course
        self.remaining_slots = defaultdict(int)  # {course: remaining_slots_needed}
        
        # Year for this routine
        self.year = year
        
        # Track if we've relaxed teacher preferences
        self.relaxed_preferences = False

    def initialize_remaining_slots(self):
        """Initialize the number of slots needed for each course based on credit hours."""
        if self.year:
            # Initialize for a specific year
            for course, (credit_hours, _) in COURSES_BY_YEAR[self.year].items():
                self.remaining_slots[course] = credit_hours
        else:
            # Initialize for all years
            for year_courses in COURSES_BY_YEAR.values():
                for course, (credit_hours, _) in year_courses.items():
                    self.remaining_slots[course] = credit_hours

    def is_slot_available(self, day: str, time_slot: str, teacher: str, course: str) -> bool:
        """
        Check if a slot is available for both teacher and course.
        
        Args:
            day: Day of the week
            time_slot: Time slot (e.g., "09:00-10:00")
            teacher: Teacher name
            course: Course code
            
        Returns:
            bool: True if the slot is available, False otherwise
        """
        # Break time is not available for classes
        if time_slot == BREAK_TIME:
            return False
            
        # Check if teacher is already scheduled at this time
        if (day, time_slot) in self.teacher_schedule[teacher]:
            return False
            
        # Check if course is already scheduled at this time
        if (day, time_slot) in self.course_schedule[course]:
            return False
            
        # Check if slot is in teacher's preferences
        # If we've relaxed preferences, we'll ignore this check
        if not self.relaxed_preferences and (day, time_slot) not in TEACHER_PREFERENCES[teacher]:
            return False
            
        return True

    def assign_slot(self, day: str, time_slot: str, course: str, teacher: str):
        """
        Assign a slot to a course and teacher.
        
        Args:
            day: Day of the week
            time_slot: Time slot (e.g., "09:00-10:00")
            course: Course code
            teacher: Teacher name
        """
        # Update main schedule
        self.schedule[day][time_slot] = (course, teacher)
        
        # Update teacher schedule
        self.teacher_schedule[teacher].add((day, time_slot))
        
        # Update course schedule
        self.course_schedule[course].add((day, time_slot))
        
        # Decrease remaining slots for this course
        self.remaining_slots[course] -= 1

    def generate_routine(self) -> bool:
        """
        Generate the class routine using a greedy algorithm.
        
        Returns:
            bool: True if a valid routine was generated, False otherwise
        """
        # Initialize remaining slots for each course
        self.initialize_remaining_slots()
        
        # Sort teachers by ranking (priority)
        sorted_teachers = sorted(TEACHER_RANKINGS.items(), key=lambda x: x[1])
        
        # Try to schedule each course for each teacher
        for teacher, rank in sorted_teachers:
            # Get courses assigned to this teacher
            teacher_courses = []
            
            if self.year:
                # Get courses for a specific year
                if teacher in [t for _, t in COURSES_BY_YEAR[self.year].values()]:
                    teacher_courses = [course for course, (_, t) in COURSES_BY_YEAR[self.year].items() if t == teacher]
            else:
                # Get courses for all years
                for year_courses in COURSES_BY_YEAR.values():
                    if teacher in [t for _, t in year_courses.values()]:
                        teacher_courses.extend([course for course, (_, t) in year_courses.items() if t == teacher])
            
            for course in teacher_courses:
                # Keep scheduling until all required slots are filled
                while self.remaining_slots[course] > 0:
                    slot_assigned = False
                    
                    # Try each day and time slot
                    for day in DAYS:
                        for time_slot in TIME_SLOTS:
                            if self.is_slot_available(day, time_slot, teacher, course):
                                self.assign_slot(day, time_slot, course, teacher)
                                slot_assigned = True
                                break
                        if slot_assigned:
                            break
                    
                    # If no slot could be assigned, try relaxing preferences
                    if not slot_assigned and not self.relaxed_preferences:
                        self.relaxed_preferences = True
                        # Try again with relaxed preferences
                        for day in DAYS:
                            for time_slot in TIME_SLOTS:
                                if self.is_slot_available(day, time_slot, teacher, course):
                                    self.assign_slot(day, time_slot, course, teacher)
                                    slot_assigned = True
                                    break
                            if slot_assigned:
                                break
                    
                    # If still no slot could be assigned, routine generation failed
                    if not slot_assigned:
                        return False
        
        return True

    def print_routine(self):
        """Print the generated routine to the console."""
        title = f"{self.year.upper()} CLASS ROUTINE" if self.year else "COMPLETE CLASS ROUTINE"
        print(f"\n{title}")
        print("=" * 80)
        
        # Create a simple table with fixed column widths
        print(f"{'Day':<10} {'Time':<12} {'Course':<10} {'Teacher':<15}")
        print("-" * 80)
        
        # Print each day's schedule
        for day in DAYS:
            print(f"\n{day.upper()}")
            print("-" * 80)
            
            for time_slot in TIME_SLOTS:
                if time_slot == BREAK_TIME:
                    print(f"{'':<10} {time_slot:<12} {'BREAK':<10} {'BREAK':<15}")
                elif time_slot in self.schedule[day]:
                    course, teacher = self.schedule[day][time_slot]
                    print(f"{'':<10} {time_slot:<12} {course:<10} {teacher:<15}")
                else:
                    print(f"{'':<10} {time_slot:<12} {'FREE':<10} {'FREE':<15}")

    def save_routine_to_file(self, filename=None):
        """
        Save the generated routine to a text file.
        
        Args:
            filename: Name of the file to save the routine to
        """
        if filename is None:
            if self.year:
                filename = f"{self.year.lower().replace(' ', '_')}_routine.txt"
            else:
                filename = "complete_routine.txt"
                
        with open(filename, 'w') as f:
            title = f"{self.year.upper()} CLASS ROUTINE" if self.year else "COMPLETE CLASS ROUTINE"
            f.write(f"{title}\n")
            f.write("=" * 80 + "\n")
            
            # Write header
            f.write(f"{'Day':<10} {'Time':<12} {'Course':<10} {'Teacher':<15}\n")
            f.write("-" * 80 + "\n")
            
            # Write each day's schedule
            for day in DAYS:
                f.write(f"\n{day.upper()}\n")
                f.write("-" * 80 + "\n")
                
                for time_slot in TIME_SLOTS:
                    if time_slot == BREAK_TIME:
                        f.write(f"{'':<10} {time_slot:<12} {'BREAK':<10} {'BREAK':<15}\n")
                    elif time_slot in self.schedule[day]:
                        course, teacher = self.schedule[day][time_slot]
                        f.write(f"{'':<10} {time_slot:<12} {course:<10} {teacher:<15}\n")
                    else:
                        f.write(f"{'':<10} {time_slot:<12} {'FREE':<10} {'FREE':<15}\n")
        
        print(f"\nRoutine saved to {filename}")

    def save_routine_to_pdf(self, filename="routine.pdf"):
        """
        Save the generated routine to a PDF file in a table format similar to the provided sample.
        """
        doc = SimpleDocTemplate(filename, pagesize=landscape(letter))
        elements = []
        styles = getSampleStyleSheet()
        title = f"{self.year.upper()} CLASS ROUTINE" if self.year else "COMPLETE CLASS ROUTINE"
        elements.append(Paragraph(title, styles['Title']))
        elements.append(Spacer(1, 12))

        # Prepare data for each day
        years = list(COURSES_BY_YEAR.keys()) if not self.year else [self.year]
        for day in DAYS:
            elements.append(Paragraph(day.upper(), styles['Heading2']))
            # Table header
            data = [["Year"] + TIME_SLOTS]
            # Table rows for each year
            for y in years:
                row = [y]
                for slot in TIME_SLOTS:
                    if slot == BREAK_TIME:
                        row.append("Break")
                    else:
                        # Find the course and teacher for this year, day, and slot
                        course = ""
                        teacher = ""
                        # If this is a per-year generator, use self.schedule
                        if self.year:
                            sched = self.schedule
                        else:
                            # For complete routine, need to generate per-year schedule
                            # (simulate as if each year is generated separately)
                            gen = RoutineGenerator(y)
                            gen.generate_routine()
                            sched = gen.schedule
                        if slot in sched[day]:
                            course, teacher = sched[day][slot]
                            cell = f"{course}\n{teacher.split()[-1][0]}" if course != "FREE" else ""
                        else:
                            cell = ""
                        row.append(cell)
                data.append(row)
            # Create table
            t = Table(data, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.lightblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BACKGROUND', (0, 1), (-1, -1), colors.whitesmoke),
            ]))
            elements.append(t)
            elements.append(Spacer(1, 18))
        doc.build(elements)
        print(f"\nRoutine saved to {filename}")

def main():
    """Main function to run the routine generator."""
    # Generate routine for each year
    for year in COURSES_BY_YEAR.keys():
        print(f"\nGenerating routine for {year}...")
        generator = RoutineGenerator(year)
        if generator.generate_routine():
            generator.print_routine()
            generator.save_routine_to_file()
        else:
            print(f"Error: Could not generate a valid routine for {year} with the given constraints.")
    
    # Generate complete routine with all years
    print("\nGenerating complete routine for all years...")
    complete_generator = RoutineGenerator()
    if complete_generator.generate_routine():
        complete_generator.print_routine()
        complete_generator.save_routine_to_file()
    else:
        print("Error: Could not generate a valid complete routine with the given constraints.")

if __name__ == "__main__":
    main()
    # Example: generate PDF for all years
    complete_generator = RoutineGenerator()
    complete_generator.generate_routine()
    complete_generator.save_routine_to_pdf("complete_routine.pdf") 