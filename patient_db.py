import sqlite3
from datetime import datetime

class PatientDatabase:
    def __init__(self, db_name='patients.db'):
        """Initialize database connection and create table if not exists"""
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()
    
    def create_table(self):
        """Create patients table if it doesn't exist"""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT UNIQUE,
                full_name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                birth_date TEXT,
                blood_type TEXT,
                contact_number TEXT,
                email TEXT,
                address TEXT,
                emergency_contact TEXT,
                medical_history TEXT,
                current_medication TEXT,
                allergies TEXT,
                registration_date TEXT,
                last_updated TEXT
            )
        ''')
        self.conn.commit()
    
    def add_patient(self, patient_data):
        """Insert a new patient record"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        query = '''
            INSERT INTO patients (
                patient_id, full_name, age, gender, birth_date, blood_type,
                contact_number, email, address, emergency_contact,
                medical_history, current_medication, allergies,
                registration_date, last_updated
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        
        values = (
            patient_data['patient_id'],
            patient_data['full_name'],
            patient_data['age'],
            patient_data['gender'],
            patient_data['birth_date'],
            patient_data['blood_type'],
            patient_data['contact_number'],
            patient_data['email'],
            patient_data['address'],
            patient_data['emergency_contact'],
            patient_data['medical_history'],
            patient_data['current_medication'],
            patient_data['allergies'],
            current_time,
            current_time
        )
        
        try:
            self.cursor.execute(query, values)
            self.conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return False
    
    def get_all_patients(self):
        """Retrieve all patients"""
        self.cursor.execute("SELECT * FROM patients ORDER BY registration_date DESC")
        return self.cursor.fetchall()
    
    def search_patients(self, search_term):
        """Search patients by name or patient ID"""
        query = '''
            SELECT * FROM patients 
            WHERE full_name LIKE ? OR patient_id LIKE ?
            ORDER BY registration_date DESC
        '''
        search_pattern = f'%{search_term}%'
        self.cursor.execute(query, (search_pattern, search_pattern))
        return self.cursor.fetchall()
    
    def close(self):
        """Close database connection"""
        self.conn.close()