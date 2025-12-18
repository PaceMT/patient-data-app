import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
import re
from patient_db import PatientDatabase

# Set appearance mode and default color theme
ctk.set_appearance_mode("System")  # Modes: "System" (default), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (default), "green", "dark-blue"

class PatientDataApp:
    def __init__(self):
        self.app = ctk.CTk()
        self.app.title("Hospital Patient Data System")
        self.app.geometry("1000x700")
        
        # Initialize database
        self.db = PatientDatabase()
        
        # Configure grid
        self.app.grid_columnconfigure(1, weight=1)
        self.app.grid_rowconfigure(0, weight=1)
        
        # Create sidebar
        self.create_sidebar()
        
        # Create main content area
        self.create_main_content()
        
        # Load existing patients
        self.load_patients()
    
    def create_sidebar(self):
        """Create sidebar with navigation and theme options"""
        sidebar = ctk.CTkFrame(self.app, width=200, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(4, weight=1)
        
        # Logo/Title
        logo_label = ctk.CTkLabel(
            sidebar, 
            text="Patient Data System",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        # Navigation buttons
        nav_buttons = [
            ("➕ Add Patient", self.show_add_patient),
            ("👥 View Patients", self.show_view_patients),
            ("🔍 Search", self.show_search)
        ]
        
        for i, (text, command) in enumerate(nav_buttons, start=1):
            btn = ctk.CTkButton(
                sidebar, 
                text=text,
                command=command,
                height=40,
                corner_radius=8
            )
            btn.grid(row=i, column=0, padx=20, pady=10)
        
        # Theme selector
        theme_label = ctk.CTkLabel(sidebar, text="Theme:", anchor="w")
        theme_label.grid(row=5, column=0, padx=20, pady=(10, 0))
        
        theme_option = ctk.CTkOptionMenu(
            sidebar,
            values=["Light", "Dark", "System"],
            command=self.change_theme
        )
        theme_option.grid(row=6, column=0, padx=20, pady=(0, 10))
        
        # Exit button
        exit_btn = ctk.CTkButton(
            sidebar,
            text="Exit",
            command=self.on_closing,
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "#DCE4EE")
        )
        exit_btn.grid(row=7, column=0, padx=20, pady=10)
    
    def create_main_content(self):
        """Create main content frame"""
        self.main_frame = ctk.CTkFrame(self.app, corner_radius=10)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Default view (Add Patient)
        self.show_add_patient()
    
    def show_add_patient(self):
        """Show add patient form"""
        self.clear_main_frame()
        
        title = ctk.CTkLabel(
            self.main_frame,
            text="Add New Patient",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Create scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(self.main_frame, width=800, height=500)
        scroll_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=20, pady=10)
        scroll_frame.grid_columnconfigure((0, 1), weight=1)
        
        # Form fields with labels
        fields = [
            ("Patient ID:", "patient_id", True),
            ("Full Name:", "full_name", True),
            ("Age:", "age", True),
            ("Gender:", "gender", True),
            ("Date of Birth (YYYY-MM-DD):", "birth_date", True),
            ("Blood Type:", "blood_type", False),
            ("Contact Number:", "contact_number", True),
            ("Email:", "email", False),
            ("Address:", "address", False),
            ("Emergency Contact:", "emergency_contact", True),
            ("Medical History:", "medical_history", False),
            ("Current Medication:", "current_medication", False),
            ("Allergies:", "allergies", False)
        ]
        
        self.entries = {}
        
        for i, (label_text, field_name, required) in enumerate(fields):
            # Label
            label = ctk.CTkLabel(
                scroll_frame,
                text=label_text,
                font=ctk.CTkFont(size=14)
            )
            label.grid(row=i, column=0, padx=10, pady=10, sticky="w")
            
            # Entry field
            if field_name in ['medical_history', 'current_medication', 'allergies']:
                entry = ctk.CTkTextbox(scroll_frame, height=60, width=300)
            elif field_name == 'gender':
                entry = ctk.CTkOptionMenu(
                    scroll_frame,
                    values=["Male", "Female", "Other", "Prefer not to say"]
                )
            elif field_name == 'blood_type':
                entry = ctk.CTkOptionMenu(
                    scroll_frame,
                    values=["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-", "Unknown"]
                )
            else:
                entry = ctk.CTkEntry(scroll_frame, width=300)
            
            entry.grid(row=i, column=1, padx=10, pady=10, sticky="ew")
            self.entries[field_name] = entry
        
        # Generate Patient ID button
        gen_id_btn = ctk.CTkButton(
            scroll_frame,
            text="Generate Patient ID",
            command=self.generate_patient_id,
            width=150
        )
        gen_id_btn.grid(row=0, column=2, padx=10, pady=10)
        
        # Submit button
        submit_btn = ctk.CTkButton(
            self.main_frame,
            text="Submit Patient Data",
            command=self.submit_patient_data,
            height=40,
            font=ctk.CTkFont(size=16, weight="bold")
        )
        submit_btn.grid(row=2, column=0, columnspan=2, pady=20)
    
    def show_view_patients(self):
        """Show list of all patients"""
        self.clear_main_frame()
        
        title = ctk.CTkLabel(
            self.main_frame,
            text="Patient Records",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.grid(row=0, column=0, pady=(0, 20))
        
        # Search bar
        search_frame = ctk.CTkFrame(self.main_frame)
        search_frame.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        search_frame.grid_columnconfigure(1, weight=1)
        
        search_label = ctk.CTkLabel(search_frame, text="Search:")
        search_label.grid(row=0, column=0, padx=10, pady=10)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Name or Patient ID")
        self.search_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        search_btn = ctk.CTkButton(
            search_frame,
            text="Search",
            command=self.search_patients,
            width=80
        )
        search_btn.grid(row=0, column=2, padx=10, pady=10)
        
        # Treeview for displaying patients
        tree_frame = ctk.CTkFrame(self.main_frame)
        tree_frame.grid(row=2, column=0, sticky="nsew", pady=10)
        tree_frame.grid_columnconfigure(0, weight=1)
        tree_frame.grid_rowconfigure(0, weight=1)
        
        # Configure grid for main frame
        self.main_frame.grid_rowconfigure(2, weight=1)
        
        # Create Treeview with scrollbar
        tree_scroll = ctk.CTkScrollableFrame(tree_frame)
        tree_scroll.grid(row=0, column=0, sticky="nsew")
        
        # Create a Treeview using ttk (since CustomTkinter doesn't have its own)
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background="#2a2d2e", foreground="white", rowheight=25, fieldbackground="#343638")
        style.map('Treeview', background=[('selected', '#22559b')])
        
        self.tree = ttk.Treeview(tree_scroll, height=15, selectmode="browse")
        self.tree.grid(row=0, column=0, sticky="nsew")
        
        # Define columns
        columns = ("ID", "Patient ID", "Name", "Age", "Gender", "Contact", "Registration Date")
        self.tree['columns'] = columns
        self.tree['show'] = 'headings'
        
        # Format columns
        col_widths = [50, 100, 150, 50, 80, 120, 120]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center")
        
        # Load data
        self.load_patients()
    
    def show_search(self):
        """Show search interface"""
        self.show_view_patients()
    
    def clear_main_frame(self):
        """Clear all widgets from main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def generate_patient_id(self):
        """Generate a unique patient ID"""
        current_date = datetime.now().strftime("%Y%m%d")
        patients = self.db.get_all_patients()
        today_patients = [p for p in patients if p[1].startswith(current_date)]
        sequence = len(today_patients) + 1
        patient_id = f"{current_date}-{sequence:03d}"
        self.entries['patient_id'].delete(0, 'end')
        self.entries['patient_id'].insert(0, patient_id)
    
    def validate_email(self, email):
        """Simple email validation"""
        if not email:  # Empty email is allowed (not required)
            return True
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def validate_phone(self, phone):
        """Simple phone number validation"""
        pattern = r'^[\d\s\-\+\(\)]{10,15}$'
        return re.match(pattern, phone) is not None
    
    def validate_date(self, date_str):
        """Validate date format YYYY-MM-DD"""
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def submit_patient_data(self):
        """Validate and submit patient data to database"""
        # Collect data from entries
        patient_data = {}
        
        for field_name, entry in self.entries.items():
            if isinstance(entry, ctk.CTkTextbox):
                value = entry.get("1.0", "end-1c").strip()
            elif isinstance(entry, ctk.CTkOptionMenu):
                value = entry.get()
            else:
                value = entry.get().strip()
            
            patient_data[field_name] = value
        
        # Required field validation
        required_fields = ['patient_id', 'full_name', 'age', 'gender', 
                          'birth_date', 'contact_number', 'emergency_contact']
        
        missing_fields = []
        for field in required_fields:
            if not patient_data[field]:
                missing_fields.append(field.replace('_', ' ').title())
        
        if missing_fields:
            messagebox.showwarning("Missing Fields", 
                                 f"Please fill in all required fields:\n" + 
                                 "\n".join(missing_fields))
            return
        
        # Age validation
        try:
            age = int(patient_data['age'])
            if not (0 <= age <= 150):
                messagebox.showwarning("Invalid Age", "Age must be between 0 and 150")
                return
        except ValueError:
            messagebox.showwarning("Invalid Age", "Age must be a number")
            return
        
        # Date validation
        if not self.validate_date(patient_data['birth_date']):
            messagebox.showwarning("Invalid Date", 
                                 "Birth date must be in YYYY-MM-DD format")
            return
        
        # Email validation
        if patient_data['email'] and not self.validate_email(patient_data['email']):
            messagebox.showwarning("Invalid Email", 
                                 "Please enter a valid email address or leave it empty")
            return
        
        # Phone validation
        if not self.validate_phone(patient_data['contact_number']):
            messagebox.showwarning("Invalid Phone", 
                                 "Please enter a valid contact number")
            return
        
        # Submit to database
        if self.db.add_patient(patient_data):
            messagebox.showinfo("Success", "Patient data saved successfully!")
            # Clear form
            for entry in self.entries.values():
                if isinstance(entry, ctk.CTkTextbox):
                    entry.delete("1.0", "end")
                elif isinstance(entry, ctk.CTkEntry):
                    entry.delete(0, "end")
            self.generate_patient_id()
        else:
            messagebox.showerror("Error", "Failed to save patient data. Patient ID might already exist.")
    
    def load_patients(self):
        """Load patients into treeview"""
        if hasattr(self, 'tree'):
            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Fetch patients from database
            patients = self.db.get_all_patients()
            
            # Add to treeview
            for patient in patients:
                self.tree.insert("", "end", values=(
                    patient[0],  # ID
                    patient[1],  # Patient ID
                    patient[2],  # Full Name
                    patient[3],  # Age
                    patient[4],  # Gender
                    patient[7],  # Contact Number
                    patient[14]  # Registration Date
                ))
    
    def search_patients(self):
        """Search patients and update treeview"""
        if hasattr(self, 'tree'):
            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            search_term = self.search_entry.get().strip()
            
            if search_term:
                patients = self.db.search_patients(search_term)
            else:
                patients = self.db.get_all_patients()
            
            # Add to treeview
            for patient in patients:
                self.tree.insert("", "end", values=(
                    patient[0],  # ID
                    patient[1],  # Patient ID
                    patient[2],  # Full Name
                    patient[3],  # Age
                    patient[4],  # Gender
                    patient[7],  # Contact Number
                    patient[14]  # Registration Date
                ))
    
    def change_theme(self, new_theme):
        """Change application theme"""
        ctk.set_appearance_mode(new_theme)
    
    def on_closing(self):
        """Handle application closing"""
        self.db.close()
        self.app.destroy()
    
    def run(self):
        """Run the application"""
        self.app.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.app.mainloop()

if __name__ == "__main__":
    app = PatientDataApp()
    app.run()